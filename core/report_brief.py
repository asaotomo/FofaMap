"""Localized executive summary derived solely from the recorded run."""

from __future__ import annotations

from html import escape
from typing import TYPE_CHECKING

from core.evidence import grade_counts
from core.report_labels import english_count
from core.run_review import execution_counts, execution_labels, execution_notice

if TYPE_CHECKING:
    from core.agent import AgentRun


def executive_summary(run: AgentRun, lang: str, visible: int, mode: str) -> str:
    """Keep inventory, confidence and service observations in separate units."""
    en = lang == "en"
    facts: list[str] = []
    actions: list[str] = []
    total = run.result_count or len(run.assets)
    listed = len(run.assets)
    probe = run.liveness if isinstance(run.liveness, dict) else {}
    failed = bool(run.error) or run.state.value == "failed"
    if failed:
        facts.append(
            "The run ended early. The available evidence may be incomplete." if en else "任务未完成，当前证据可能不完整。"
        )
        actions.append(
            "Review the execution log before drawing conclusions." if en else "先核对执行记录和中止原因，再引用本次结论。"
        )
    handled_probe = False
    if run.action.value == "stat_query":
        from core.fields import canonical_stats_field
        from core.html_report import _agg_label, _chart_title

        data = run.result_data if isinstance(run.result_data, dict) else {}
        aggs = data.get("aggs") if isinstance(data.get("aggs"), dict) else {}
        populated = sum(1 for rows in aggs.values() if any(isinstance(item, dict) for item in (rows or [])))
        names = (", " if en else "、").join(
            _chart_title(canonical_stats_field(str(field)), lang) for field in aggs
        ) or ("none" if en else "无")
        facts.append(
            f"The index reports {english_count(int(total), 'match', 'matches')} across "
            f"{english_count(len(aggs), 'returned dimension')} ({populated:,} with buckets) · {names}."
            if en else f"索引共命中 {int(total):,} 条，返回 {len(aggs):,} 个统计维度（{populated:,} 个有返回桶）：{names}。"
        )
        total_number = int(total or 0)
        for field, rows in aggs.items():
            title = _chart_title(canonical_stats_field(str(field)), lang)
            items = [item for item in (rows or []) if isinstance(item, dict)]
            if not items:
                facts.append(
                    f"{title}: no buckets were returned; this neither proves absence nor supplies a distribution."
                    if en else f"{title}：本轮没有返回聚合桶，不能据此判断不存在该类资产，也无法分析该维度分布。"
                )
                continue
            top = items[0]
            top_count = int(top.get("count") or 0)
            top_share = f"{top_count / total_number:.1%}" if total_number else "—"
            top_label = _agg_label(top, lang)
            if len(items) == 1:
                facts.append(
                    f"{title}: only {top_label} ({top_count:,}, {top_share} of total) was returned; there is no second bucket to compare."
                    if en else f"{title}：仅返回 {top_label}（{top_count:,}，占总量 {top_share}），没有第二个取值可比较。"
                )
                continue
            second = items[1]
            second_count = int(second.get("count") or 0)
            second_share = f"{second_count / total_number:.1%}" if total_number else "—"
            pair_count = top_count + second_count
            pair_share = f"{pair_count / total_number:.1%}" if total_number else "—"
            second_label = _agg_label(second, lang)
            facts.append(
                f"{title}: {top_label} leads with {top_count:,} ({top_share}); {second_label} is next with "
                f"{second_count:,} ({second_share}); the top two total {pair_share}."
                if en else f"{title}：{top_label} 居首（{top_count:,}，{top_share}），其次 {second_label}（{second_count:,}）；"
                f"前两名合计 {pair_share}。"
            )
        facts.append(
            "Read each dimension separately: the API usually returns the top five buckets, shares use the total match "
            "count as denominator, and buckets from different dimensions are not additive."
            if en else "口径：每维通常只返回上游前 5 名，占比以查询总量为分母，不同维度的桶不可简单相加，也不等同于完整资产清单。"
        )
        actions.append(
            "Compare each distribution with a previous snapshot using the same query, time window and dimensions."
            if en else "与上一期相同查询、时间窗和维度的快照对比，关注头部桶及占比变化。"
        )
        actions.append(
            "Use asset search when per-asset or version review is needed; aggregate buckets alone do not prove "
            "a vulnerability or ownership."
            if en else "需要逐条资产或版本核验时改用资产检索；聚合桶本身不能证明漏洞或归属。"
        )
        if any(not any(isinstance(item, dict) for item in (rows or [])) for rows in aggs.values()):
            actions.append(
                "For dimensions with no returned buckets, check field support, permissions and the query scope before drawing conclusions."
                if en else "未返回桶的维度先核对字段支持、账号权限与查询范围，再决定是否调整统计口径。"
            )
        handled_probe = True
    elif run.action.value == "host_query":
        from core.alive_status import order_host_ports
        from core.host_profile import (
            host_domains,
            host_port_count,
            host_product_columns,
            host_product_names,
            host_protocols,
        )

        data = run.result_data if isinstance(run.result_data, dict) else {}
        ports = order_host_ports([item for item in (data.get("ports") or []) if isinstance(item, dict)])
        protocols = host_protocols(data)
        product_names = host_product_names(data)
        domains = host_domains(data)
        port_count = host_port_count(data)
        target = str(run.target or data.get("host") or data.get("ip") or ("" if en else "该主机"))
        ip = str(data.get("ip") or "")
        if en:
            target_text = target + (f" (IP {ip})" if ip and ip != target else "")
        else:
            target_text = target + (f"（IP {ip}）" if ip and ip != target else "")
        facts.append(
            f"The profile for {target_text or 'this host'} lists {english_count(port_count, 'indexed port')}, "
            f"{english_count(len(protocols), 'protocol')}, {english_count(len(product_names), 'product label')} "
            f"and {english_count(len(domains), 'associated domain')}."
            if en else f"{target_text or '该主机'}：FOFA Host 索引返回 {port_count:,} 个端口、"
            f"{len(protocols):,} 种协议、{len(product_names):,} 个产品标签、{len(domains):,} 个关联域名。"
        )
        if domains:
            shown_domains = ", ".join(domains[:8]) if en else "、".join(domains[:8])
            more_domains = "" if len(domains) <= 8 else (f" and {len(domains) - 8} more" if en else f" 等共 {len(domains)} 个")
            facts.append(("Domains: " if en else "关联域名：") + shown_domains + more_domains + ("." if en else "。"))
        if ports:
            entries = []
            for port in ports[:6]:
                names, _categories, _levels = host_product_columns(port.get("products"), lang)
                label = f"{port.get('port')}/{port.get('protocol') or '—'}"
                if names:
                    label += f" ({names})" if en else f"（{names}）"
                entries.append(label)
            more = "" if len(ports) <= 6 else (f" and {len(ports) - 6} more" if en else f" 等共 {len(ports)} 个")
            facts.append(
                ("Ports: " if en else "端口与产品：") + (", " if en else "、").join(entries) + more + ("." if en else "。")
            )
        elif port_count:
            facts.append(
                "The Host response is the compact aggregate form: port, protocol, product and category lists are "
                "available, but per-port details are not."
                if en else "本次 Host 响应为紧凑聚合模式：有端口、协议、产品、分类标签列表，但没有逐端口详情。"
            )
        else:
            facts.append(
                "Host API returned no port entries; this alone cannot establish that no ports are open."
                if en else "Host API 没有返回端口条目，不能仅凭这一点判断该主机没有开放端口。"
            )
        update_time = str(data.get("update_time") or "").strip()
        source_bits = [str(data.get("org") or "").strip(), f"ASN {data.get('asn')}" if data.get("asn") not in (None, "") else "",
                       str(data.get("country_name") or "").strip()]
        source_line = " · ".join(item for item in source_bits if item)
        if source_line or update_time:
            source_text = " · ".join(part for part in (
                source_line,
                (f"updated {update_time}" if en else f"更新时间 {update_time}") if update_time else "",
            ) if part)
            facts.append(("Source clues: " if en else "归属与索引线索：") + source_text + ("." if en else "。"))
        if probe.get("enabled") and "checked" in probe:
            checked = int(probe.get("checked") or 0)
            responsive = int(probe.get("responsive") or 0)
            share = f"{responsive / checked:.1%}" if checked else "—"
            facts.append(
                f"Of {english_count(checked, 'distinct target')} checked locally, {responsive:,} responded ({share}), "
                f"{int(probe.get('unresponsive') or 0):,} gave no response and "
                f"{int(probe.get('inconclusive') or 0):,} had inconclusive results."
                if en else f"本轮本地存活探测：{checked:,} 个目标中 {responsive:,} 个有响应（{share}），"
                f"{int(probe.get('unresponsive') or 0):,} 个未响应，{int(probe.get('inconclusive') or 0):,} 个结果未定。"
            )
            if probe.get("unverified_tls_responses"):
                facts.append(
                    f"{english_count(int(probe['unverified_tls_responses']), 'response')} marked * came after a retry "
                    "without certificate verification. Certificate validity remains unconfirmed."
                    if en else f"{int(probe.get('unverified_tls_responses') or 0):,} 个带 * 的响应来自忽略证书校验的重试，证书仍未验证。"
                )
        else:
            facts.append(
                "Local liveness was not enabled for this run; port reachability has not been verified."
                if en else "本轮未启用本地存活探测，端口当前可达性未验证；画像只代表 FOFA Host 索引观察。"
            )
        actions.append(
            "Have the owner reconcile the port and product list with the approved service inventory and change records."
            if en else "由负责人对照已批准的服务清单和变更记录，确认每个端口/产品是否仍在用以及是否应对公网开放。"
        )
        if probe.get("enabled") and "checked" in probe:
            actions.append(
                "Review * responses and any abnormal or inconclusive status against monitoring and service logs "
                "before changing availability."
                if en else "结合监控与服务日志复核带 * 的证书未验证响应以及异常、未定状态，再更新可用性判断。"
            )
        else:
            actions.append(
                "Enable liveness checking and rerun this host profile if current reachability must be verified."
                if en else "如需确认当前可达性，开启存活探测后重新运行该主机画像。"
            )
        actions.append(
            "Use separate authorized version or vulnerability validation when needed; an indexed port, HTTP "
            "response or product label is not proof of a vulnerability."
            if en else "需要确认版本或漏洞时另行按授权范围核验；开放端口、HTTP 响应或产品标签本身不证明漏洞。"
        )
        handled_probe = True
    elif not total:
        facts.append("No records were returned. Exposure remains unknown." if en else "本次没有返回记录，无法据此判断是否存在对外暴露。")
        actions.append(
            "Confirm the inventory scope and data availability with the asset owner."
            if en else "与资产负责人确认台账范围及数据可用性。"
        )
    else:
        facts.append(
            f"Records retrieved: {total:,}. Rows available for individual review: {listed:,}."
            if en else f"本次取回 {total:,} 条记录，报告内可逐条核对 {listed:,} 条。"
        )
        if visible and (mode != "full" or len(run.queries) > 1):
            facts.append(
                f"The primary query lists {english_count(visible, 'match', 'matches')}. "
                "Its count is separate from the combined results."
                if en else f"主查询可见 {visible:,} 条。该数值与本次汇总记录的统计口径不同。"
            )
        if mode != "full" or run.assets_truncated or listed < total:
            actions.append(
                "State the sample size and table limits when sharing these results."
                if en else "引用结论时注明取回规模与表内条数，避免将局部结果推及全部资产。"
            )
        grades = grade_counts(run)
        watch = sum(grades.get(k, 0) for k in ("hypothesis", "recall"))
        if watch:
            facts.append(
                f"Attribution still needs corroboration for {english_count(watch, 'candidate record')}."
                if en else f"有 {watch:,} 条候选记录的归属仍需交叉验证。"
            )
        actions.insert(
            int(failed),
            "Match candidates to the internal inventory and record the owner and supporting evidence."
            if en else "将候选记录与内部台账逐项核对，补充责任人和归属依据。",
        )
    if not handled_probe and probe.get("enabled") and "inconclusive" in probe:
        checked = int(probe.get("checked") or 0)
        responded = int(probe.get("responsive") or 0)
        if checked:
            facts.append(
                f"Service responses were recorded for {responded:,} of {english_count(checked, 'distinct target')} checked."
                if en else f"在实际检测的 {checked:,} 个不同目标中，{responded:,} 个有响应。"
            )
        if probe.get("unverified_tls_responses"):
            actions.append(
                "Review the certificate records for responses marked with an asterisk (*)."
                if en else "复核标有星号（*）的响应对应的证书记录。"
            )
        if probe.get("inconclusive") or probe.get("unresponsive") or probe.get("rate_limited"):
            actions.append(
                "Check monitoring and service logs before changing availability status."
                if en else "对照监控和服务日志复核异常响应及未定结果，再更新可用状态。"
            )
    if run.scan_artifact:
        actions.append(
            "Have an authorized reviewer validate each reported finding and record the disposition."
            if en else "由授权人员逐项核实已有检测发现，记录处置结论。"
        )
    title = "Executive summary" if en else "执行摘要"
    review = "Recommended follow-up" if en else "建议复核事项"
    counts = execution_counts(run.query_execution)
    basis = "Based on this run’s recorded evidence" if en else "依据本次任务记录生成"
    receipt = ""
    if labels := execution_labels(counts, lang):
        basis = "A completed plan may still return only a sample." if en else "策略全部执行后，仍可能只取回部分记录。"
        items = "".join(f"<div><dt>{label}</dt><dd>{value}</dd></div>" for label, value in labels)
        receipt = f'<dl class="receipt">{items}</dl>'
    if notice := execution_notice(counts, lang):
        receipt += f'<p class="plan-gap">{notice}</p>'
    return f"""
<section id="brief">
  <div class="section-head"><h2>{title}</h2><p>{basis}</p></div>
  {receipt}
  <div class="brief-grid">
    <div class="brief-facts">{''.join(f'<p>{escape(item)}</p>' for item in facts)}</div>
    <div class="follow-up"><h3>{review}</h3><ol>{''.join(f'<li>{escape(item)}</li>' for item in actions)}</ol></div>
  </div>
</section>"""


def observations(run: AgentRun, lang: str, notes: list[str]) -> str:
    """Chart distinct targets only when all categories share one denominator."""
    if not notes:
        return ""
    en = lang == "en"
    probe = run.liveness
    title = "Service responses" if en else "服务响应与检测边界"
    keys = ("responsive", "unresponsive", "inconclusive")
    labels = ("Responded", "No response", "Inconclusive") if en else ("有响应", "未响应", "结果未定")
    counts = [int(probe.get(key) or 0) for key in keys]
    checked = int(probe.get("checked") or 0)
    bar = ""
    if probe.get("enabled") and all(k in probe for k in keys) and checked > 0 and sum(counts) == checked and min(counts) >= 0:
        spans = []
        legend = []
        for key, label, n in zip(keys, labels, counts, strict=True):
            spans.append(f'<span class="{key}" style="flex:{n}"></span>')
            legend.append(f'<li><i class="{key}"></i>{label} <b>{n:,}</b> <small>{n / checked:.1%}</small></li>')
        bar = f'<div class="response-bar" aria-hidden="true">{"".join(spans)}</div><ul class="response-key">{"".join(legend)}</ul>'
    when = str(probe.get("checked_at") or "")
    caption = ("Observed at " if en else "观测时间 ") + when if when else ""
    return f"""
<section id="responses">
  <div class="section-head"><h2>{title}</h2><p>{escape(caption)}</p></div>
  {bar}
  <div class="response-notes">{''.join(f'<p>{escape(item)}</p>' for item in notes)}</div>
</section>"""
