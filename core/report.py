"""Deterministic Markdown reports for CLI Agent runs and approved scans."""

from __future__ import annotations

import html
import re
from datetime import datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any
from urllib.parse import quote

from core.advisories import review_view
from core.agent import AgentRun, order_assets_by_confidence
from core.alive_status import order_host_ports
from core.evidence import GRADES, UNGRADED, grade_counts
from core.fields import canonical_stats_field
from core.host_profile import host_domains, host_port_count, host_product_columns, host_product_details
from core.html_report import (
    _advisory_heading,
    _agg_label,
    _chart_title,
    _citation_meta,
    _liveness_summary,
    _plain_list,
    _query_source,
    write_html_report,
)
from core.report_graph import entity_label
from core.report_labels import action_label, report_status, research_status, scan_label, state_label, strategy_label
from core.report_terms import attribution_note, route_task, site_confidence, site_evidence_summary, site_status
from core.run_review import execution_counts, execution_labels, execution_notice
from core.scanner import format_nuclei_summary_markdown, load_nuclei_result
from core.usage import run_usage_parts
from core.vulnerability_intent import vulnerability_view
from utils.cli_ui import normalize_summary_markdown


def _line(value: Any) -> str:
    return ("" if value is None else str(value)).replace("\r\n", " ").replace("\r", " ").replace("\n", " ")


def _safe(value: Any) -> str:
    """Render a literal field, including backslashes before table separators."""
    text = html.escape(_line(value), quote=False)
    return re.sub(r"([\\|`\[\]~]|\*(?=\S)|(?<!\w)_|_(?!\w))", r"\\\1", text)


def _code(value: Any, *, table: bool = False) -> str:
    text = _line(value)
    if table:
        text = text.replace("|", "\\|")
    # Code spans render HTML entities literally. Use a longer delimiter for embedded ticks.
    fence = "`" * (1 + max((len(part) for part in re.findall(r"`+", text)), default=0))
    pad = " " if text.startswith("`") or text.endswith("`") else ""
    return f"{fence}{pad}{text}{pad}{fence}" if text else "—"


def _advisory_lines(run: AgentRun, lang: str) -> list[str]:
    if not run.advisory_review and not run.vulnerability_context:
        return []
    review = review_view(run.advisory_review, lang)
    if not run.advisory_review:
        review["status"] = "Supplied vulnerability context; sources require review" if lang == "en" else "外部提供的漏洞信息，来源待核实"
    lines = ["", f"## {_advisory_heading(run, lang)}", "", f"- **{_safe(review['status'])}**"]
    if review["checked_at"]:
        lines.append(f"- {'Checked' if lang == 'en' else '检索时间'} {_safe(review['checked_at'])}")
    lines.extend(["", f"> {_safe(review['note'])}", ""])
    for index, source in enumerate(review["sources"], start=1):
        url = quote(source["url"], safe=":/?=%&+;#@,")
        title = _safe(source["title"] or source["url"])
        lines.append(f"{index}. [{title}]({url}) · {_safe(_citation_meta(source, lang))}")
    if run.vulnerability_context:
        context = vulnerability_view(run.vulnerability_context, lang)
        lines.extend(["", "### " + ("Vulnerabilities and query basis" if lang == "en" else "漏洞与查询依据"), "", context["note"], ""])
        separator = ": " if lang == "en" else "："
        if run.query_constraints.get("expression"):
            label = "Preserved user constraints" if lang == "en" else "保留的用户约束"
            lines.append(f'{label}{separator}{_code(run.query_constraints["expression"])}')
        if run.verification_fields:
            lines.append("Index prefilter totals are not affected-asset totals; only retained rows passed numeric version review."
                         if lang == "en" else "索引预筛总量不代表受影响资产总数；版本核验查询仅保留通过数值范围检查的记录。")
            for query in run.queries:
                if query.verification_counts:
                    label = "Version review" if lang == "en" else "版本核验"
                    lines.append(f"- {label}{separator}{_safe(str(query.verification_counts))}")
            lines.append("")
        for item in context["items"]:
            name = _safe(item["name"])
            if item["url"]:
                name = f'[{name}]({quote(item["url"], safe=":/?=%&+;#@,")})'
            lines.append(f'- {name} · {_safe(item["identifiers"])} · {_safe(item["source"])} · {_safe(item["published_at"])}'
                         f' · {_safe(item["basis"])}')
            lines.extend(f'  {_safe(detail)}' for detail in item.get("details", []))
            if item["query_url"] and item["query_url"] != item["url"]:
                label = "Published query source" if lang == "en" else "查询语句出处"
                lines.append(f'  [{label}]({quote(item["query_url"], safe=":/?=%&+;#@,")})')
    return lines


def write_agent_report(
    run: AgentRun,
    destination: Path,
    *,
    scan_status: str = "not_requested",
    scan_error: str | None = None,
    language: str = "zh",
) -> Path:
    order_assets_by_confidence(run)
    html_suffix = destination.suffix if destination.suffix.lower() in {".html", ".htm"} else ".html"
    if destination.suffix.lower() in {".html", ".htm"}:
        destination = destination.with_suffix(".md")
    destination.parent.mkdir(parents=True, exist_ok=True)
    en = language == "en"

    def L(zh: str, english: str) -> str:
        return english if en else zh

    if run.finished_at is None:
        run.finished_at = datetime.now(tz=run.started_at.tzinfo)
    lang = "en" if en else "zh"
    usage = run_usage_parts(run, lang)
    if run.action.value == "stat_query":
        report_heading = L("# FofaMap 统计聚合报告", "# FofaMap aggregate statistics report")
    elif run.action.value == "host_query":
        report_heading = L("# FofaMap 主机资产画像报告", "# FofaMap host asset profile report")
    else:
        report_heading = L("# FofaMap AI 资产侦察报告", "# FofaMap AI asset report")
    status, _ = report_status(run, lang)
    action = action_label(run.action.value, lang)
    lines = [
        report_heading,
        "",
        f"- {L('生成时间：', 'Generated: ')}{datetime.now().astimezone().isoformat(timespec='seconds')}",
        f"- {L('任务开始：', 'Started: ')}{usage['started']}",
        f"- {L('任务耗时：', 'Elapsed: ')}{usage['elapsed']}",
        *([f"- {L('Token 消耗：', 'Tokens: ')}{usage['tokens']}"] if run.route_events else []),
        f"- {L('任务 ID：', 'Run ID: ')}{_code(run.id)}",
        f"- {L('状态：', 'Status: ')}`{status}`",
        f"- {L('动作：', 'Action: ')}`{action}`",
        f"- {L('用户需求：', 'Request: ')}{_safe(run.intent)}",
    ]
    counts = execution_counts(run.query_execution)
    lines.extend(f"- {label}　{value}" for label, value in execution_labels(counts, lang))
    if notice := execution_notice(counts, lang):
        lines.append(f"- **{notice}**")
    if run.query:
        lines.append(f"- {L('FOFA 查询：', 'FOFA query: ')}{_code(run.query)}")
    if run.action.value == "host_query":
        lines.append(f"- {L('端口数量：', 'Port count: ')}{host_port_count(run.result_data):,}")
        lines.append(f"- {L('关联域名：', 'Associated domains: ')}{len(host_domains(run.result_data)):,}")
    else:
        lines.append(f"- {L('结果数量：', 'Result count: ')}{run.result_count:,}")
    background = run.advisory_review.get("purpose") == "background"
    if background:
        lines.extend(_advisory_lines(run, lang))
    if run.steps:
        lines.extend(
            [
                "",
                L("## 执行过程", "## What ran"),
                "",
                L("| # | 开始时间 | 阶段 | 说明 |", "| # | Started | Stage | Detail |"),
                "|---|---|---|---|",
            ]
        )
    for index, step in enumerate(run.steps, start=1):
        stage = state_label(step.state.value, lang)
        lines.append(f"| {index} | {step.started_at:%H:%M:%S} | {_safe(stage)} | {_safe(step.display_detail(lang))} |")
    if not background:
        lines.extend(_advisory_lines(run, lang))
    sources = [s for s in run.organization_context.get("sources") or [] if isinstance(s, dict) and s.get("source_url")]
    if sources:
        lines.extend(["", L("## 主体与官网公开证据", "## Identity and official-site evidence"), ""])
        for source in sources:
            url = quote(source["source_url"], safe=":/?=%&+;#@,")
            lines.append(f"- [{_safe(source.get('source_title') or source['source_url'])}]({url})")
            lines.append(f"- {_code(source.get('url'))} · {_safe(source.get('evidence_quote'))}")
    research = getattr(run, "public_research", {}) or {}
    if research.get("summary") or research.get("entities") or research.get("sources"):
        lines.extend(["", L("## 公开资料收集", "## Public research materials"), ""])
        if research.get("status"):
            lines.append(f"- {L('状态：', 'Status: ')}`{_safe(research_status(str(research['status']), lang))}`")
        if research.get("summary"):
            lines.append(f"- {L('资料摘要：', 'Summary: ')}{_safe(research.get('summary'))}")
        for entity in (research.get("entities") or [])[:80]:
            name = _safe(entity.get("name"))
            kind = _safe(entity_label(str(entity.get("entity_type") or "other"), lang))
            relation = _safe(entity.get("relationship") or "")
            aliases = L("、", ", ").join(_safe(item) for item in (entity.get("aliases") or [])[:10])
            domains = L("、", ", ").join(_code(item) for item in (entity.get("domains") or [])[:10])
            detail = L(f"类型 `{kind}`", f"type `{kind}`")
            if relation:
                detail += f" · {relation}"
            if aliases:
                detail += L(f" · 别名：{aliases}", f" · aliases: {aliases}")
            if domains:
                detail += L(f" · 域名线索：{domains}", f" · domain leads: {domains}")
            source_url = str(entity.get("evidence_url") or "")
            evidence = _safe(entity.get("evidence_quote") or "")
            citation = f" ([{L('来源', 'Source')}]({quote(source_url, safe=':/?=%&+;#@,')}))" if source_url else ""
            lines.append(f"- **{name}** · {detail}{citation}" + (f" · {evidence}" if evidence else ""))
        if research.get("sources"):
            lines.extend(["", L("公开资料来源：", "Public research sources:"), ""])
            for source in research["sources"][:80]:
                url = quote(str(source.get("url") or ""), safe=":/?=%&+;#@,")
                title = _safe(source.get("title") or source.get("url") or "")
                lines.append(f"- [{title}]({url})")
    if run.liveness:
        lines.extend(["", L("## 存活检测", "## Liveness checks"), ""])
        lines.extend(f"- {item}" for item in _liveness_summary(run.liveness, lang))
    if run.selection:
        selection = run.selection
        selected_fields = ", ".join(str(item) for item in (selection.get("fields") or [])) or "-"
        if selection.get("source") == "ai":
            source_label = L("AI 选择（已通过字段与页数校验）", "AI selection (fields and page limits validated)")
        else:
            source_label = L("本地规则回退（AI 选择未通过校验）", "Local fallback (AI selection did not pass validation)")
        lines.extend(
            [
                "",
                L("## 本次字段与页数", "## Fields and pages for this run"),
                "",
                f"- {L('选择来源：', 'Selection source: ')}{source_label}",
                f"- {L('实际返回字段：', 'Actual fields: ')}{_code(selected_fields)}",
                f"- {L('最多页数：', 'Max pages: ')}{selection.get('max_pages', '-')}",
                f"- {L('每页条数：', 'Rows per page: ')}{selection.get('size', '-')}",
                f"- {L('本次记录上限：', 'Max records: ')}{selection.get('max_records', '-')}",
            ]
        )
        if selection.get("attempts"):
            lines.append(f"- {L('选择校验轮次：', 'Selection attempts: ')}{selection['attempts']}")
    if run.queries:
        lines.extend(
            [
                "",
                L("## 多维查询策略", "## Query plan"),
                "",
                L(
                    "| # | 来源 | 策略 | 查询目的 | FOFA 查询 | FOFA 总量 | 取样 | 去重新增 |",
                    "| # | Source | Strategy | Purpose | FOFA query | FOFA total | Sample | New |",
                ),
                "|---:|---|---|---|---|---:|---:|---:|",
            ]
        )
        for index, item in enumerate(run.queries, start=1):
            source = _query_source(item.source, "en" if en else "zh")
            lines.append(
                f"| {index} | {_safe(source)} | {_safe(strategy_label(item.strategy, lang))} | "
                f"{_safe(item.purpose)} | {_code(item.query, table=True)} | "
                f"{item.available_count if item.available_count is not None else '-'} | {item.result_count:,} | "
                f"{item.new_assets:,} |"
            )
    if run.website_candidates:
        lines.extend(
            [
                "",
                L("## 网站候选清单", "## Website candidates"),
                "",
                L("| 状态 | 域名 | 网站关联 | 首选 URL | 证据 |", "| Status | Domain | Site association | Preferred URL | Evidence |"),
                "|---|---|---|---|---|",
            ]
        )
        for item in run.website_candidates:
            lines.append(
                f"| {_safe(site_status(item.status, lang))} | {_code(item.domain, table=True)} | "
                f"{_safe(site_confidence(item.confidence, lang))} | {_safe(item.url)} | "
                f"{_safe(site_evidence_summary(run.organization_context, item, lang))} |"
            )
        lines.extend(
            [
                "",
                L(
                    "> 网站关联表示域名与主体的关联强度。资产表中的待验证指具体服务归属尚未确认。",
                    "> Site association measures the domain link. Unverified refers to ownership of individual services.",
                ),
            ]
        )
        if note := attribution_note(run, lang):
            lines.extend(["", "> " + _safe(note)])
    if run.action.value == "host_query" and run.result_data:
        data = run.result_data
        country = _safe(data.get("country_name"))
        code = _safe(data.get("country_code"))
        region = f"{country}（{code}）" if country and code else country or code
        if en and country and code:
            region = f"{country} ({code})"
        lines.extend(
            [
                "",
                L("## 主机聚合画像", "## Host profile"),
                "",
                f"- {L('Host：', 'Host: ')}{_safe(data.get('host') or run.target)}",
                f"- {L('IP：', 'IP: ')}{_safe(data.get('ip'))}",
                f"- {L('ASN：', 'ASN: ')}{_safe(data.get('asn'))}",
                f"- {L('组织：', 'Organization: ')}{_safe(data.get('org'))}",
                f"- {L('国家/地区：', 'Country: ')}{region}",
                f"- {L('更新时间：', 'Updated: ')}{_safe(data.get('update_time'))}",
            ]
        )
        for key, label in (
            ("protocol", L("协议", "Protocols")),
            ("port", L("端口", "Ports")),
            ("category", L("分类", "Categories")),
            ("product", L("组件", "Products")),
            ("domain", L("关联域名", "Domains")),
        ):
            shown = _plain_list(data.get(key))
            if shown:
                lines.append(f"- {label}{L('：', ': ')}{_safe(shown)}")
        ports = order_host_ports([item for item in (data.get("ports") or []) if isinstance(item, dict)])
        has_alive = any(str(port.get("alive_status") or "").strip() for port in ports)
        header = [L("端口", "Port"), L("协议", "Protocol")]
        if has_alive:
            header.append(L("存活", "Alive"))
        header += [L("组件", "Product"), L("分类", "Category"), L("等级", "Level")]
        lines.extend(["", "| " + " | ".join(header) + " |", "|---:|" + "|".join("---" for _ in header[1:]) + "|"])
        for port in ports:
            names, categories, levels = host_product_columns(port.get("products"), "en" if en else "zh")
            values = [port.get("port"), port.get("protocol")]
            if has_alive:
                values.append(port.get("alive_status"))
            values += [names, categories, levels]
            lines.append("| " + " | ".join(_safe(value) for value in values) + " |")
        details = host_product_details(data, "en" if en else "zh")
        if details:
            lines.extend([
                "", L("### 产品详情", "### Product details"), "",
                L("| 端口 | 协议 | 产品 | 厂商 | 分类 | 分层 | 硬件 |",
                  "| Port | Protocol | Product | Company | Category | Level | Hardware |"),
                "|---:|---|---|---|---|---|---|",
            ])
            for item in details:
                values = [item.get("port"), item.get("protocol"), item.get("product"), item.get("company"),
                          item.get("category"), item.get("level_label"), item.get("hardware")]
                lines.append("| " + " | ".join(_safe(value or "—") for value in values) + " |")
    elif run.action.value == "stat_query" and run.result_data:
        data = run.result_data
        distinct = data.get("distinct") if isinstance(data.get("distinct"), dict) else {}
        total = data.get("size") if data.get("size") is not None else run.result_count
        lines.extend(["", L("## 统计聚合结果", "## Aggregate statistics"), "", f"- {L('统计总量：', 'Total: ')}{int(total):,}"])
        if distinct.get("ip") is not None:
            lines.append(f"- {L('独立 IP：', 'Distinct IPs: ')}{int(distinct['ip']):,}")
        if distinct.get("ipc") is not None:
            lines.append(f"- {L('独立 C 段：', 'Distinct C-segments: ')}{int(distinct['ipc']):,}")
        if data.get("lastupdatetime"):
            lines.append(f"- {L('数据时间：', 'Data time: ')}{_safe(data.get('lastupdatetime'))}")
        chart_language = "en" if en else "zh"
        for field, rows in (data.get("aggs") or {}).items():
            lines.extend(
                [
                    "",
                    f"### {_safe(_chart_title(canonical_stats_field(str(field)), chart_language))}",
                    "",
                    L("| # | 值 | 数量 |", "| # | Value | Count |"),
                    "|---:|---|---:|",
                ]
            )
            for index, item in enumerate((rows or [])[:20], start=1):
                if not isinstance(item, dict):
                    continue
                lines.append(f"| {index} | {_safe(_agg_label(item, chart_language))} | {int(item.get('count') or 0):,} |")
    else:
        lines.extend(["", L("## 查询到的资产候选", "## Asset candidates"), ""])
    if run.action.value not in {"host_query", "stat_query"} and run.assets:
        asset_fields = (run.fields or list(dict.fromkeys(key for asset in run.assets for key in asset)))[:8]
        if run.asset_confidence:
            asset_fields = [*asset_fields, L("置信度", "Confidence")]
        lines.extend(
            [
                "| # | " + " | ".join(_safe(field) for field in asset_fields) + " |",
                "|---:|" + "|".join("---" for _ in asset_fields) + "|",
            ]
        )
        evidence_field = L("置信度", "Confidence")
        for index, asset in enumerate(run.assets, start=1):
            values = [
                GRADES.get(run.asset_confidence[index - 1], UNGRADED).label(lang)
                if field == evidence_field and index <= len(run.asset_confidence)
                else asset.get(field)
                for field in asset_fields
            ]
            lines.append(f"| {index} | " + " | ".join(_safe(value) for value in values) + " |")
        grades = grade_counts(run)
        if grades.get("recall"):
            lines.extend(
                [
                    "",
                    L(
                        f"> {grades['recall']:,} 条记录标为候选，归属仍需核对。",
                        f"> {grades['recall']:,} candidate records require an ownership check.",
                    ),
                ]
            )
        if grades.get("hypothesis"):
            lines.extend(
                [
                    "",
                    L(
                        f"> {grades['hypothesis']:,} 条记录标为待验证，需结合台账或权威来源复核归属。",
                        f"> {grades['hypothesis']:,} unverified records need corroboration from an authoritative source.",
                    ),
                ]
            )
        if run.assets_truncated:
            lines.extend(
                [
                    "",
                    L(
                        f"> 仅展示前 {len(run.assets):,} 条；本次查询实际返回 {run.result_count:,} 条。",
                        f"> Showing the first {len(run.assets):,} rows. The query returned {run.result_count:,}.",
                    ),
                ]
            )
    elif run.action.value not in {"host_query", "stat_query"}:
        lines.append(L("未返回可展示资产。", "No assets to show."))
    if run.source_resolutions:
        lines.extend(["", L("## 图标来源与匹配依据", "## Favicon source and match basis"), ""])
        for source in run.source_resolutions:
            lines.append(f"- {L('来源：', 'Source: ')}{_code(source.get('url'))} · {_safe(source.get('method'))}")
            if source.get("evidence_quote"):
                lines.append(f"- {L('公开证据：', 'Public evidence: ')}{_safe(source['evidence_quote'])}")
            if source.get("source_url"):
                url = quote(source["source_url"], safe=":/?=%&+;#@,")
                lines.append(f"- [{_safe(source.get('source_title') or source['source_url'])}]({url})")
        lines.append(L(
            "- 结果为图标 MurmurHash3 相同的候选；不代表视觉相似、同一组织或已确认漏洞。",
            "- Results are equal favicon MurmurHash3 candidates; they do not establish visual similarity, ownership or vulnerability.",
        ))
    if run.uses_model_summary():
        lines.extend(["", L("## AI 总结", "## AI summary"), "", normalize_summary_markdown(run.summary), ""])
    elif run.summary_source == "local" and run.action.value in {"host_query", "stat_query"} and run.summary:
        from core.agent import _local_generic_summary

        summary = _local_generic_summary(run, language=lang) if run.result_data else run.summary
        lines.extend(["", L("## 结构化解读", "## Structured interpretation"), "", normalize_summary_markdown(summary), ""])
    yes = L("是", "Yes")
    no = L("否", "No")
    if run.shows_scan_decision(scan_error=scan_error):
        lines.extend(["", L("## 扫描决策", "## Scan decision"), ""])
        lines.extend(
            [
                f"- {L('用户是否明确要求扫描：', 'User explicitly requested a scan: ')}{yes if run.scan_requested_by_user else no}",
                f"- {L('AI 是否建议扫描：', 'AI recommended a scan: ')}{yes if run.scan_recommended else no}",
                "- " + L("决策优先级：用户明确指令优先，AI 建议仅供参考。",
                         "Decision priority: explicit user instructions take priority; AI advice is advisory."),
                *([f"- {L('扫描范围：', 'Scan scope: ')}{_safe(run.scan_scope_note)}"] if run.scan_scope_note else []),
                f"- {L('判断理由：', 'Reason: ')}{_safe(run.scan_reason) or '-'}",
                f"- {L('目标数量：', 'Target count: ')}{len(run.scan_targets):,}",
                f"- {L('模板 ID：', 'Template IDs: ')}{', '.join(run.scan_template_ids) or '-'}",
                f"- {L('严重级别：', 'Severities: ')}{', '.join(run.scan_severities)}",
                f"- {L('执行状态：', 'Status: ')}`{_safe(scan_label(scan_status, lang))}`",
                f"- {L('扫描产物：', 'Scan artifact: ')}{run.scan_artifact or '-'}",
            ]
        )
        if scan_error:
            lines.append(f"- {L('扫描错误：', 'Scan error: ')}{_safe(scan_error)}")
        if run.scan_selection.get("enabled"):
            audit = run.scan_selection
            lines.extend(["", L("### AI 扫描目标筛选与去重", "### AI scan target selection"), "",
                          f"{audit.get('input_count', 0)} → {audit.get('selected_count', 0)}", "",
                          L("| 目标 | 决策 | 依据 |", "| Target | Decision | Reason |"), "|---|---|---|"])
            for row in audit.get("decisions", []):
                lines.append(f"| {_safe(row.get('target', ''))} | {_safe(row.get('action', ''))} | {_safe(row.get('reason', ''))} |")
    scan_section = _nuclei_report_section(run.scan_artifact, target_count=len(run.scan_targets), language=language)
    if scan_section:
        lines.extend(["", *scan_section])
    advice = (run.scan_advice or "").strip()
    if advice:
        lines.extend(["", L("## 修复建议", "## Remediation"), "", advice, ""])
    if run.route_events:
        lines.extend(
            [
                "",
                L("## 模型路由与用量", "## Model routing and usage"),
                "",
                L("| 任务 | 提供商 | 模型 | 回退 | 输入 | 输出 |", "| Task | Provider | Model | Fallback | Input | Output |"),
                "|---|---|---|---|---:|---:|",
            ]
        )
    for event in run.route_events:
        lines.append(
            "| {task} | {provider} | {model} | {fallback} | {input} | {output} |".format(
                task=_safe(route_task(event.get("task"), lang)),
                provider=_safe(event.get("provider")),
                model=_safe(event.get("model")),
                fallback=yes if event.get("fallback") else no,
                input=_safe(event.get("input_tokens")) or "-",
                output=_safe(event.get("output_tokens")) or "-",
            )
        )
    lines.extend(
        [
            "",
            L(
                "> FOFA 指纹代表资产暴露信息，不等同于已确认漏洞。Nuclei 结果也应由授权人员复核。",
                "> A FOFA fingerprint is exposure, not a confirmed vulnerability. Nuclei hits still need an authorized review.",
            ),
            "",
        ]
    )
    # Render all editions before replacing any previous report. Keep relative links stable.
    with TemporaryDirectory(dir=destination.parent) as folder:
        staged = Path(folder) / destination.name
        staged.write_text("\n".join(lines), encoding="utf-8")
        _write_html_editions(
            run, staged, scan_status=scan_status, scan_error=scan_error, language=language, html_suffix=html_suffix,
        )
        for path in Path(folder).iterdir():
            path.replace(destination.parent / path.name)
    run.report_artifact = str(destination.resolve())
    return destination


def _write_html_editions(
    run: AgentRun,
    destination: Path,
    *,
    scan_status: str,
    scan_error: str | None,
    language: str,
    html_suffix: str,
) -> None:
    chinese = destination.with_suffix(html_suffix)
    english = destination.with_name(f"{destination.stem}.en{html_suffix}")
    if language == "both":
        editions = (("zh", chinese, quote(english.name)), ("en", english, quote(chinese.name)))
    elif language == "en":
        editions = (("en", chinese, None),)
    else:
        editions = (("zh", chinese, None),)
    for edition, path, alternate in editions:
        write_html_report(
            run,
            path,
            scan_status=scan_status,
            scan_error=scan_error,
            language=edition,
            alternate_href=alternate,
        )


def _nuclei_report_section(artifact: str | None, *, target_count: int, language: str = "zh") -> list[str]:
    if not artifact:
        return []
    path = Path(artifact)
    if path.suffix != ".jsonl" or not path.is_file():
        return []
    try:
        result = load_nuclei_result(path, target_count=target_count)
    except OSError:
        return []
    markdown = format_nuclei_summary_markdown(result)
    body = markdown.splitlines()
    if body and body[0].startswith("# "):
        body[0] = "## Nuclei scan results" if language == "en" else "## Nuclei 扫描结果"
    return body
