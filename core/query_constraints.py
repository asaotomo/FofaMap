"""Let AI extract explicit user asset constraints; validate and intersect them locally.

No city, province, port or product keyword table is used to infer constraints.
The model receives the request and tool context, returns a grounded structured
constraint object, and local code validates provenance, formats, catalog
grounding, query syntax, account tier and all-or-nothing preservation.
"""

from __future__ import annotations

import asyncio
import json
import re
from typing import Any

from core.membership import field_tier_at_least
from core.published_queries import query_key
from core.query_validation import FIELDS, validate_query
from core.rules import match_intent_rules
from utils.i18n import t


class QueryConstraintError(ValueError):
    code = "query_constraints_unverified"

    def __init__(self, message: str, *, retryable: bool = True, unresolved_count: int = 0):
        super().__init__(message)
        self.retryable = retryable
        self.unresolved_count = unresolved_count


MAX_CONSTRAINT_ATTEMPTS = 3


def _literal(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"')


def _unverified(zh: str, en: str, *, unresolved_count: int = 0) -> QueryConstraintError:
    # Only local descriptions are safe to display. Never echo provider output.
    return QueryConstraintError(t(
        f"约束校验失败，{zh}。已停止，未放宽条件。",
        f"Constraint validation failed. {en}. Stopped without relaxing the request.",
    ), unresolved_count=unresolved_count)


# These values are canonicalized by the AI for FOFA, so their normalized form
# may differ from the source spelling (for example 上海 -> Shanghai, China -> CN).
_NORMALIZED_FIELDS = {
    "city", "region", "country", "org", "cert.subject.org", "cert.issuer", "cert.subject.cn",
}

CONSTRAINT_ITEM_SCHEMA = {
    "type": "object", "additionalProperties": False,
    "properties": {
        "source_text": {"type": "string"},
        "field": {"type": "string", "enum": sorted(FIELDS)},
        "operator": {"type": "string", "enum": ["=", "==", "!=", "*="]},
        "values": {"type": "array", "maxItems": 100, "items": {"type": "string"}},
        "combine": {"type": "string", "enum": ["any", "all"]},
    },
    "required": ["source_text", "field", "operator", "values", "combine"],
}

EXTRACTED_CONSTRAINTS_SCHEMA = {
    "type": "object", "additionalProperties": False,
    "properties": {
        "constraints": {"type": "array", "maxItems": 20, "items": CONSTRAINT_ITEM_SCHEMA},
        "unresolved": {"type": "array", "items": {"type": "string"}},
    },
    "required": ["constraints", "unresolved"],
}

CONSTRAINT_GENERATION_INSTRUCTIONS = (
    " Also return a top-level `constraints` object matching its schema. Analyze the complete user request semantically "
    "and include every explicit requirement that restricts which assets match: geography, ports, protocols, named "
    "products/components, versions, organizations/ownership, content/title/header/banner/body, status codes, ASN/ICP, "
    "and explicit inclusions or exclusions. Do not choose tools or put FOFA query strings in constraints. "
    "Do not treat output columns, aggregation dimensions, rankings/distributions, record/page limits, active-scan "
    "requests, tool metadata or an icon source URL/website as asset filters. Context fields such as output_dimensions, "
    "icon_source_values, literal_query_inputs, purpose and tool are metadata only and never asset filters by themselves. "
    "Natural-language product lists joined by "
    "'and', 'or', '和' or '或' normally mean alternative candidates (combine='any'); use combine='all' only when the "
    "user explicitly requires the same asset to satisfy all values, or for every exclusion (!=). One row is one FOFA "
    "field: put alternatives for the same field in one row with combine='any', and simultaneous different-field "
    "requirements in separate rows. Canonicalize city to the English city name FOFA indexes, country to its two-letter "
    "code, and region to an accepted name. Use an `app` constraint only when the value is an exact entry from "
    "`catalog_matches` (or the user explicitly wrote that app=\"...\" literal); a generic category or product term "
    "such as OA, ERP, VPN or CRM is not an `app` value and must not become an `app` constraint — let the query planner "
    "cover that search subject and do not put it in unresolved. For other product/content requirements without an exact "
    "catalog app, use literal grounded "
    "title/header/body signals only when they are actual asset filters. Every row's source_text must be an exact substring of the user "
    "request that justifies it. Never invent a place, product, domain, IP, organization, identifier, version, date or "
    "filter absent from the request. Do not turn vulnerability severity or advisory metadata into asset filters or turn "
    "advisory publication dates into asset update dates. A named organization, school, company or website that is the "
    "search subject is identity, not a result filter: do not infer its domain or emit org/domain/host/cert constraints "
    "from that name unless the user separately states such a value as an explicit restriction. Do not put discovery of "
    "its official site, subdomains or related hosts into unresolved; the planner and identity workflow handle that, and "
    "a request like 'collect a university's subdomain websites' is not missing a domain for constraints. Requirements "
    "fulfilled by the selected tool workflow — such as "
    "computing and matching an icon/favicon hash from a source website or URL, resolving vulnerability-affected "
    "versions, or profiling an explicit host target — are not constraints and must not be listed in unresolved. For an "
    "icon lookup, include only explicit result-scope filters such as country, port or exclusions; never the source URL "
    "or website. Tool or execution settings — local liveness probing, active scanning or its approval, exports, reports "
    "and record/page limits — are fulfilled by the workflow and must not be placed in unresolved either. If a genuine "
    "asset-filter requirement cannot be represented faithfully, put it in unresolved rather than dropping or "
    "broadening it. Return empty constraints and unresolved only when the request has no explicit asset restrictions."
)

_EXTRACT_SYSTEM = (
    "You extract explicit asset-scope constraints for FofaMap. You do not choose tools or write final FOFA queries. "
    + CONSTRAINT_GENERATION_INSTRUCTIONS
    + " If the prompt includes `validation_feedback`, it is local feedback about a previous invalid constraints object. "
    "Return a complete schema-valid replacement that fixes every reported problem while preserving every explicit user "
    "requirement from the original request. Do not drop, broaden, or hide a real requirement just to pass validation; "
    "keep a genuinely unrepresentable requirement in unresolved."
)


def _rule_grounded(rule: Any, text: str) -> bool:
    for token in (rule.name, *rule.aliases):
        if len(token) < 2:
            continue
        for match in re.finditer(rf"(?<![a-z0-9]){re.escape(token)}(?![a-z0-9])", text, re.I):
            after = text[match.end():]
            # A short Chinese alias inside a longer product name must not borrow
            # a neighboring product rule (for example 金蝶云 inside 金蝶云苍穹).
            if (
                re.search(r"[\u4e00-\u9fff]$", match[0])
                and re.match(r"[\u4e00-\u9fff]", after)
                and not re.match(r"组件|的|漏洞|资产|服务|端口|系统|和|或|仅|排除|产品|高危|超高危", after)
            ):
                continue
            return True
    return False


def _intent_rules(intent: str) -> list[Any]:
    return [rule for rule in match_intent_rules(intent, limit=8) if _rule_grounded(rule, intent)]


def _catalog_apps(intent: str) -> tuple[list[Any], list[dict[str, Any]]]:
    rules = _intent_rules(intent)
    hints: list[dict[str, Any]] = []
    for rule in rules:
        values = re.findall(r'\bapp\s*=\s*"([^"]+)"', rule.query)
        if values:
            hints.append({"name": rule.name, "app": values, "verified": rule.verified})
    return rules, hints


def _grounded_apps(rules: list[Any], source: str) -> set[str]:
    apps: set[str] = set()
    for rule in rules:
        if _rule_grounded(rule, source):
            apps.update(value.casefold() for value in re.findall(r'\bapp\s*=\s*"([^"]+)"', rule.query))
    return apps


def _validate_value(field: str, raw: Any, source: str, *, catalog_apps: set[str]) -> str:
    if not isinstance(raw, (str, int, float)) or isinstance(raw, bool):
        raise ValueError("Invalid constraint value type")
    value = str(raw).strip()
    if not value or len(value) > 512 or any(ord(ch) < 32 or ord(ch) == 127 for ch in value):
        raise ValueError("Invalid constraint value")
    if field == "country":
        if not re.fullmatch(r"[A-Za-z]{2}", value):
            raise ValueError("Country must be a two-letter FOFA code")
        return value.upper()
    if field == "city":
        if not re.fullmatch(r"[A-Za-z][A-Za-z .'-]{0,79}", value):
            raise ValueError("City must be an English FOFA city name")
        return value
    if field == "region":
        if any(ch in value for ch in '"\\') or len(value) > 80:
            raise ValueError("Invalid region value")
        return value
    if field == "app":
        if value.casefold() in catalog_apps:
            return value
        if re.search(rf'(?i)\bapp\s*=\s*["\']?{re.escape(value)}(?:["\']|\b)', source):
            return value
        raise ValueError("App must be an exact matched catalog value or an explicit app= literal")
    if field in _NORMALIZED_FIELDS:
        if len(value) > 256 or any(ch in value for ch in '"\\'):
            raise ValueError("Invalid normalized value")
        return value
    # Literal identifiers and content filters must be grounded in the cited text.
    if value.casefold() not in source.casefold():
        raise ValueError("Constraint value is not present in source_text")
    return value


def validate_constraint_extraction(data: Any, intent: str, *, vip_level: Any) -> dict[str, Any]:
    """Validate an AI-extracted constraint object and compile FOFA clauses."""
    if (
        not isinstance(data, dict)
        or not isinstance(data.get("constraints"), list)
        or not isinstance(data.get("unresolved"), list)
    ):
        raise _unverified("模型返回的约束结构不完整或类型错误", "The constraint structure is missing or malformed")
    unresolved = sum(bool(str(item).strip()) for item in data["unresolved"])
    if unresolved:
        raise _unverified("模型仍有未能确定的用户条件", "The model reported unresolved requirements",
                          unresolved_count=unresolved)
    if len(data["constraints"]) > 20:
        raise _unverified("条件数量超过校验上限", "Too many conditions to validate")
    catalog_rules, _ = _catalog_apps(intent)
    clauses: list[str] = []
    for row in data["constraints"]:
        if not isinstance(row, dict):
            raise _unverified("条件条目的结构无效", "A condition is malformed")
        source = row.get("source_text")
        if not isinstance(source, str) or not source.strip() or source.strip() not in intent:
            raise _unverified("条件缺少可核对的原文依据", "A condition lacks a matching source excerpt")
        source = source.strip()
        field = row.get("field")
        operator = row.get("operator")
        combine = row.get("combine")
        values = row.get("values")
        if (not all(isinstance(v, str) for v in (field, operator, combine))
                or field not in FIELDS or operator not in {"=", "==", "!=", "*="} or combine not in {"any", "all"}):
            raise _unverified("条件字段、运算符或组合方式无效", "Invalid field, operator or combination")
        if not isinstance(values, list) or not values or len(values) > 100:
            raise _unverified("条件值列表缺失、为空或超限", "The value list is missing, empty or oversized")
        try:
            grounded_apps = _grounded_apps(catalog_rules, source)
            normalized = [_validate_value(field, value, source, catalog_apps=grounded_apps) for value in values]
        except (TypeError, ValueError):
            if field == "app":
                raise _unverified(
                    "app 条件必须使用匹配目录中的精确 app 值或用户显式给出的 app= 字面值；OA 等类别词不是有效 app 值，"
                    "请交给查询规划或使用 title/header/body 等原文信号",
                    "An app condition must use an exact matched catalog value or an explicit app= literal; category terms "
                    "such as OA are not valid app values — leave them to query planning or use literal title/header/body signals",
                ) from None
            raise _unverified("条件值未通过格式或依据校验", "A value failed format or evidence validation") from None
        normalized = list(dict.fromkeys(normalized))
        connector = " || " if combine == "any" and operator != "!=" else " && "
        clauses.append(connector.join(f'{field}{operator}"{_literal(value)}"' for value in normalized))
    clauses = list(dict.fromkeys(clauses))
    if any(validate_query(clause) for clause in clauses):
        raise _unverified("条件表达式未通过语法校验", "The condition failed syntax validation")
    if any('product.version' in clause for clause in clauses) and not field_tier_at_least(vip_level, "business"):
        raise QueryConstraintError(t(
            "账号不能使用用户指定的版本条件，已保留需求并停止查询。", "The account cannot retain the requested version filter.",
        ), retryable=False)
    return {
        "clauses": clauses,
        "expression": " && ".join(f"({clause})" for clause in clauses),
        "verified": True,
    }


async def resolve_query_constraints(
    router: Any, intent: str, *, vip_level: Any, context: dict[str, Any] | None = None,
    feedback: str | None = None, previous_output: Any = None,
    max_attempts: int = MAX_CONSTRAINT_ATTEMPTS,
) -> dict[str, Any]:
    """Ask AI for grounded constraints, returning validation errors for bounded repair."""
    _, catalog_hints = _catalog_apps(intent)
    attempts = max(1, int(max_attempts))
    last_error: QueryConstraintError | None = None
    previous = previous_output
    unresolved_rounds = 0
    initial_feedback = feedback
    for attempt in range(1, attempts + 1):
        payload: dict[str, Any] = {
            "request": intent,
            "context": context or {},
            "catalog_hints": catalog_hints,
        }
        if attempt > 1 or initial_feedback:
            payload["validation_feedback"] = str(last_error if last_error is not None else initial_feedback or "")
            if previous is not None:
                payload["previous_output"] = previous
            payload["attempt"] = attempt
        try:
            result = await asyncio.wait_for(router.generate(
                "constraints", system=_EXTRACT_SYSTEM,
                prompt=json.dumps(payload, ensure_ascii=False),
                schema=EXTRACTED_CONSTRAINTS_SCHEMA,
            ), timeout=30)
        except asyncio.CancelledError:
            raise
        except Exception as exc:
            raise _unverified("模型调用或结果处理异常", "Model invocation or response processing failed") from exc
        structured = getattr(result, "structured", None)
        try:
            validated = validate_constraint_extraction(structured, intent, vip_level=vip_level)
        except QueryConstraintError as exc:
            last_error = exc
            if exc.unresolved_count:
                unresolved_rounds += 1
            if not getattr(exc, "retryable", True):
                raise
            if attempt >= attempts:
                break
            previous = structured
            continue
        validated["attempts"] = attempt
        return validated
    assert last_error is not None
    if attempts <= 1:
        raise last_error
    remaining = last_error.unresolved_count
    if remaining:
        message = t(
            f"约束校验 {attempts} 次均未通过，其中 {unresolved_rounds} 次有未明确的条件，"
            f"最后一次仍有 {remaining} 项。已停止，未放宽条件。请核对原始请求中的范围和限制。",
            f"All {attempts} validation attempts failed. Attempts with unresolved requirements: "
            f"{unresolved_rounds}. Unresolved items on the last attempt: {remaining}. "
            "Stopped without relaxing the request. Please review the requested scope and limits.",
        )
    else:
        message = t(
            f"连续 {attempts} 次校验未通过。最后一次反馈为“{last_error}”",
            f"All {attempts} validation attempts failed. Last error: {last_error}",
        )
    raise QueryConstraintError(message, retryable=False, unresolved_count=remaining) from last_error


async def ensure_query_constraints(
    router: Any, intent: str, *, raw_constraints: Any, vip_level: Any,
    missing: bool = False, context: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Validate planner constraints; on failure ask the AI to regenerate them with feedback."""
    try:
        if missing:
            raise QueryConstraintError(t(
                "AI 未返回用户约束结构，未执行查询。",
                "The AI did not return the user-constraint structure; no query was sent.",
            ))
        return validate_constraint_extraction(raw_constraints, intent, vip_level=vip_level)
    except QueryConstraintError as exc:
        if not getattr(exc, "retryable", True):
            raise
        resolved = await resolve_query_constraints(
            router, intent, vip_level=vip_level, context=context,
            feedback=str(exc), previous_output=None if missing else raw_constraints,
        )
        resolved["repaired"] = True
        return resolved


def apply_query_constraints(query: str, constraints: dict[str, Any]) -> str:
    expression = constraints.get("expression", "")
    depth, top_operators = 0, []
    for match in re.finditer(r'"(?:[^"\\]|\\.)*"|&&|\|\||[()]', query):
        if match[0] == "(":
            depth += 1
        elif match[0] == ")":
            depth -= 1
        elif depth == 0 and match[0] in {"&&", "||"}:
            top_operators.append(match[0])
    already_applied = depth == 0 and top_operators and "||" not in top_operators and query_key(query).endswith(
        "&&(" + query_key(expression) + ")",
    )
    if not expression or already_applied:
        return query
    # Always group the complete discovered expression and the complete user
    # expression. A matching literal in one OR branch is not sufficient.
    result = f"({query}) && ({expression})"
    if len(result) > 4096 or not validate_query(query) and validate_query(result):
        raise QueryConstraintError(t(
            "组合后的查询超出语法或长度限制，未删除任何用户条件。", "Combined query exceeds syntax or length limits.",
        ))
    return result
