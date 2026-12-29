"""Organization identity is distinct from requested geographic asset scope."""

from __future__ import annotations

import asyncio
import json
import re
from collections import Counter
from typing import Any

from core.query_constraints import QueryConstraintError
from core.query_validation import validate_query
from utils.i18n import t

_GEO = {"country", "region", "city"}
_ATOM = re.compile(r'\b([a-z_][a-z0-9_.]*)\s*(==|!=|\*=|=)\s*("(?:[^"\\]|\\.)*"|[^\s()&|]+)', re.I)
SCOPE_REVIEW_SCHEMA = {
    "type": "object", "additionalProperties": False,
    "properties": {"queries": {"type": "array", "minItems": 1, "maxItems": 8, "items": {"type": "string"}}},
    "required": ["queries"],
}


def organization_scope_text(intent: str, names: list[str]) -> str:
    text = intent
    for name in sorted(set(names), key=len, reverse=True):
        if len(name) >= 4 and name in intent:
            protected = [m.span() for m in _ATOM.finditer(text)]
            spans = [m.span() for m in re.finditer(re.escape(name), text)
                     if not any(start <= m.start() < end for start, end in protected)]
            for start, end in reversed(spans):
                text = text[:start] + " " + text[end:]
    return text


def _atoms(query: str, *, geography: bool) -> Counter:
    return Counter((m[1].lower(), m[2], m[3]) for m in _ATOM.finditer(query) if (m[1].lower() in _GEO) == geography)


def _identity_structure(query: str) -> tuple | None:
    """Canonical Boolean structure after removing only geographic predicates."""
    tokens, offset = [], 0
    while offset < len(query):
        if query[offset].isspace():
            offset += 1
            continue
        atom = _ATOM.match(query, offset)
        if atom:
            tokens.append(None if atom[1].lower() in _GEO else ("atom", atom[1].lower(), atom[2], atom[3]))
            offset = atom.end()
            continue
        operator = next((op for op in ("&&", "||", "(", ")") if query.startswith(op, offset)), None)
        if operator:
            tokens.append(operator)
            offset += len(operator)
            continue
        literal = re.match(r'"(?:[^"\\]|\\.)*"|[^\s()&|]+', query[offset:])
        if not literal:
            raise ValueError("Unrecognized query atom")
        tokens.append(("literal", literal[0]))
        offset += literal.end()
    cursor = 0

    def combine(operator: str, left: tuple | None, right: tuple | None) -> tuple | None:
        if left is None:
            return right
        if right is None:
            return left
        nodes = []
        for node in (left, right):
            nodes.extend(node[1:]) if node[0] == operator else nodes.append(node)
        return (operator, *sorted(nodes, key=repr))

    def factor() -> tuple | None:
        nonlocal cursor
        value = tokens[cursor]
        cursor += 1
        if value == "(":
            value = expression()
            if cursor >= len(tokens) or tokens[cursor] != ")":
                raise ValueError("Invalid group")
            cursor += 1
        return value

    def conjunction() -> tuple | None:
        nonlocal cursor
        value = factor()
        while cursor < len(tokens) and tokens[cursor] == "&&":
            cursor += 1
            value = combine("&&", value, factor())
        return value

    def expression() -> tuple | None:
        nonlocal cursor
        value = conjunction()
        while cursor < len(tokens) and tokens[cursor] == "||":
            cursor += 1
            value = combine("||", value, conjunction())
        return value

    result = expression()
    if cursor != len(tokens):
        raise ValueError("Unexpected query tokens")
    return result


async def review_organization_geography(
    router: Any, queries: list[str], *, intent: str, scope_text: str, constraints: dict[str, Any],
) -> list[str]:
    """AI removes geography inferred from a name; validation preserves all other atoms."""
    allowed = set(_atoms(str(constraints.get("expression") or ""), geography=True))
    if scope_text == intent or not any(set(_atoms(query, geography=True)) - allowed for query in queries):
        return queries
    result = await asyncio.wait_for(router.generate(
        "planner", system=(
            "Repair only geographic predicates that were inferred from an organization's NAME rather than requested scope. "
            "The supplied scope_text masks exact AI-resolved organization names; provinces/cities/countries inside those "
            "names do not restrict worldwide assets. Keep explicit result geography from verified_constraints, including "
            "exclusions. Remove all other country/region/city atoms, simplify parentheses/connectors and preserve EVERY "
            "non-geographic field/operator/value and all other Boolean relationships. Return exactly one corrected valid "
            "FOFA expression per original query, in the same order. Do not add targets, ownership claims or predicates."
        ), prompt=json.dumps({"request": intent, "scope_text": scope_text, "verified_constraints": constraints,
                              "queries": queries}, ensure_ascii=False), schema=SCOPE_REVIEW_SCHEMA,
    ), timeout=120)
    data = result.structured or {}
    repaired = data.get("queries") if isinstance(data, dict) else None
    if not isinstance(repaired, list) or len(repaired) != len(queries):
        raise QueryConstraintError(t("未能校正机构名称与地域范围的混淆。", "Organization identity and geography could not be separated."))
    for original, fixed in zip(queries, repaired, strict=True):
        if (not isinstance(fixed, str) or validate_query(fixed) or _atoms(original, geography=False) != _atoms(fixed, geography=False)
                or set(_atoms(fixed, geography=True)) - allowed or _identity_structure(original) != _identity_structure(fixed)):
            raise QueryConstraintError(t("机构范围校正未通过条件保留校验，未发送错误范围查询。",
                                         "The organization-scope repair failed validation; no incorrectly scoped query was sent."))
    return repaired
