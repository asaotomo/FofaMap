"""AI selects tools; local code validates and prepares the chosen execution plan."""

from __future__ import annotations

import asyncio
import ipaddress
import json
import re
from typing import Any
from urllib.parse import urlsplit

from core.fields import STATS_FIELDS
from core.membership import membership_from_account
from core.query_constraints import (
    CONSTRAINT_GENERATION_INSTRUCTIONS,
    EXTRACTED_CONSTRAINTS_SCHEMA,
    QueryConstraintError,
    apply_query_constraints,
    ensure_query_constraints,
    resolve_query_constraints,
)
from core.query_validation import validate_query
from core.rules import LIBRARY_RULES, match_intent_rules
from utils.i18n import t

TOOLS = ("fofa_search", "host_query", "stat_query", "icon_query", "batch_query", "vulnerability_query")
_STEP = {
    "type": "object", "additionalProperties": False,
    "properties": {
        "tool": {"type": "string", "enum": list(TOOLS)},
        "purpose": {"type": "string"}, "target": {"type": "string"},
        "queries": {"type": "array", "maxItems": 5, "items": {"type": "string"}},
        "query_inputs": {"type": "array", "maxItems": 5, "items": {"type": "string"}},
        "stats_fields": {"type": "array", "maxItems": 12, "items": {"type": "string"}},
    }, "required": ["tool", "purpose", "target", "queries", "query_inputs", "stats_fields"],
}
TOOL_PLAN_SCHEMA = {
    "type": "object", "additionalProperties": False,
    "properties": {
        "steps": {"type": "array", "maxItems": 5, "items": _STEP},
        "clarification": {"type": "string"},
        "constraints": EXTRACTED_CONSTRAINTS_SCHEMA,
    },
    "required": ["steps", "clarification", "constraints"],
}
TOOL_PLAN_SYSTEM = "".join((
    "You are the AI tool planner for FofaMap. Read the user's whole request and choose tools semantically, "
    "not from keyword matching. Return a bounded execution plan in the request's language. "
    "fofa_search retrieves asset rows from exact FOFA queries. host_query gives the indexed aggregate profile of one "
    "explicit IP/hostname, only when that account supports it and no service filters would be lost. "
    "stat_query gives counts/distributions/rankings using supported aggregate fields, never ordinary display columns. "
    "icon_query fetches the favicon of a supplied URL or a named official website, computes its actual MurmurHash3, "
    "then searches by icon_hash. For a named site without a URL, copy that site's name into target; a separate "
    "AI public-evidence resolver verifies its official URL before fetching. Do not demand a URL for an unambiguous named site. "
    "icon_query is a COMPLETE fetch-hash-and-search action: its executor automatically intersects the computed hash with "
    "ALL original result filters (region, ports, protocol, exclusions, domains, etc.). Set queries, query_inputs and stats_fields "
    "to empty arrays for it. Choose one icon_query even when such filters exist; do not split it into a dependent "
    "fofa_search, invent a hash placeholder, or claim that icon_query cannot apply result filters. "
    "Use it for the same website icon/hash; never guess a numeric hash. The seed URL is the hash source, "
    "not a domain restriction on the reverse-search results. Similar-icon requests use exact favicon hash candidates; "
    "do not claim visual similarity. If hash type is ambiguous and no useful default is justified, "
    "return a short clarification instead of a guessed tool. A literal icon_hash/header_hash/banner_hash value can use fofa_search. "
    "batch_query executes several queries, or an explicitly supplied local TXT file with one query/IP/domain per line. "
    "Use target only for an explicit file path in the latter case. For inline batches, query_inputs are exact source "
    "snippets identifying each separate input; align them one-to-one with queries. Keep common scope conditions outside these snippets. "
    "vulnerability_query delegates the full ORIGINAL request to the existing advisory/precision/message-inference workflow. "
    "Choose it for vulnerability exposure discovery rather than inventing generic product queries or CVE-title queries. "
    "Use multiple steps only if the user needs a combination. target must be copied from the request; a host target may be "
    "Combine aggregate dimensions in one stat_query when they use the same expression, avoiding redundant API calls. "
    "For a broad distribution, overview or ranking request that does not name dimensions, select several (typically 3-5) "
    "complementary supported aggregate fields that fit the request (geography, org, port, protocol, server, title, os, asn "
    "or icp as relevant), not just one bucket; a word such as 'global' or 'worldwide' describes scope, not a country-only "
    "dimension. When the user names dimensions, use only those requested plus semantically necessary companions; never pad "
    "with irrelevant fields. If the user asks for all or complete dimension coverage, select all supported stats fields. "
    "derived from an explicit URL hostname. Never invent a URL, domain, IP, org, file path, app name or authorization scope. "
    "Use exact verified catalog product queries when supplied. For each row/stats query preserve geography, ports, "
    "protocols, versions, content and exclusions. Do not submit natural-language instructions as FOFA query text. "
    "For an already valid FOFA expression, preserve it exactly and select fofa_search unless other intent is explicit. "
    "Respect account capabilities; if an unavailable aggregate cannot be fulfilled accurately, explain it in clarification. "
    "Only tools and query parameters are planned here. AI final analysis, column selection, liveness, exports and active scans "
    "have separate user settings; never enable them or increase budgets. No probes, shell commands, SQL or exploit payloads. "
    "purpose is a concise user-facing description of the selected action. Do not output private reasoning. "
    "If essential information is missing, return no steps and a concise clarification.",
    CONSTRAINT_GENERATION_INSTRUCTIONS,
))


class ToolRoutingError(ValueError):
    code = "tool_plan_unavailable"


def is_explicit_expression(value: str) -> bool:
    """A syntax check to keep an explicitly entered query's direct execution path."""
    return not validate_query(value) and ("=" in value or value.strip().startswith('"'))


def _grounded_target(target: str, intent: str, *, url: bool = False) -> bool:
    if not target or len(target) > 2048 or any(ord(ch) < 32 for ch in target):
        return False
    if url:
        parts = urlsplit(target)
        return (_source_literal(target, intent) and parts.scheme in {"http", "https"} and bool(parts.hostname)
                and not parts.username and not parts.password)
    if _source_literal(target, intent):
        return True
    return any(urlsplit(match[0]).hostname == target for match in re.finditer(r"https?://[^\s，。；、]+", intent))


def _source_literal(value: str, intent: str) -> bool:
    # Prevent a model from turning 192.0.2.10 into the different host 192.0.2.1,
    # or shortening an explicit source URL/path to a convenient prefix.
    return bool(value and re.search(r"(?<![a-z0-9_.@/\\:-])" + re.escape(value) + r"(?![a-z0-9_.@/\\:?&#=%+-])", intent, re.I))


def _validate_query_targets(query: str, intent: str) -> None:
    for match in re.finditer(r'\b(ip|domain|host)\s*[=!*=]+\s*"([^"\\]+)"', query, re.I):
        value = match[2]
        if _source_literal(value, intent):
            continue
        if match[1].lower() in {"domain", "host"} and any(
            urlsplit(url[0]).hostname == value for url in re.finditer(r"https?://[^\s，。；、]+", intent)
        ):
            continue
        raise ToolRoutingError(t("模型查询中包含用户未提供的资产目标。",
                                 "The model query contains an asset target absent from the request."))
    verified_apps = {value for rule in LIBRARY_RULES if rule.verified for value in re.findall(r'\bapp="([^"]+)"', rule.query)}
    for match in re.finditer(r'\bapp\s*[=!*=]+\s*"([^"\\]+)"', query, re.I):
        if match[1] not in verified_apps and match[0] not in intent:
            raise ToolRoutingError(t(
                "app 名称未在当前目录确认；请由模型改用有依据的 header/banner/server 等产品信号。",
                "The app label is not verified in the catalog; choose grounded header/banner/server product signals instead.",
            ))


def validate_tool_plan(
    data: Any, intent: str, account: dict[str, Any], *, resolved_sources: dict[str, dict[str, Any]] | None = None,
) -> list[dict[str, Any]]:
    if not isinstance(data, dict) or not isinstance(data.get("steps"), list) or not data["steps"]:
        detail = str(data.get("clarification") or "")[:500] if isinstance(data, dict) else ""
        raise ToolRoutingError(detail or t("AI 未生成可执行工具计划，未发送查询。", "AI did not return an executable tool plan."))
    if data.get("clarification"):
        raise ToolRoutingError(str(data["clarification"])[:500])
    membership = membership_from_account(account)
    if len(data["steps"]) > 5:
        raise ToolRoutingError(t("工具计划超过 5 步上限。", "The tool plan exceeds the five-step limit."))
    steps = []
    for row in data["steps"][:5]:
        if not isinstance(row, dict) or row.get("tool") not in TOOLS:
            raise ToolRoutingError(t("模型选择了不支持的工具。", "The model selected an unsupported tool."))
        step = {key: row.get(key) for key in ("tool", "purpose", "target", "queries", "query_inputs", "stats_fields")}
        step["target"] = str(step["target"] or "").strip()
        step["purpose"] = str(step["purpose"] or step["tool"])[:240]
        for key in ("queries", "query_inputs", "stats_fields"):
            if not isinstance(step[key], list) or not all(isinstance(value, str) for value in step[key]):
                raise ToolRoutingError(t("工具计划参数格式无效。", "Invalid tool-plan parameter format."))
        tool, target = step["tool"], step["target"]
        if tool == "icon_query":
            resolution = (resolved_sources or {}).get(target)
            if not _grounded_target(target, intent, url=True) and not resolution:
                raise ToolRoutingError(t(
                    "图标来源尚未提供或通过公开证据核验。", "The favicon source has not been supplied or publicly verified.",
                ))
            if resolution:
                step["source_resolution"] = resolution
        if tool == "host_query":
            if not _grounded_target(target, intent) or any(ch in target for ch in ("/", "\\", "?", "#", "@", '"', " ")):
                raise ToolRoutingError(t("主机画像目标必须来自用户提供的单个 IP 或域名。",
                                         "Host profiling needs one supplied IP or hostname."))
            if membership is not None and not membership.host_api:
                raise ToolRoutingError(t("当前账号不支持主机聚合，请重新规划可执行方案。", "This account lacks the host aggregation API."))
        if tool == "stat_query":
            if membership is not None and not membership.stats_api:
                raise ToolRoutingError(t("当前账号不支持统计聚合，请重新规划可执行方案。", "This account lacks the stats API."))
            if not step["stats_fields"] or set(step["stats_fields"]) - set(STATS_FIELDS):
                raise ToolRoutingError(t("模型选择了不支持的统计维度。", "The model selected unsupported aggregate dimensions."))
        if tool == "batch_query" and target:
            if not _grounded_target(target, intent):
                raise ToolRoutingError(t("批量文件路径未在用户需求中给出。", "The batch file path is absent from the request."))
            if step["queries"]:
                raise ToolRoutingError(t("文件批量查询不应混入额外生成语句。", "File batches must not mix generated expressions."))
        if tool in {"icon_query", "host_query", "vulnerability_query"} and step["queries"]:
            raise ToolRoutingError(t("该动作不接受额外查询语句。", "This action does not accept extra query expressions."))
        if tool == "batch_query" and not target:
            if len(step["query_inputs"]) != len(step["queries"]) or not step["queries"]:
                raise ToolRoutingError(t("批量查询需要逐项对应的用户输入。", "Batch queries need aligned source inputs."))
            if any(not value or value not in intent for value in step["query_inputs"]):
                raise ToolRoutingError(t("批量查询输入不是用户提供的内容。", "A batch source input is absent from the request."))
            for value in step["query_inputs"]:
                if is_explicit_expression(value):
                    continue
                try:
                    ipaddress.ip_network(value, strict=False)
                    continue
                except ValueError:
                    pass
                if re.fullmatch(r"(?:[a-z0-9-]+\.)+[a-z]{2,63}", value, re.I) or _grounded_target(value, intent, url=True):
                    continue
                raise ToolRoutingError(t("批量输入应为单个 IP、域名、URL 或完整 FOFA 表达式。",
                                         "Each batch input must be one IP, domain, URL or complete FOFA expression."))
        if tool in {"fofa_search", "stat_query"} or tool == "batch_query" and not target:
            if not step["queries"] or len(step["queries"]) > 5:
                raise ToolRoutingError(t("工具计划缺少有界查询语句。", "The tool plan needs bounded query expressions."))
            for query in step["queries"]:
                if validate_query(query) or not is_explicit_expression(query):
                    raise ToolRoutingError(t("模型仍返回自然语言或无效 FOFA 语句，未执行。",
                                             "The model returned prose or invalid FOFA syntax."))
                _validate_query_targets(query, intent)
        steps.append(step)
    if any(step["tool"] == "vulnerability_query" for step in steps) and len(steps) != 1:
        raise ToolRoutingError(t("漏洞任务应委托完整流程，不能与未经核验的其他查询混合。",
                                 "Delegate vulnerability requests to their full workflow."))
    return steps


async def plan_query_tools(
    router: Any, intent: str, account: dict[str, Any], *, caps: dict[str, Any], web_search: bool | None = None,
    progress: Any = None,
) -> dict[str, Any]:
    """Exactly the model chooses actions. A single feedback retry repairs invalid plans."""
    membership = membership_from_account(account)
    public_account = membership.as_dict() if membership else {"vip_level": "unknown"}
    catalog = [{"name": rule.name, "verified": rule.verified,
                "query": rule.query if rule.verified and rule.kind == "product" else "", "aliases": rule.aliases}
               for rule in match_intent_rules(intent, limit=8)]
    request = {"request": intent, "account_capabilities": public_account, "user_caps": caps,
               "allowed_stats_fields": sorted(STATS_FIELDS), "catalog_matches": catalog}
    feedback = ""
    for attempt in range(2):
        result = await asyncio.wait_for(router.generate(
            "planner", system=TOOL_PLAN_SYSTEM,
            prompt=json.dumps({**request, "validation_feedback": feedback}, ensure_ascii=False), schema=TOOL_PLAN_SCHEMA,
        ), timeout=120)
        data = result.structured
        # A model clarification is a real missing input, not a syntax retry.
        if isinstance(data, dict) and data.get("clarification"):
            raise ToolRoutingError(str(data["clarification"])[:500])
        try:
            from core.source_resolution import prepare_icon_source

            resolved_sources = {}
            if isinstance(data, dict) and isinstance(data.get("steps"), list):
                data = {**data, "steps": [dict(row) if isinstance(row, dict) else row for row in data["steps"]]}
                for row in data["steps"][:5]:
                    if isinstance(row, dict) and row.get("tool") == "icon_query":
                        resolved = await prepare_icon_source(router, row, intent, enabled=web_search, progress=progress)
                        row["target"] = resolved["target"]
                        resolved_sources[resolved["target"]] = resolved["source_resolution"]
            steps = validate_tool_plan(data, intent, account, resolved_sources=resolved_sources)
            aggregate_fields = list(dict.fromkeys(
                field for step in steps if step["tool"] == "stat_query" for field in step["stats_fields"]
            ))
            vip_level = account.get("vip_level", account.get("level", "unknown"))
            constraint_context = (
                _constraint_context(steps[0], aggregate_fields) if len(steps) == 1
                else {"tool": "multi_step_tool_plan"}
            )
            compiled_constraints = await ensure_query_constraints(
                router, intent,
                raw_constraints=data.get("constraints") if isinstance(data, dict) else None,
                vip_level=vip_level,
                missing=not isinstance(data, dict) or "constraints" not in data,
                context=constraint_context,
            )
            prepared = [
                await constrain_tool_step(
                    router, step, intent, account, aggregate_fields=aggregate_fields, constraints=compiled_constraints,
                )
                for step in steps
            ]
            return {"source": "ai", "attempts": attempt + 1, "steps": prepared, "request": intent}
        except (ToolRoutingError, QueryConstraintError) as exc:
            feedback = str(exc)
    raise ToolRoutingError(feedback)


def _constraint_context(step: dict[str, Any], aggregate_fields: list[str] | None = None) -> dict[str, Any]:
    """Give the AI semantic tool context without masking or guessing filters locally."""
    context: dict[str, Any] = {"tool": step["tool"], "purpose": step.get("purpose", "")}
    if step["tool"] == "stat_query":
        context["output_dimensions"] = list(
            aggregate_fields if aggregate_fields is not None else step.get("stats_fields") or []
        )
    elif step["tool"] == "icon_query":
        resolution = step.get("source_resolution") or {}
        context["icon_source_values"] = [
            value for value in (step.get("target"), resolution.get("url"), resolution.get("entity")) if value
        ]
    elif step["tool"] == "batch_query":
        context["literal_query_inputs"] = [
            *[value for value in step.get("query_inputs") or [] if value],
            *([step["target"]] if step.get("target") else []),
        ]
    return context


async def constrain_tool_step(
    router: Any, step: dict[str, Any], intent: str, account: dict[str, Any], *,
    aggregate_fields: list[str] | None = None, constraints: dict[str, Any] | None = None,
) -> dict[str, Any]:
    from core.agent import normalize_fofa_query

    vip_level = account.get("vip_level", account.get("level", "unknown"))
    if constraints is None:
        constraints = await resolve_query_constraints(
            router, intent, vip_level=vip_level, context=_constraint_context(step, aggregate_fields),
        )
    else:
        constraints = dict(constraints)
    clauses = list(dict.fromkeys(normalize_fofa_query(clause) for clause in constraints.get("clauses", [])))
    constraints.update(clauses=clauses, expression=" && ".join(f"({clause})" for clause in clauses))
    queries = []
    for index, query in enumerate(step["queries"]):
        # Preserve a literal input expression even if the model shortened it.
        inputs = step["query_inputs"]
        if index < len(inputs):
            value = inputs[index]
            if is_explicit_expression(value):
                required = value
            else:
                try:
                    ipaddress.ip_network(value, strict=False)
                    required = f'ip="{value}"'
                except ValueError:
                    host = urlsplit(value).hostname if "://" in value else value
                    required = f'host="{host}"' if "://" in value else f'domain="{host}"'
            query = f'({query}) && ({required})'
        query = apply_query_constraints(normalize_fofa_query(query), constraints)
        if validate_query(query):
            raise ToolRoutingError(t("保留用户约束后的查询无效。", "The constrained query is invalid."))
        queries.append(query)
    if step["tool"] == "host_query":
        target = step["target"]
        try:
            ipaddress.ip_address(target.strip("[]"))
        except ValueError:
            if not re.fullmatch(r"[A-Za-z0-9.-]{1,253}", target):
                raise ToolRoutingError(t("主机目标格式无效。", "Invalid host target.")) from None
        fields = set(re.findall(r"\b([a-z_][a-z0-9_.]*)\s*[=!*=]", constraints["expression"], re.I))
        if fields - {"ip", "host", "domain"}:
            raise ToolRoutingError(t("单主机聚合无法保留这些资产筛选条件，请改用普通查询。",
                                     "Host aggregation cannot retain these asset filters."))
    return {**step, "queries": queries, "constraints": constraints}
