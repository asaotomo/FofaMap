"""Self-contained HTML atlas for an Agent reconnaissance run."""

from __future__ import annotations

import base64
import html
import math
import re
from datetime import datetime
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from core.advisories import review_view
from core.agent import EVIDENCE_RANK, AgentRun, order_assets_by_confidence
from core.alive_status import alive_status_tone, is_alive_observation, order_host_ports
from core.evidence import GRADES, UNGRADED, grade_counts
from core.fields import canonical_stats_field
from core.host_profile import (
    host_domains,
    host_port_count,
    host_port_numbers,
    host_product_columns,
    host_product_details,
    host_product_names,
    host_protocols,
)
from core.report_brief import executive_summary, observations
from core.report_graph import entity_label, graph_section
from core.report_interactions import TABLE_INTERACTIONS
from core.report_labels import action_label, english_count, report_status, scan_label, state_label, strategy_label
from core.report_styles import CSS
from core.report_terms import attribution_note, field_label, route_task, site_confidence, site_evidence_summary, site_status
from core.run_review import execution_counts
from core.usage import run_usage_parts
from core.version import VERSION
from core.vulnerability_intent import vulnerability_view

_STUDIO_URL = "https://hx0studio.com/"
_GITHUB_URL = "https://github.com/asaotomo/FofaMap"
_PALETTE = ("#087b79", "#158d8d", "#389ea1", "#57aaaf", "#70b2bb", "#82bbc3", "#92c2cb", "#a1cbd1")
_METRIC_COLORS = ("#076a71", "#162e4a", "#162e4a", "#162e4a", "#14625b", "#8b5611")

_SOURCE = {
    "cli": ("命令行", "CLI"),
    "planner": ("首轮规划", "Initial plan"),
    "entity_resolution": ("官网线索", "Site lead"),
    "entity_public_evidence": ("公开主体证据", "Public entity evidence"),
    "public_research": ("公开资料", "Public research"),
    "php2shell": ("本地暴露面规则", "Local exposure rule"),
    "host": ("宿主规划", "Host plan"),
    "library": ("本地规则库", "Local rule library"),
    "threat-rule": ("本地规则库", "Local rule library"),
    "research": ("公开检索线索", "Public research"),
    "fallback": ("回退方案", "Fallback"),
    "membership": ("账号权限调整", "Membership adjustment"),
}
_COPY = {
    "zh": {
        "html_lang": "zh-CN",
        "title": "FofaMap 资产暴露面安全报告",
        "skip": "跳到报告正文",
        "nav": "报告目录",
        "overview": "概览",
        "charts": "图表",
        "analysis": "分析",
        "queries": "查询",
        "assets": "资产清单",
        "decision": "决策",
        "nav_meta": "安全报告",
        "studio": "Hx0 工作室",
        "slogan": "探索无极限",
        "logo_alt": "Hx0工作室 探索无极限",
        "export": "导出 CSV",
        "scope": "范围",
        "lang_switch": "EN",
        "eyebrow": "资产暴露面安全报告",
        "untitled": "资产复核",
        "no_model": "未接入模型。以下只呈现测绘事实。",
        "model_wrote": "分析由 {provider} {model} 撰写。",
        "lede": "结论只描述暴露面，指纹、标题和备案都不能单独证明漏洞存在。",
        "assets_unit": "项资产",
        "strategies_unit": "条策略",
        "primary": "主查询",
        "no_query": "无主查询",
        "sample": "样本资产",
        "sample_note": "本次取回的记录数",
        "pulled": "取回资产",
        "pulled_note": "本次全部取回的记录",
        "domains": "域名",
        "domains_note": "表内去重域名",
        "ips": "IP",
        "ips_note": "表内去重地址",
        "largest": "最大可见量",
        "largest_note": "单条查询的可见记录数",
        "high": "高置信",
        "high_note": "归属线索较强",
        "watch": "待复核",
        "watch_note": "待验证与候选合计",
        "evidence": "置信度分级",
        "charts_title": "抽样分布",
        "charts_note": "字段分布仅统计本次样本，无法代表全部资产。",
        "charts_full": "结果分布",
        "charts_full_note": "字段分布按本次全部取回的记录统计，并覆盖所选返回字段。",
        "charts_partial_note": "字段分布按本次全部取回的记录统计。主查询可见规模更大时，不能把取回部分写成该语句的全量分布。",
        "findings_h": "结果结论",
        "coverage_h": "抽样说明",
        "coverage_range_h": "结果范围",
        "coverage_full_body": "主查询可见 {visible}。本次取回 {pulled}。可见结果已全部纳入，结论按全部取回记录书写。",
        "coverage_stop_cap": "已达到本次取回上限，没有继续翻页。",
        "coverage_partial_limit": "图表和结论只统计取回记录，不能代表该语句的全量资产。",
        "coverage_visible": "主查询可见规模",
        "coverage_sampled": "本次抽查",
        "coverage_stop_user": "已达到本次抽样上限，没有继续翻页。",
        "coverage_stop_page": "分页窗口已用尽，可见结果没有抽完。",
        "coverage_stop_done": "可见结果已纳入本次样本。",
        "coverage_limit": "抽样只用于查看资产形态，不能代表该语句的全量资产。",
        "population_title": "总体分布",
        "population_note": "来自 FOFA 对主查询的统计，不是下面的抽样表。产品字段不能聚合，产品分布仍以抽样为准。",
        "population_note_full": "来自 FOFA 对主查询的统计，描述该语句的可见结果。产品字段不能聚合。",
        "query_chart": "语句可见量",
        "product_chart": "产品分布",
        "port_chart": "端口分布",
        "token_chart": "模型用量",
        "unknown": "未识别",
        "other": "其他",
        "analysis_title": "智能分析、点评与建议",
        "analysis_h": "分析",
        "review_h": "点评",
        "advice_h": "建议",
        "analysis_empty": "模型没有单独写出结论。",
        "review_empty": "模型没有按证据分列点评。",
        "advice_empty": "模型没有单独给出处置建议。",
        "analysis_fine": "以上文字来自已接入模型，只解释本次返回的测绘样本。指纹、标题和备案都不能单独证明漏洞存在。",
        "analysis_fine_full": "以上文字来自已接入模型，解释本次全部取回的记录。指纹、标题和备案都不能单独证明漏洞存在。",
        "brief": "测绘简报",
        "brief_note": "本次没有模型路由记录，下面是程序根据命中整理的简报。",
        "no_model_title": "分析",
        "no_model_note": "未接入可用模型",
        "no_model_body": "本次没有模型分析、点评或建议。下面各节只收录查询、资产、证据和扫描决策。",
        "query_title": "查询策略",
        "query_note": "{count} 条已执行语句。总量是 FOFA 可见规模，取样是本次实际拉回的记录。",
        "query_note_full": "{count} 条已执行语句。总量是 FOFA 可见规模，取回是本次实际拉回的记录。",
        "th_pulled": "取回",
        "th_source": "来源",
        "th_strategy": "策略",
        "th_purpose": "目的",
        "th_query": "语句",
        "th_visible": "可见量",
        "th_sample": "取样",
        "th_new": "新增",
        "reflect": "动态反思",
        "asset_title": "资产样本",
        "asset_note": "共 {count} 条进入本页。筛选只作用于这张表。",
        "asset_full": "资产清单",
        "asset_full_note": "共 {count} 条进入本页。筛选只作用于这张表。",
        "asset_empty": "未返回可展示资产。",
        "filter": "筛选",
        "filter_ph": "主机、标题、产品、端口",
        "evidence_col": "置信度",
        "truncated": "表内为前 {shown} 条样本，本次计数为 {total}。",
        "truncated_full": "表内展示 {shown} 条，本次共取回 {total} 条。",
        "showing": "显示",
        "rows": "条",
        "sites": "网站候选",
        "sites_note": "网站关联表示域名与主体的关联强度。资产表中的待验证指具体服务归属尚未确认。",
        "status": "状态",
        "url": "URL",
        "confidence": "置信度",
        "evidence_col2": "证据",
        "host_title": "主机画像",
        "org": "组织",
        "region": "地域",
        "country": "国家/地区",
        "asn": "ASN",
        "category": "分类",
        "level": "等级",
        "missing": "未返回",
        "port": "端口",
        "protocol": "协议",
        "product": "产品",
        "updated": "更新时间",
        "stats_title": "统计聚合",
        "stats_total": "总量",
        "distinct_ip": "独立 IP",
        "distinct_ipc": "独立 C 段",
        "data_time": "数据时间",
        "value": "值",
        "count": "数量",
        "share": "占比",
        "scan_title": "扫描决策",
        "findings_title": "漏洞扫描结果",
        "findings_empty": "已执行扫描，未发现命中。",
        "findings_note": "命中来自已授权的 Nuclei 扫描，仍需人工复核，不能单独写成已确认漏洞。",
        "fix_h": "修复建议",
        "th_sev": "严重级别",
        "th_site": "站点",
        "th_check": "检测项",
        "th_detail": "命中详情",
        "user_scan": "用户要求扫描",
        "model_scan": "模型建议扫描",
        "targets": "候选目标",
        "templates": "模板",
        "severity": "严重级别",
        "artifact": "产物",
        "yes": "是",
        "no": "否",
        "none": "无",
        "no_reason": "没有额外判断理由。",
        "started": "任务开始",
        "elapsed": "任务耗时",
        "tokens": "Token 消耗",
        "models_title": "模型路由",
        "models_note": "只记录本次任务实际调用的提供商和用量。",
        "models_empty": "本次没有模型调用记录。",
        "task": "任务",
        "provider": "提供商",
        "model": "模型",
        "fallback": "回退",
        "input": "输入",
        "output": "输出",
        "timeline": "执行过程",
        "steps": "步",
        "disclaimer": "FOFA 指纹表示暴露面，不等同于已确认漏洞。扫描结果需要授权人员复核。",
        "studio_line": f"本报告由 FofaMap V{VERSION} 生成。",
        "site_label": "官网",
        "github_label": "GitHub",
        "scope_title": "评估范围与证据",
        "scope_note": "证据等级描述归属线索的强弱。样本范围见下方说明。",
        "scope_note_full": "证据等级描述归属线索的强弱，与漏洞严重程度无关。",
        "range_h": "本次范围",
        "fields_label": "返回字段",
        "sample_vs": "样本 / 计数",
        "listed_vs": "表内 / 取回",
        "visible_label": "最大可见量",
        "legend_h": "证据等级",
        "legend_precision": "线索较强，仍需负责人确认归属。",
        "legend_balanced": "有一定关联，需对照内部台账。",
        "legend_hypothesis": "已有假设，缺少独立佐证。",
        "legend_recall": "仅作线索保留，归属尚不明确。",
        "priority_h": "优先查看",
        "priority_empty": "本次没有可点名的资产样本。",
        "boundary_h": "处置边界",
        "boundary_body": "指纹、标题和备案只说明暴露面，不能单独写成已确认漏洞。需要验证时，应另行审批目标、模板和严重级别。",
        "lead": "本页样本 {sample} 条，任务计数 {count}。产品较集中的是 {products}。高置信 {high} 条，待交叉验证 {watch} 条。",
        "lead_plain": "本页样本 {sample} 条，任务计数 {count}。高置信 {high} 条，待交叉验证 {watch} 条。",
        "lead_full": "本次取回 {count} 条，已覆盖主查询可见结果。产品较集中的是 {products}。高置信 {high} 条，待交叉验证 {watch} 条。",
        "lead_full_plain": "本次取回 {count} 条，已覆盖主查询可见结果。高置信 {high} 条，待交叉验证 {watch} 条。",
        "lead_partial": "本次取回 {count} 条。产品较集中的是 {products}。高置信 {high} 条，待交叉验证 {watch} 条。",
        "lead_partial_plain": "本次取回 {count} 条。高置信 {high} 条，待交叉验证 {watch} 条。",
        "alive_note": (
            "收到 HTTP 响应（含 4xx、5xx）或建立 TCP 连接，均不能证明业务正常。"
            "存活状态带 * 表示证书校验失败后忽略证书校验重试得到 HTTP 响应，只说明服务有响应，不代表证书有效。"
            "TLS 表示重试后握手或验证仍未完成。超时或连接失败不足以判定下线。"
        ),
    },
    "en": {
        "html_lang": "en",
        "title": "FofaMap asset exposure report",
        "skip": "Skip to report",
        "nav": "Report",
        "overview": "Overview",
        "charts": "Charts",
        "analysis": "Analysis",
        "queries": "Queries",
        "assets": "Assets",
        "decision": "Decision",
        "nav_meta": "Security report",
        "studio": "Hx0 Studio",
        "slogan": "Explore without limits",
        "logo_alt": "Hx0 Studio",
        "export": "Export CSV",
        "scope": "Scope",
        "lang_switch": "中文",
        "eyebrow": "Asset exposure report",
        "untitled": "Asset review",
        "no_model": "No model was connected. The sections below are observed facts only.",
        "model_wrote": "Briefing written by {provider} {model}.",
        "lede": "Findings describe exposure only. A fingerprint, title, or ICP filing does not by itself prove a vulnerability.",
        "assets_unit": "assets",
        "strategies_unit": "strategies",
        "primary": "Primary query",
        "no_query": "No primary query",
        "sample": "Sample assets",
        "sample_note": "Rows retrieved in this run",
        "pulled": "Retrieved assets",
        "pulled_note": "Every row retrieved for this run",
        "domains": "Domains",
        "domains_note": "Distinct in table",
        "ips": "IPs",
        "ips_note": "Distinct in table",
        "largest": "Largest query",
        "largest_note": "Matches in one query",
        "high": "High confidence",
        "high_note": "Stronger attribution clues",
        "watch": "Needs review",
        "watch_note": "Unverified + candidate",
        "evidence": "Confidence levels",
        "charts_title": "Sample distribution",
        "charts_note": "Field distributions describe the sample retrieved for this run.",
        "charts_full": "Result distribution",
        "charts_full_note": "Field distributions count all retrieved rows.",
        "charts_partial_note": "Field distributions count only the rows retrieved for this run.",
        "findings_h": "Result",
        "coverage_range_h": "Result range",
        "coverage_full_body": (
            "The primary query had {visible}. This run retrieved {pulled}. "
            "The conclusion covers all retrieved rows."
        ),
        "coverage_stop_cap": "The retrieval cap was reached, so paging stopped.",
        "coverage_partial_limit": "Charts and the conclusion count retrieved rows only. They are not the full query population.",
        "coverage_h": "Sampling note",
        "coverage_visible": "Visible on the primary query",
        "coverage_sampled": "Rows retrieved",
        "coverage_stop_user": "The sample cap was reached, so paging stopped.",
        "coverage_stop_page": "The page window ended before the visible results were exhausted.",
        "coverage_stop_done": "The visible results are included in this sample.",
        "coverage_limit": "The sample describes only the retrieved records. It may differ from the full result set.",
        "population_title": "Population",
        "population_note": "FOFA statistics for the primary query, not the sample table. Product cannot be aggregated.",
        "population_note_full": "FOFA statistics for the primary query. Product cannot be aggregated.",
        "query_chart": "Visible query volume",
        "product_chart": "Products",
        "port_chart": "Ports",
        "token_chart": "Model usage",
        "unknown": "Unidentified",
        "other": "Other",
        "analysis_title": "Analysis, review, and recommendations",
        "analysis_h": "Analysis",
        "review_h": "Review",
        "advice_h": "Recommendations",
        "analysis_empty": "The model did not write a separate conclusion.",
        "review_empty": "The model did not separate the evidence review.",
        "advice_empty": "The model did not write recommendations.",
        "analysis_fine": (
            "This briefing comes from the connected model and explains only the returned sample. "
            "A fingerprint, title, or filing is not a confirmed vulnerability."
        ),
        "analysis_fine_full": (
            "This briefing comes from the connected model and explains every retrieved row. "
            "A fingerprint, title, or filing is not a confirmed vulnerability."
        ),
        "brief": "Survey brief",
        "brief_note": "No model route was recorded. The note below is assembled from the hits.",
        "no_model_title": "Analysis",
        "no_model_note": "No connected model",
        "no_model_body": (
            "No model analysis, review, or recommendation was produced. "
            "Later sections list queries, assets, evidence, and the scan decision."
        ),
        "query_title": "Query strategy",
        "query_note": "This run executed {count}. The table compares visible FOFA totals with sample sizes.",
        "query_note_full": "This run executed {count}. The table compares visible FOFA totals with retrieved row counts.",
        "th_pulled": "Retrieved",
        "th_source": "Source",
        "th_strategy": "Strategy",
        "th_purpose": "Purpose",
        "th_query": "Query",
        "th_visible": "Visible",
        "th_sample": "Sample",
        "th_new": "New",
        "reflect": "Reflection",
        "asset_title": "Asset sample",
        "asset_note": "This page contains {count}. Filters apply only to this table.",
        "asset_full": "Asset list",
        "asset_full_note": "This page contains {count}. Filters apply only to this table.",
        "asset_empty": "No assets to display.",
        "filter": "Filter",
        "filter_ph": "Host, title, product, port",
        "evidence_col": "Confidence",
        "truncated": "The table shows the first {shown} from a sample of {total}.",
        "truncated_full": "The table shows {shown} of {total} retrieved.",
        "showing": "Showing",
        "rows": "rows",
        "sites": "Website candidates",
        "sites_note": "Site association measures the domain link. Unverified refers to ownership of individual services.",
        "status": "Status",
        "url": "URL",
        "confidence": "Confidence",
        "evidence_col2": "Evidence",
        "host_title": "Host profile",
        "org": "Organization",
        "region": "Region",
        "country": "Country",
        "asn": "ASN",
        "category": "Category",
        "level": "Level",
        "missing": "Not returned",
        "port": "Port",
        "protocol": "Protocol",
        "product": "Product",
        "updated": "Updated",
        "stats_title": "Aggregate statistics",
        "stats_total": "Total",
        "distinct_ip": "Distinct IPs",
        "distinct_ipc": "Distinct C segments",
        "data_time": "Data time",
        "value": "Value",
        "count": "Count",
        "share": "Share",
        "scan_title": "Scan decision",
        "findings_title": "Vulnerability scan results",
        "findings_empty": "The scan finished with no findings.",
        "fix_h": "Remediation",
        "findings_note": (
            "Findings come from an authorized Nuclei scan and still need human review. "
            "They are not confirmed vulnerabilities by themselves."
        ),
        "th_sev": "Severity",
        "th_site": "Site",
        "th_check": "Check",
        "th_detail": "Detail",
        "user_scan": "User requested a scan",
        "model_scan": "Model recommends a scan",
        "targets": "Candidate targets",
        "templates": "Templates",
        "severity": "Severities",
        "artifact": "Artifact",
        "yes": "Yes",
        "no": "No",
        "none": "None",
        "no_reason": "No additional reason was recorded.",
        "started": "Started",
        "elapsed": "Elapsed",
        "tokens": "Tokens",
        "models_title": "Model route",
        "models_note": "Providers and token counts for this run only.",
        "models_empty": "No model calls were recorded.",
        "task": "Task",
        "provider": "Provider",
        "model": "Model",
        "fallback": "Fallback",
        "input": "Input",
        "output": "Output",
        "timeline": "Execution",
        "steps": "steps",
        "disclaimer": "A FOFA fingerprint is exposure, not a confirmed vulnerability. Scan results need review by an authorized person.",
        "studio_line": f"Generated by FofaMap V{VERSION}.",
        "site_label": "Website",
        "github_label": "GitHub",
        "scope_title": "Scope and evidence",
        "scope_note": "Confidence describes the strength of attribution evidence for the sample.",
        "scope_note_full": "Confidence describes the strength of attribution evidence. Vulnerability severity is assessed separately.",
        "range_h": "This run",
        "fields_label": "Returned fields",
        "sample_vs": "Sample / count",
        "listed_vs": "Listed / retrieved",
        "visible_label": "Largest visible count",
        "legend_h": "Evidence grades",
        "legend_precision": "Strong clues still require owner confirmation.",
        "legend_balanced": "Compare with the internal inventory.",
        "legend_hypothesis": "A hypothesis needs independent support.",
        "legend_recall": "A lead with uncertain attribution.",
        "priority_h": "Review first",
        "priority_empty": "This run has no named asset sample.",
        "boundary_h": "Decision boundary",
        "boundary_body": (
            "A fingerprint, title, or filing shows exposure only. It is not a confirmed vulnerability. "
            "Verification needs a separate approval of targets, templates, and severities."
        ),
        "lead": (
            "This page shows {sample} out of {count} sampled. "
            "The most frequent products include {products}. High confidence: {high}. Awaiting review: {watch}."
        ),
        "lead_plain": (
            "This page shows {sample} out of {count} sampled. High confidence: {high}. Awaiting review: {watch}."
        ),
        "lead_full": (
            "This run retrieved {count}, covering all visible results of the primary query. "
            "The most frequent products include {products}. High confidence: {high}. Awaiting review: {watch}."
        ),
        "lead_full_plain": (
            "This run retrieved {count}, covering all visible results of the primary query. "
            "High confidence: {high}. Awaiting review: {watch}."
        ),
        "lead_partial": (
            "This run retrieved {count}. The most frequent products include {products}. High confidence: {high}. Awaiting review: {watch}."
        ),
        "lead_partial_plain": ("This run retrieved {count}. High confidence: {high}. Awaiting review: {watch}."),
        "alive_note": (
            "An HTTP response (including 4xx or 5xx) or a TCP connection alone cannot establish service health. "
            "An asterisk (*) marks a response over an unverified connection. "
            "TLS means the handshake or verification still failed after retry. "
            "A timeout or connection failure cannot confirm removal."
        ),
    },
}
_SKIP_FIELDS = {"body", "header", "banner", "icon", "structinfo"}
_CHART_ORDER = (
    "domain",
    "country",
    "country_name",
    "region",
    "city",
    "port",
    "protocol",
    "base_protocol",
    "server",
    "product",
    "product_category",
    "os",
    "title",
    "status_code",
    "org",
    "asn",
    "as",
    "icp",
    "alive_status",
)
_CHART_TITLES = {
    "zh": {
        "domain": "域名分布",
        "country": "国家分布",
        "country_name": "国家或地区",
        "region": "区域分布",
        "city": "城市分布",
        "port": "端口分布",
        "protocol": "协议分布",
        "base_protocol": "传输协议",
        "server": "服务器分布",
        "product": "产品分布",
        "product_category": "产品类别",
        "os": "系统分布",
        "title": "标题分布",
        "status_code": "状态码分布",
        "org": "组织分布",
        "asn": "ASN 分布",
        "as": "ASN 分布",
        "icp": "备案分布",
        "asset_type": "资产类型",
        "fid": "特征 ID",
        "fidv2": "特征 ID v2",
        "alive_status": "存活检测（按记录）",
    },
    "en": {
        "domain": "Domains",
        "country": "Countries",
        "country_name": "Countries and regions",
        "region": "Regions",
        "city": "Cities",
        "port": "Ports",
        "protocol": "Protocols",
        "base_protocol": "Transport",
        "server": "Servers",
        "product": "Products",
        "product_category": "Product categories",
        "os": "Operating systems",
        "title": "Titles",
        "status_code": "Status codes",
        "org": "Organizations",
        "asn": "ASN",
        "as": "ASN",
        "icp": "ICP filings",
        "asset_type": "Asset types",
        "fid": "FID",
        "fidv2": "FIDv2",
        "alive_status": "Liveness by row",
    },
}
_ALIVE_LABELS = {
    "zh": {
        "TLS": "TLS 未完成",
        "Deferred": "暂停未测",
        "Open": "端口开放",
        "Timeout": "超时",
        "ConnErr": "连接失败",
        "DNS": "解析失败",
        "Error": "探测失败",
        "N/A": "不适用",
    },
    "en": {
        "TLS": "TLS incomplete",
        "Deferred": "Deferred, unchecked",
        "Open": "Port open",
        "Timeout": "Timeout",
        "ConnErr": "Connection failed",
        "DNS": "DNS failed",
        "Error": "Probe failed",
        "N/A": "Not applicable",
    },
}
_SECTION_GROUP = {
    "结论": "analysis",
    "Conclusion": "analysis",
    "数据分析": "analysis",
    "Data analysis": "analysis",
    "高置信资产": "review",
    "High-confidence assets": "review",
    "风险与暴露面": "review",
    "Exposure": "review",
    "证据边界与噪声": "review",
    "Evidence limits": "review",
    "覆盖缺口": "review",
    "Coverage gaps": "review",
    "处置优先级": "advice",
    "Priority actions": "advice",
}


def write_html_report(
    run: AgentRun,
    destination: Path,
    *,
    scan_status: str = "not_requested",
    scan_error: str | None = None,
    language: str = "zh",
    alternate_href: str | None = None,
) -> Path:
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(
        render_html_report(
            run,
            scan_status=scan_status,
            scan_error=scan_error,
            language=language,
            alternate_href=alternate_href,
        ),
        encoding="utf-8",
    )
    return destination


def render_html_report(
    run: AgentRun,
    *,
    scan_status: str = "not_requested",
    scan_error: str | None = None,
    language: str = "zh",
    alternate_href: str | None = None,
) -> str:
    order_assets_by_confidence(run)
    lang = "en" if language == "en" else "zh"
    text = _COPY[lang]
    en = lang == "en"
    generated = datetime.now().astimezone().strftime("%Y-%m-%d · %H:%M %z" if en else "%Y 年 %m 月 %d 日 · %H:%M %z")
    model = _model_event(run)
    visible, _, _ = _coverage_facts(run)
    details = {"host_query": "host", "stat_query": "stats"}.get(run.action.value, "assets")
    fields = _asset_fields(run) if details == "assets" else []
    detail_label = {"host": text["host_title"], "stats": text["stats_title"]}.get(details, text["assets"])
    # Construct the contents from actual sections so empty runs have no dead links.
    status_notes = _liveness_summary(run.liveness, lang) if run.liveness else []
    advisory_label = "Advisories" if en else "公告"
    if run.advisory_review.get("purpose") == "background":
        advisory_label = "Background" if en else "背景"
    sections = [
        ("overview", text["overview"], _hero(run, generated, model, lang, text) + _metrics(run, text)),
        ("brief", "Summary" if en else "摘要", executive_summary(run, lang, visible, _result_mode(run))),
        ("relationships", "Relationships" if en else "关系图谱", graph_section(run, fields, lang) if details == "assets" else ""),
        ("advisories", advisory_label, _advisories(run, lang)),
        ("icon-source", "Favicon source" if en else "图标来源", _icon_sources(run, lang)),
        ("identity-source", "Identity evidence" if en else "主体证据", _identity_sources(run, lang)),
        ("public-research", "Public research" if en else "公开资料", _public_research(run, lang)),
        ("responses", "Responses" if en else "响应", observations(run, lang, status_notes)),
        ("analysis", text["analysis"], _analysis(run, model, text)),
        ("scope", text["scope"], _dossier(run, lang, text)),
        ("population", "Population" if en else "总体", _population(run, text)),
        ("charts", text["charts"], "" if run.action.value in {"stat_query", "host_query"} else _charts(run, lang, text)),
        (details, detail_label, _host_or_stats(run, text) if details != "assets" else _assets(run, lang, text, fields)),
        ("websites", text["sites"], _websites(run, text)),
        ("decision", text["decision"], _scan(run, scan_status, scan_error, text) if run.shows_scan_decision(scan_error=scan_error) else ""),
        ("queries", text["queries"], _queries(run, lang, text)),
        ("models", "Models" if en else "模型", _models(run, text)),
    ]
    nav = "".join(f'<a href="#{key}">{label}</a>' for key, label, body in sections if body)
    return "\n".join([
        _document_start(run, text, alternate_href, nav),
        *(body for _, _, body in sections if body),
        _timeline(run, lang, text),
        _document_end(run, text),
    ])


def _document_start(run: AgentRun, text: dict[str, Any], alternate_href: str | None, nav: str) -> str:
    title = _esc(run.intent or text["untitled"])
    doc_title, _eyebrow, _lede = _report_context(run, text)
    en = text["html_lang"] == "en"
    switch = ""
    if alternate_href and not re.search(r"[:/\\]", alternate_href):
        switch = f'<a class="lang" href="{_esc(alternate_href)}" hreflang="{"zh" if en else "en"}">{text["lang_switch"]}</a>'
    return f"""<!DOCTYPE html>
<html lang="{text["html_lang"]}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="author" content="Hx0 Studio">
<meta name="referrer" content="no-referrer">
<title>{_esc(doc_title)} · {title}</title>
<style>
{CSS}
</style>
</head>
<body>
<a class="skip" href="#overview">{text["skip"]}</a>
<header class="nav">
  <div class="nav-inner">
    <a class="brand" href="#overview">{_img("hx0-mark.png", "nav-mark", "")}FofaMap</a>
    <nav class="rail" aria-label="{text["nav"]}">{nav}</nav>
    <div class="actions">
      {switch}
      <button type="button" id="print-report">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" aria-hidden="true">
          <path d="M6 9V3h12v6M6 18H3V9h18v9h-3M6 14h12v7H6zM16 11.5h2"/>
        </svg>{"Print / PDF" if en else "打印 / PDF"}
      </button>
    </div>
  </div>
</header>
<div class="sheet">
<main>"""


def _report_context(run: AgentRun, text: dict[str, Any]) -> tuple[str, str, str]:
    """Document title, eyebrow and caution line for the report's action type."""
    en = text["html_lang"] == "en"
    if run.action.value == "stat_query":
        short = "Statistical aggregation report" if en else "统计聚合报告"
        lede = (
            "Aggregate buckets describe the current query (usually the top few per dimension); "
            "they are not a complete inventory or proof of a vulnerability."
            if en else "统计结果为当前查询的聚合桶（通常每维前几名），不等同于完整资产清单或漏洞结论。"
        )
    elif run.action.value == "host_query":
        short = "Host asset profile report" if en else "主机资产画像报告"
        lede = (
            "Host facts come from the FOFA Host index; local liveness probes only show an HTTP/TCP response "
            "at this time, not a vulnerability or authorization."
            if en else "主机画像来自 FOFA Host 索引；本地存活探测仅表示本次 HTTP/TCP 响应，不证明漏洞或授权状态。"
        )
    else:
        return text["title"], text["eyebrow"], text["lede"]
    return f"FofaMap {short}", short, lede


def _hero(run: AgentRun, generated: str, model: dict[str, Any] | None, lang: str, text: dict[str, Any]) -> str:
    en = lang == "en"
    state, attention = report_status(run, lang)
    status = "attention" if attention else "normal"
    action = action_label(run.action.value, lang)
    if model and run.uses_model_summary():
        source = text["model_wrote"].format(
            provider=_esc(model.get("provider") or ("model" if en else "模型")),
            model=_esc(model.get("model") or ""),
        )
    elif run.route_events:
        source = "Model activity is recorded in the appendix." if en else "模型调用情况详见附录。"
    else:
        source = "Compiled from local records." if en else "依据本次记录整理。"
    slices = _evidence_slices(run, lang)
    if slices and run.action.value not in {"stat_query", "host_query"}:
        panel = f'<p>{text["evidence"]}</p><div>{_donut(slices, center=text["evidence"])}{_legend(slices)}</div>'
    else:
        label = {"stat_query": text["stats_total"], "host_query": text["port"]}.get(run.action.value, text["pulled"])
        amount = run.result_count or len(run.assets)
        if run.action.value == "host_query":
            amount = host_port_count(run.result_data)
        panel = f'<p>{label}</p><div class="readout">{_num(amount)}</div><p>{text["studio"]} · FofaMap v{VERSION}</p>'
    lines = "".join(
        f'<path d="M0 {260 + i * 5} C260 {50 + i * 9},360 {480 - i * 13},620 {240 - i * 5} S940 {160 + i * 10},1200 {40 + i * 6}"/>'
        for i in range(24)
    )
    _doc_title, eyebrow, lede = _report_context(run, text)
    jump = ""
    if run.assets and run.action.value not in {"stat_query", "host_query"}:
        jump = f'<a class="asset-jump" href="#assets">{"Review rows" if en else "复核明细"} <span aria-hidden="true">↓</span></a>'
    return f"""
<section class="hero" id="overview">
  <svg class="contours" aria-hidden="true" viewBox="0 0 1200 320" preserveAspectRatio="none">{lines}</svg>
  <div class="hero-copy">
    <p class="eyebrow"><span></span>{_esc(eyebrow)}</p>
    <h1 dir="auto">{_esc(run.intent or text["untitled"])}</h1>
    <p class="run-meta"><span class="run-status {status}">{_esc(state)}</span>{_esc(action)}
      <span class="generated">{"Generated" if en else "报告生成于"} {generated}</span></p>
    <p class="runid">{"Run" if en else "任务编号"} &nbsp;{_esc(run.id)}</p>
  </div>
  <aside class="hero-chart">{panel}</aside>
</section>
<div class="source-note"><span>{source} {_esc(lede)}</span>{jump}</div>"""


def _method(run: AgentRun, lang: str, text: dict[str, Any]) -> str:
    selection_meta = ""
    if run.selection:
        selection = run.selection
        selected = selection.get("fields") or []
        # Keep the exact API keys in the selection receipt. The table headers use localized labels.
        selected_fields = ", ".join(map(str, selected)) or "—"
        if lang == "en":
            source_label = "AI selection (validated)" if selection.get("source") == "ai" else "Local fallback"
            selection_meta = (
                f'<p class="meta">Fields and pages · {source_label} · {english_count(len(selected), "field")} · '
                f'{_esc(selected_fields)} · Page limit {_esc(selection.get("max_pages", "—"))} · '
                f'Row limit {_esc(selection.get("max_records", "—"))} · Page size {_esc(selection.get("size", "—"))}</p>'
            )
        else:
            source_label = "AI 选择（已校验）" if selection.get("source") == "ai" else "本地规则回退"
            selection_meta = (
                f'<p class="meta">本次字段与页数 · {source_label} · 共 {len(selection.get("fields") or []):,} 个字段：'
                f'{_esc(selected_fields)} · 最多 {_esc(selection.get("max_pages", "-"))} 页 / '
                f'{_esc(selection.get("max_records", "-"))} 条（每页 {_esc(selection.get("size", "-"))} 条）</p>'
            )
    query = f'<p class="kicker">{text["primary"]}</p><p class="query">{_esc(run.query)}</p>' if run.query else ""
    return f'<div class="method">{query}{selection_meta}<p class="meta">{_usage_line(run, lang, text)}</p></div>'


def _metrics(run: AgentRun, text: dict[str, Any]) -> str:
    domains = {str(asset.get("domain") or "").strip() for asset in run.assets if asset.get("domain")}
    ips = {str(asset.get("ip") or "").strip() for asset in run.assets if asset.get("ip")}
    largest = max((q.available_count for q in run.queries if q.available_count is not None), default=run.population_size or None)
    evidence = grade_counts(run)
    asset_label = text["sample"] if _result_mode(run) == "sample" else text["pulled"]
    asset_note = text["sample_note"] if _result_mode(run) == "sample" else text["pulled_note"]
    cards = [
        ("sample", asset_label, _num(run.result_count or len(run.assets)), asset_note),
        ("domains", text["domains"], _num(len(domains)), text["domains_note"]),
        ("ips", text["ips"], _num(len(ips)), text["ips_note"]),
        ("largest", text["largest"], _num(largest), text["largest_note"]),
        ("high", text["high"], _num(evidence.get("precision", 0)), text["high_note"]),
        ("watch", text["watch"], _num(evidence.get("recall", 0) + evidence.get("hypothesis", 0)), text["watch_note"]),
    ]
    if run.verification_fields:
        en = text["html_lang"] == "en"
        cards[3] = ("largest", "Index prefilter" if en else "索引预筛量", _num(largest),
                    "Not an affected-asset total" if en else "未经过本地版本核验，不代表受影响总数")
    if not evidence:
        cards = cards[:4]
    if run.action.value == "stat_query":
        en = text["html_lang"] == "en"
        data = run.result_data if isinstance(run.result_data, dict) else {}
        aggs = data.get("aggs") if isinstance(data.get("aggs"), dict) else {}
        populated = sum(1 for rows in aggs.values() if any(isinstance(item, dict) for item in (rows or [])))
        names = " · ".join(_chart_title(canonical_stats_field(str(field)), "en" if en else "zh") for field in aggs)
        dim_note = (f"{populated} / {len(aggs)} 个维度有返回桶" if not en else
                    f"{populated} of {english_count(len(aggs), 'dimension')} returned buckets")
        if names:
            dim_note += " · " + names
        cards = [
            ("total", text["stats_total"], _num(run.result_count), text["stats_title"]),
            ("dimensions", "Dimensions" if en else "统计维度", _num(len(aggs)), _esc(dim_note)),
            ("ip", text["distinct_ip"], _num((data.get("distinct") or {}).get("ip")), text["stats_title"]),
            ("ipc", text["distinct_ipc"], _num((data.get("distinct") or {}).get("ipc")), text["stats_title"]),
        ]
    elif run.action.value == "host_query":
        en = text["html_lang"] == "en"
        data = run.result_data if isinstance(run.result_data, dict) else {}
        protocols = host_protocols(data)
        product_names = host_product_names(data)
        domains = host_domains(data)
        probe = run.liveness if isinstance(run.liveness, dict) else {}
        cards = [
            ("ports", text["port"], _num(host_port_count(data)), "FOFA Host 索引" if not en else "FOFA Host index"),
            ("protocols", text["protocol"], _num(len(protocols)), _esc(" · ".join(protocols[:5]) or "—")),
            ("products", text["product"], _num(len(product_names)), _esc(" · ".join(product_names[:4]) or text["missing"])),
        ]
        if domains:
            cards.append(("domains", "关联域名" if not en else "Domains", _num(len(domains)),
                          _esc(" · ".join(domains[:3]) + (" …" if len(domains) > 3 else ""))))
        if probe.get("enabled") and "checked" in probe:
            checked = int(probe.get("checked") or 0)
            responsive = int(probe.get("responsive") or 0)
            cards.append(("alive", "响应端口 / 已测" if not en else "Responsive / checked", f"{responsive}/{checked}",
                          "本轮本地 HTTP/TCP 探测" if not en else "Local HTTP/TCP probes this run"))
        else:
            cards.append(("alive", "本地存活探测" if not en else "Local liveness", "未启用" if not en else "Off",
                          "端口可达性未验证" if not en else "Port reachability not checked"))
    body = "".join(
        f'<article style="--accent:{_METRIC_COLORS[index]}"><p>{label}</p><strong>{value}</strong><span>{note}</span></article>'
        for index, (_key, label, value, note) in enumerate(cards)
    )
    return f'<section class="metrics" aria-label="{text["overview"]}">{body}</section>'


def _result_mode(run: AgentRun) -> str:
    if getattr(run, "sampled", False):
        return "sample"
    _visible, _pulled, reason = _coverage_facts(run)
    return "full" if reason == "complete" else "partial"


def _coverage_facts(run: AgentRun) -> tuple[int, int, str]:
    if run.verification_fields:
        return 0, int(run.result_count), "unknown"
    visible = int(getattr(run, "population_size", 0) or 0)
    if not visible and run.queries:
        chosen = next((item for item in run.queries if run.query and item.query == run.query), run.queries[0])
        visible = int(chosen.available_count or 0)
    sampled = int(run.result_count or len(run.assets))
    reason = str(getattr(run, "sample_stop_reason", "") or "")
    if reason not in {"complete", "user_limit", "page_window"}:
        # Counts alone do not establish whether the user cap or the page window ended retrieval.
        reason = "complete" if visible == sampled and sampled else "unknown"
    if (
        run.error or run.state.value == "failed" or not visible or len(run.queries) > 1 or sampled > visible
        or execution_counts(run.query_execution).get("skipped") or run.query_execution.get("coverage_complete") is False
        or (reason == "complete" and visible != sampled)
    ):
        reason = "unknown"
    return visible, sampled, reason


def _population(run: AgentRun, text: dict[str, Any]) -> str:
    aggs = getattr(run, "population_aggs", None) or {}
    if not isinstance(aggs, dict) or not aggs:
        return ""
    blocks = []
    for field, rows in aggs.items():
        ranked = [(str(item.get("name") or ""), int(item.get("count") or 0)) for item in (rows or [])[:8] if isinstance(item, dict)]
        if not ranked:
            continue
        blocks.append(_chart_card(_chart_title(str(field), "zh" if text["html_lang"] == "zh-CN" else "en"), _bars(_colored(ranked))))
    if not blocks:
        return ""
    note = text["population_note"] if _result_mode(run) == "sample" else text["population_note_full"]
    return f"""
<section id="population">
  <div class="section-head"><h2>{text["population_title"]}</h2><p>{note}</p></div>
  <div class="chart-grid">{"".join(blocks)}</div>
</section>"""


def _charts(run: AgentRun, lang: str, text: dict[str, Any]) -> str:
    mode = _result_mode(run)
    title = text["charts_title"] if mode == "sample" else text["charts_full"]
    note = {
        "sample": text["charts_note"],
        "full": text["charts_full_note"],
    }.get(mode, text["charts_partial_note"])
    if run.assets_truncated or len(run.assets) < run.result_count:
        note = (
            "Field charts use saved totals where available. Other fields reflect only the rows in this report."
            if lang == "en" else "字段分布优先使用已保存的统计结果。缺少汇总的字段仅统计表内记录。"
        )
    panels: list[str] = []
    queries = []
    for index, item in enumerate(run.queries[:6]):
        if item.available_count is None:
            continue
        label = (item.purpose or item.query or f"#{index + 1}").strip()
        queries.append((_trim(label, 28), item.available_count, _PALETTE[index % len(_PALETTE)]))
    if any(value for _label, value, _color in queries):
        note += (" Visible counts come from the index and can overlap." if lang == "en"
                 else " 语句可见量来自索引，不同语句可能重叠。")
        panels.append(_chart_card(text["query_chart"], _bars(queries)))
    for field in _chart_fields(run):
        ranked = _distribution(run, field, unknown=text["unknown"], other=text["other"])
        if field == "alive_status":
            ranked = [(_alive_label(name, lang, text), count) for name, count in ranked]
        if ranked:
            panels.append(_chart_card(_chart_title(field, lang), _bars(_colored(ranked))))
    tokens = []
    for index, event in enumerate(run.route_events):
        total = int(event.get("input_tokens") or 0) + int(event.get("output_tokens") or 0)
        if total <= 0:
            continue
        tokens.append((route_task(event.get("task"), lang) or text["model"], total, _PALETTE[index % len(_PALETTE)]))
    if tokens:
        panels.append(_chart_card(text["token_chart"], _bars(tokens)))
    conclusion = _conclusion(run, lang, text)
    if not panels and not conclusion:
        return ""
    findings = ""
    if conclusion:
        findings = f'<article class="note analysis"><h3>{text["findings_h"]}</h3>{_conclusion_list(conclusion, lang)}</article>'
    return f"""
<section id="charts">
  <div class="section-head"><h2>{title}</h2><p>{note}</p></div>
  {findings}
  <div class="chart-grid">{"".join(panels)}</div>
</section>"""


def _analysis(run: AgentRun, model: dict[str, Any] | None, text: dict[str, Any]) -> str:
    summary = (run.summary or "").strip()
    local = run.summary_source == "local" and run.action.value in {"host_query", "stat_query"}
    en = text["html_lang"] == "en"
    if local and summary and run.result_data:
        # Local text can be rendered in either edition without a second provider call.
        from core.agent import _local_generic_summary

        summary = _local_generic_summary(run, language="en" if en else "zh")
    if not summary or (not local and not run.uses_model_summary()):
        return ""
    groups = _group_summary(summary)
    panels = [
        (text["analysis_h"], "analysis", groups.get("analysis") or ""),
        (text["review_h"], "review", groups.get("review") or ""),
        (text["advice_h"], "advice", groups.get("advice") or ""),
    ]
    written = [(title, key, html_body) for title, key, html_body in panels if html_body.strip()]
    if not written:
        return ""
    body = "".join(f'<article class="note {key}"><h3>{title}</h3>{html_body}</article>' for title, key, html_body in written)
    if local:
        heading = "Structured interpretation" if text["html_lang"] == "en" else "结构化解读"
        who = "Computed from returned data; no model attribution." if text["html_lang"] == "en" else "根据返回数据生成，不作为模型分析。"
    else:
        heading = text["analysis_title"]
        if run.action.value == "stat_query":
            heading = "统计解读与建议" if not en else "Statistical interpretation and recommendations"
        elif run.action.value == "host_query":
            heading = "画像解读与建议" if not en else "Profile interpretation and recommendations"
        identity = " · ".join(_esc((model or {}).get(key)) for key in ("provider", "model") if (model or {}).get(key))
        note = "Model text in its original language" if en else "保留模型输出的原始语言"
        who = " · ".join(filter(None, (identity, note)))
    fine = "" if local else text["analysis_fine" if _result_mode(run) == "sample" else "analysis_fine_full"]
    return f"""
<section id="analysis">
  <div class="section-head"><h2>{heading}</h2><p>{who}</p></div>
  <div class="notes">{body}</div>
  {f'<p class="fine">{fine}</p>' if fine else ""}
</section>"""


def _identity_sources(run: AgentRun, lang: str) -> str:
    sources = [s for s in run.organization_context.get("sources") or [] if isinstance(s, dict) and s.get("source_url")]
    if not sources:
        return ""
    heading = "Identity and official-site evidence" if lang == "en" else "主体与官网公开证据"
    rows = []
    for source in sources:
        url = str(source.get("source_url") or "")
        title = source.get("source_title") or url
        link = (f'<a href="{_esc(url)}" target="_blank" rel="noopener noreferrer">{_esc(title)}</a>'
                if urlsplit(url).scheme in {"http", "https"} else _esc(title))
        rows.append(f'<li>{link}<p><code>{_esc(source.get("url"))}</code> · {_esc(source.get("evidence_quote"))}</p></li>')
    return f'<section id="identity-source"><h2>{heading}</h2><ul>{"".join(rows)}</ul></section>'


def _research_link(url: str, title: str) -> str:
    try:
        parts = urlsplit(url)
        if parts.scheme in {"http", "https"} and parts.hostname:
            return f'<a href="{_esc(url)}" target="_blank" rel="noopener noreferrer">{_esc(title)}</a>'
    except ValueError:
        pass
    return ""


def _public_research(run: AgentRun, lang: str) -> str:
    research = getattr(run, "public_research", {}) or {}
    if not (research.get("summary") or research.get("entities") or research.get("sources")):
        return ""
    en = lang == "en"
    heading = "Public research materials" if en else "公开资料收集"
    summary = str(research.get("summary") or "").strip()
    entities = []
    for index, entity in enumerate((research.get("entities") or [])[:80]):
        if not isinstance(entity, dict):
            continue
        name = _esc(entity.get("name"))
        kind = _esc(entity_label(str(entity.get("entity_type") or "other"), lang))
        meta = []
        relationship = _esc(entity.get("relationship") or "")
        if relationship:
            meta.append(f'<p class="entity-relation">{relationship}</p>')
        aliases = [str(item) for item in (entity.get("aliases") or [])[:10]]
        if aliases:
            meta.append("<p>" + ("Aliases · " if en else "别名 · ") + _esc((", " if en else "、").join(aliases)) + "</p>")
        domains = [str(item) for item in (entity.get("domains") or [])[:10]]
        domain_text = "".join(f"<code>{_esc(item)}</code> " for item in domains)
        source_url = str(entity.get("evidence_url") or "")
        quote = _esc(entity.get("evidence_quote") or "")
        citation = _research_link(source_url, "Source ↗" if en else "来源 ↗")
        detail = "".join(meta)
        evidence = " ".join(filter(None, (citation, quote)))
        entities.append(
            f'<li id="entity-{index}"><div><strong>{name}</strong> <small>{kind}</small></div>'
            + (f'<div class="entity-domains">{domain_text}</div>' if domain_text else "")
            + detail + (f'<blockquote>{evidence}</blockquote>' if evidence else "") + "</li>"
        )
    source_rows = []
    for source in (research.get("sources") or [])[:80]:
        url = str(source.get("url") or "")
        title = str(source.get("title") or url)
        link = _research_link(url, title) or _esc(title)
        source_rows.append(f"<li>{link}</li>")
    parts = [f'<section id="public-research"><div class="section-head"><h2>{heading}</h2></div>']
    if summary:
        parts.append(f"<p>{_esc(summary)}</p>")
    if entities:
        parts.append(f"""<h3>{"Entities" if en else "候选主体与实体"}</h3><ul class="entity-list">{"".join(entities)}</ul>""")
    if source_rows:
        parts.append(f"<h3>{'Sources' if en else '公开资料来源'}</h3><ul>{''.join(source_rows)}</ul>")
    note = (
        "Public materials are discovery leads collected before query planning; they do not prove asset ownership or vulnerability."
        if en else "公开资料是规划前收集的发现线索，不能单独证明资产归属或漏洞。"
    )
    if research.get("status") == "host_supplied":
        note = (
            "The host supplied these materials. FofaMap did not verify them online. "
            "They do not establish asset ownership or vulnerability."
            if en else "资料由宿主提供，FofaMap 未联网核验。仅供复核，不能单独证明资产归属或漏洞。"
        )
    parts.append(f'<p class="fine">{note}</p></section>')
    return "".join(parts)


def _icon_sources(run: AgentRun, lang: str) -> str:
    if not run.source_resolutions:
        return ""
    en = lang == "en"
    heading = "Favicon source and match basis" if en else "图标来源与匹配依据"
    note = (
        "Equal favicon MurmurHash3 candidates do not establish visual similarity, ownership or vulnerability."
        if en else "结果为图标 MurmurHash3 相同的候选；不代表视觉相似、同一组织或已确认漏洞。"
    )
    rows = []
    for source in run.source_resolutions:
        url = str(source.get("source_url") or "")
        title = source.get("source_title") or url
        citation = (f'<a href="{_esc(url)}" target="_blank" rel="noopener noreferrer">{_esc(title)}</a>'
                    if urlsplit(url).scheme in {"http", "https"} else "")
        rows.append(f'<li><code>{_esc(source.get("url"))}</code> · {_esc(source.get("method"))}'
                    f'<p>{_esc(source.get("evidence_quote"))} {citation}</p></li>')
    return f'<section id="icon-source"><h2>{heading}</h2><p>{note}</p><ul>{"".join(rows)}</ul></section>'


def _citation_meta(source: dict[str, str], lang: str) -> str:
    date = source["published"]
    if lang == "en":
        publication = f"Published {date}" if date else "Publication date unavailable"
    else:
        publication = f"发布日期 {date}" if date else "未提供发布日期"
    return f'{urlsplit(source["url"]).hostname} · {source["kind"]} · {publication}'


def _advisory_heading(run: AgentRun, lang: str) -> str:
    if run.advisory_review.get("purpose") == "background":
        return "Background and recent news" if lang == "en" else "背景与近期动态"
    return "Security advisories and sources" if lang == "en" else "安全公告与来源"


def _advisories(run: AgentRun, lang: str) -> str:
    if not run.advisory_review and not run.vulnerability_context:
        return ""
    view = review_view(run.advisory_review, lang)
    if not run.advisory_review:
        view["status"] = "Supplied vulnerability context; sources require review" if lang == "en" else "外部提供的漏洞信息，来源待核实"
    en = lang == "en"
    heading = _advisory_heading(run, lang)
    status = f'<strong>{_esc(view["status"])}</strong>'
    if view["checked_at"]:
        status += f' · {"Checked" if en else "检索时间"} <time>{_esc(view["checked_at"])}</time>'
    rows = []
    for source in view["sources"]:
        title = _esc(source["title"] or source["url"])
        rows.append(
            f'<li><a href="{_esc(source["url"])}" target="_blank" rel="noopener noreferrer">{title}</a>'
            f'<div class="fine">{_esc(_citation_meta(source, lang))}</div></li>'
        )
    links = f'<ol class="citations">{"".join(rows)}</ol>' if rows else ""
    knowledge = ""
    if run.vulnerability_context:
        context = vulnerability_view(run.vulnerability_context, lang)
        entries = []
        for item in context["items"]:
            name = _esc(item["name"])
            if item["url"]:
                name = f'<a href="{_esc(item["url"])}" target="_blank" rel="noopener noreferrer">{name}</a>'
            if item["query_url"] and item["query_url"] != item["url"]:
                label = "Published query source" if en else "查询语句出处"
                name += f' · <a href="{_esc(item["query_url"])}" target="_blank" rel="noopener noreferrer">{label}</a>'
            entries.append(f'<li>{name} · {_esc(item["identifiers"])} · {_esc(item["source"])} · {_esc(item["published_at"])}'
                           f'<div class="fine">{_esc(item["basis"])}</div>'
                           + "".join(f'<div class="fine">{_esc(detail)}</div>' for detail in item.get("details", [])) + '</li>')
        heading = "Vulnerabilities and query basis" if en else "漏洞与查询依据"
        knowledge = f'<h3>{heading}</h3><p>{_esc(context["note"])}</p><ul>{"".join(entries)}</ul>'
        if run.query_constraints.get("expression"):
            label = "Preserved user constraints" if en else "保留的用户约束"
            knowledge += f'<p class="fine">{label}：<code>{_esc(run.query_constraints["expression"])}</code></p>'
        if run.verification_fields:
            label = "Indexed-version review" if en else "索引版本核验"
            reviews = " · ".join(str(query.verification_counts) for query in run.queries if query.verification_counts)
            knowledge += f'<p class="boundary">{label}：{_esc(reviews)} · ' + (
                "Index prefilter totals are not affected-asset totals.</p>" if en
                else "索引预筛量不代表受影响资产总数，补丁与前置配置仍待核实。</p>"
            )
    return f"""
<section id="advisories">
  <div class="section-head"><h2>{heading}</h2><p>{status}</p></div>
  <div class="boundary">{_esc(view["note"])}</div>
  {links}
  {knowledge}
</section>"""


def _query_source(source: str, lang: str) -> str:
    if source in _SOURCE:
        return _SOURCE[source][1 if lang == "en" else 0]
    if source.startswith("reflection_"):
        label = "Reflection" if lang == "en" else "动态反思"
        return f"{label} R{source.removeprefix('reflection_')}"
    return source


def _queries(run: AgentRun, lang: str, text: dict[str, Any]) -> str:
    if not run.queries:
        return ""
    en = lang == "en"
    stats_mode = run.action.value == "stat_query"
    dimensions = (", " if en else "、").join(
        _chart_title(canonical_stats_field(str(field)), lang) for field in run.stats_fields
    ) or "—"
    rows = []
    for index, item in enumerate(run.queries, start=1):
        source = _query_source(item.source, lang)
        base = (
            "<tr>"
            f"<td>{index}</td><td>{_esc(source)}</td>"
            f'<td><span class="tag neutral">{_esc(strategy_label(item.strategy, lang))}</span></td>'
            f"<td>{_esc(item.purpose)}</td><td><code>{_esc(item.query)}</code></td>"
            f"<td>{_num(item.available_count)}</td>"
        )
        if stats_mode:
            rows.append(base + f"<td>{_esc(dimensions)}</td></tr>")
        else:
            rows.append(base + f"<td>{_num(item.result_count)}</td><td>{_num(item.new_assets)}</td></tr>")
    if stats_mode:
        note = (
            f"This report aggregates {english_count(len(run.queries), 'query', 'queries')} across {dimensions}. "
            "The FOFA total counts matching assets."
            if en else f"{len(run.queries)} 条用于统计聚合的语句。FOFA 总量是查询命中的资产规模，统计维度为{dimensions}。"
        )
        headings = (
            f"<th>{text['th_visible']}</th><th>{'统计维度' if not en else 'Dimensions'}</th>"
        )
        filename = "fofamap-stats-queries.csv"
    else:
        mode = _result_mode(run)
        query_count = english_count(len(run.queries), "query", "queries") if en else len(run.queries)
        note = (text["query_note"] if mode == "sample" else text["query_note_full"]).format(count=query_count)
        pulled = text["th_sample"] if mode == "sample" else text["th_pulled"]
        headings = f"<th>{text['th_visible']}</th><th>{pulled}</th><th>{text['th_new']}</th>"
        filename = "fofamap-queries.csv"
    return f"""
<section id="queries">
  <div class="section-head"><h2>{text["query_title"]}</h2><p>{_esc(note)}</p></div>
  {
        _table_block(
            "<table><thead><tr><th>#</th>"
            f"<th>{text['th_source']}</th><th>{text['th_strategy']}</th><th>{text['th_purpose']}</th>"
            f"<th>{text['th_query']}</th>{headings}"
            f"</tr></thead><tbody>{''.join(rows)}</tbody></table>",
            label=text["export"],
            filename=filename,
            table_id="query-table",
        )
    }
</section>"""


def _asset_filters(totals: dict[str, int], lang: str, text: dict[str, Any]) -> str:
    """Count only rows actually embedded in this edition of the table."""
    en = lang == "en"
    options = [("", "All" if en else "全部", sum(totals.values()))]
    for grade in (*GRADES.values(), UNGRADED):
        if grade.tone in totals:
            options.append((grade.tone, grade.label(lang), totals[grade.tone]))
    grades = "".join(
        f'<label><input type="radio" name="grade" value="{tone}" aria-controls="asset-table"{" checked" if not tone else ""}>'
        f'<span class="grade {tone}">{label} <b>{amount:,}</b></span></label>'
        for tone, label, amount in options
    )
    sharing = (
        "CSV and TXT use visible rows only. The HTML file keeps all rows, including those hidden by filters."
        if en else "CSV 和 TXT 仅导出当前可见行。分享 HTML 时，接收者仍可查看被隐藏的记录。"
    )
    return f"""
  <div class="filter-panel">
    <div class="grade-options" role="group" aria-label="{"Attribution confidence" if en else "归属置信度"}">{grades}</div>
    <div class="filter-row">
      <label class="filter">{text["filter"]}
        <input id="asset-filter" type="search" aria-controls="asset-table" placeholder="{text["filter_ph"]}"></label>
      <button type="button" id="clear-filters">{"Clear filters" if en else "清除筛选"}</button>
      <p id="asset-count" role="status" data-showing="{text["showing"]}" data-unit="{text["rows"]}"></p>
    </div>
  </div>
  <p class="share-note">{sharing}</p>
  <p id="no-matches" hidden>{"No matching rows. Clear filters to see all rows." if en else "没有匹配的记录，清除筛选即可查看全部。"}</p>"""


def _asset_fields(run: AgentRun) -> list[str]:
    fields = list(dict.fromkeys(field for field in (run.fields or _infer_fields(run.assets)) if field not in _SKIP_FIELDS))
    if "alive_status" not in fields and any(row.get("alive_status") is not None for row in run.assets):
        fields.append("alive_status")
    if "host" not in fields and any(row.get("host") for row in run.assets):
        fields = ["host", *fields]
    return fields


def _assets(run: AgentRun, lang: str, text: dict[str, Any], fields: list[str]) -> str:
    mode = _result_mode(run)
    heading = text["asset_title"] if mode == "sample" else text["asset_full"]
    if not run.assets:
        return (
            f'<section id="assets"><div class="section-head"><h2>{heading}</h2><p>{text["asset_empty"]}</p></div></section>'
        )
    head = "".join(
        f'<th data-sort-default="desc">{_esc(field_label(field, lang))}</th>'
        if field == "alive_status"
        else f'<th>{_esc(field_label(field, lang))}</th>'
        for field in ["#", *fields]
    )
    # The evidence column sorts by strength, and the first click shows strongest evidence first.
    head += f'<th data-confidence="true" data-sort-default="desc">{text["evidence_col"]}</th>'
    rows = []
    totals: dict[str, int] = {}
    for index, asset in enumerate(run.assets, start=1):
        rank = run.asset_confidence[index - 1] if index <= len(run.asset_confidence) else ""
        grade = GRADES.get(rank, UNGRADED)
        label, tone = grade.label(lang), grade.tone
        totals[tone] = totals.get(tone, 0) + 1
        cells = "".join(
            (
                f'<td data-sort="{1 if is_alive_observation(asset.get(field)) else 0}">'
                f"{_alive_cell(asset.get(field), lang, text)}</td>"
            )
            if field == "alive_status"
            else f"<td>{_cell(asset.get(field))}</td>"
            for field in fields
        )
        blob = " ".join(str(asset[field]) for field in fields if asset.get(field) is not None)
        if "alive_status" in fields and asset.get("alive_status") is not None:
            blob += " " + _alive_label(str(asset["alive_status"]), lang, text)
        blob = f"{blob} {label}".replace("\r", " ").replace("\n", " ")
        score = EVIDENCE_RANK.get(rank, 0)
        rows.append(f'<tr class="confidence-{tone}" data-grade="{tone}" data-q="{_esc(blob.lower())}"><td>{index}</td>{cells}'
                    f'<td data-sort="{score}"><span class="tag {tone}">{label}</span></td></tr>')
    listed = english_count(len(run.assets), "row") if lang == "en" else _num(len(run.assets))
    note = ""
    if run.assets_truncated or len(run.assets) < run.result_count:
        template = text["truncated"] if mode == "sample" else text["truncated_full"]
        total = english_count(run.result_count, "record") if lang == "en" else _num(run.result_count)
        note = f'<p class="fine">{template.format(shown=listed, total=total)}</p>'
    if set(run.fields).intersection(_SKIP_FIELDS):
        omission = (
            "Raw payload columns are omitted from this table and its downloads."
            if lang == "en" else "本表及表内下载省略正文、响应头等原始内容字段。"
        )
        note += f'<p class="fine">{omission}</p>'
    heading_note = text["asset_note"] if mode == "sample" else text["asset_full_note"]
    return f"""
<section id="assets">
  <div class="section-head">
    <h2>{heading}</h2>
    <p>{heading_note.format(count=listed)}</p>
  </div>
  {_asset_filters(totals, lang, text)}
  {
        _table_block(
            f'<table id="asset-table"><thead><tr>{head}</tr></thead><tbody>{"".join(rows)}</tbody></table>',
            label=text["export"],
            filename="fofamap-assets.csv",
            table_id="asset-table",
            field_labels=[(field, field_label(field, lang)) for field in fields],
        )
    }
  {note}
</section>"""


def _websites(run: AgentRun, text: dict[str, Any]) -> str:
    if not run.website_candidates:
        return ""
    lang = _report_lang(text)
    rows = []
    for item in run.website_candidates:
        rows.append(
            "<tr>"
            f"<td>{_esc(site_status(item.status, lang))}</td>"
            f"<td><code>{_esc(item.domain)}</code></td>"
            f"<td>{_esc(item.url)}</td>"
            f"<td>{_esc(site_confidence(item.confidence, lang))}</td>"
            f"<td>{_esc(site_evidence_summary(run.organization_context, item, lang))}</td>"
            "</tr>"
        )
    return f"""
<section id="websites">
  <div class="section-head"><h2>{text["sites"]}</h2><p>{_esc(attribution_note(run, lang) or text["sites_note"])}</p></div>
  {
        _table_block(
            "<table><thead><tr>"
            f"<th>{text['status']}</th><th>{text['domains']}</th><th>{text['url']}</th>"
            f"<th>{'网站关联' if lang == 'zh' else 'Site association'}</th><th>{text['evidence_col2']}</th>"
            f"</tr></thead><tbody>{''.join(rows)}</tbody></table>",
            label=text["export"],
            filename="fofamap-websites.csv",
            table_id="website-table",
        )
    }
</section>"""


def _report_lang(text: dict[str, Any]) -> str:
    return "zh" if text.get("html_lang") == "zh-CN" else "en"


def _plain_list(value: Any) -> str:
    if isinstance(value, list):
        return ", ".join(str(item) for item in value if item not in (None, ""))
    if value in (None, ""):
        return ""
    return str(value)


def _agg_label(item: dict[str, Any], lang: str) -> str:
    name = str(item.get("name") or "")
    regions = item.get("regions")
    if not isinstance(regions, list):
        return name
    tops = [str(region.get("name")) for region in regions[:3] if isinstance(region, dict) and region.get("name")]
    if not tops:
        return name
    if lang == "en":
        return f"{name} ({', '.join(tops)})" if name else ", ".join(tops)
    nested = "、".join(tops)
    return f"{name}（{nested}）" if name else nested


def _product_columns(products: Any) -> tuple[str, str, str]:
    names: list[str] = []
    categories: list[str] = []
    levels: list[str] = []
    for product in products or []:
        if not isinstance(product, dict):
            continue
        name = str(product.get("product") or product.get("name") or "").strip()
        category = str(product.get("category") or "").strip()
        level = product.get("level")
        if name:
            names.append(name)
        if category:
            categories.append(category)
        if level not in (None, ""):
            levels.append(str(level))
    return ", ".join(names), ", ".join(categories), ", ".join(levels)


def _count_chart(title: str, labels: list[str]) -> str:
    counts: dict[str, int] = {}
    for label in labels:
        if label:
            counts[label] = counts.get(label, 0) + 1
    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))[:8]
    if len(ranked) < 2:
        return ""
    return _chart_card(title, _bars(_colored(ranked)))


def _host_section(run: AgentRun, text: dict[str, Any]) -> str:
    data = run.result_data
    lang = _report_lang(text)
    country = str(data.get("country_name") or "")
    code = str(data.get("country_code") or "")
    if country and code:
        region = f"{country} · {code}"
    else:
        region = country or code or str(text["missing"])
    asn = data.get("asn")
    facts = [
        f"<li>IP {_esc(data.get('ip') or text['missing'])}</li>",
        f"<li>{text['asn']} {_esc(asn if asn not in (None, '') else text['missing'])}</li>",
        f"<li>{text['org']} {_esc(data.get('org') or text['missing'])}</li>",
        f"<li>{text['country']} {_esc(region)}</li>",
        f"<li>{text['updated']} {_esc(data.get('update_time') or text['missing'])}</li>",
    ]
    for key, label in (
        ("protocol", text["protocol"]),
        ("port", text["port"]),
        ("category", text["category"]),
        ("product", text["product"]),
    ):
        shown = _plain_list(data.get(key))
        if shown:
            facts.append(f"<li>{label} {_esc(shown)}</li>")
    domains = host_domains(data)
    if domains:
        shown_domains = (", " if lang == "en" else "、").join(domains[:12])
        if len(domains) > 12:
            shown_domains += (f" 等共 {len(domains)} 个" if lang == "zh" else f" and {len(domains) - 12} more")
        facts.append(f"<li>{'关联域名' if lang == 'zh' else 'Domains'} {_esc(shown_domains)}</li>")
    probe = run.liveness if isinstance(run.liveness, dict) else {}
    if probe.get("enabled") and "checked" in probe:
        checked = int(probe.get("checked") or 0)
        responsive = int(probe.get("responsive") or 0)
        unresponsive = int(probe.get("unresponsive") or 0)
        inconclusive = int(probe.get("inconclusive") or 0)
        liveness_fact = (
            f"本地存活探测：已测 {checked} · 有响应 {responsive} · 未响应 {unresponsive} · 结果未定 {inconclusive}"
            if lang == "zh" else
            f"Local liveness: {checked} checked · {responsive} responded · {unresponsive} no response · {inconclusive} inconclusive"
        )
        if probe.get("unverified_tls_responses"):
            liveness_fact += (
                (" · 未验证证书响应 " if lang == "zh" else " · unverified-TLS responses ")
                + str(probe["unverified_tls_responses"])
            )
        if probe.get("checked_at"):
            liveness_fact += (" · 观测时间 " if lang == "zh" else " · observed at ") + str(probe["checked_at"])
        facts.append(f"<li>{_esc(liveness_fact)}</li>")
    else:
        liveness_message = (
            "本地存活探测：本轮未启用，端口可达性未验证。"
            if lang == "zh" else
            "Local liveness: not enabled; port reachability was not verified."
        )
        facts.append(f"<li>{_esc(liveness_message)}</li>")
    protocols: list[str] = []
    products: list[str] = []
    rows = []
    ports = order_host_ports([item for item in (data.get("ports") or []) if isinstance(item, dict)])
    has_alive = any(str(port.get("alive_status") or "").strip() for port in ports)
    alive_head = f'<th data-sort-default="desc">{_esc("存活" if lang == "zh" else "Alive")}</th>' if has_alive else ""
    for port in ports:
        name, category, level = host_product_columns(port.get("products"), lang)
        protocol = str(port.get("protocol") or "")
        if protocol:
            protocols.append(protocol)
        for product in port.get("products") or []:
            if isinstance(product, dict):
                label = str(product.get("product") or product.get("name") or "").strip()
                if label:
                    products.append(label)
        alive_cell = ""
        if has_alive:
            status = port.get("alive_status")
            alive_cell = (
                f'<td data-sort="{1 if is_alive_observation(status) else 0}">{_alive_cell(status, lang, text)}</td>'
            )
        rows.append(
            "<tr>"
            f"<td>{_esc(port.get('port'))}</td><td>{_esc(protocol)}</td>{alive_cell}"
            f"<td>{_esc(name)}</td><td>{_esc(category)}</td><td>{_esc(level)}</td>"
            f"<td>{_esc(port.get('update_time') or '—')}</td>"
            "</tr>"
        )
    if not ports:
        protocols = host_protocols(data)
        products = host_product_names(data)
    charts = _count_chart(_chart_title("protocol", lang), protocols) + _count_chart(_chart_title("product", lang), products)
    table = ""
    if rows:
        table = _table_block(
            "<table><thead><tr>"
            f"<th>{text['port']}</th><th>{text['protocol']}</th>{alive_head}<th>{text['product']}</th>"
            f"<th>{text['category']}</th><th>{text['level']}</th><th>{text['updated']}</th>"
            f"</tr></thead><tbody>{''.join(rows)}</tbody></table>",
            label=text["export"],
            filename="fofamap-host-ports.csv",
            table_id="host-port-table",
        )
    detail_table = ""
    details = host_product_details(data, lang)
    if details:
        detail_rows = "".join(
            "<tr>"
            f"<td>{_esc(item.get('port'))}</td><td>{_esc(item.get('protocol'))}</td>"
            f"<td>{_esc(item.get('product'))}</td><td>{_esc(item.get('company') or '—')}</td>"
            f"<td>{_esc(item.get('category') or '—')}</td><td>{_esc(item.get('level_label') or '—')}</td>"
            f"<td>{_esc(item.get('hardware') or '—')}</td>"
            "</tr>"
            for item in details
        )
        detail_table = (
            '<div class="host-products"><h3>' + ('产品详情' if lang == "zh" else "Product details") + "</h3>"
            + _table_block(
                "<table><thead><tr>"
                f"<th>{text['port']}</th><th>{text['protocol']}</th><th>{text['product']}</th>"
                f"<th>{'厂商' if lang == 'zh' else 'Company'}</th><th>{text['category']}</th>"
                f"<th>{text['level']}</th><th>{'硬件' if lang == 'zh' else 'Hardware'}</th>"
                f"</tr></thead><tbody>{detail_rows}</tbody></table>",
                label=text["export"],
                filename="fofamap-host-products.csv",
                table_id="host-product-table",
            )
            + "</div>"
        )
    alive_note = ""
    if has_alive:
        alive_note = (
            '<p class="fine">“存活”列来自本轮对画像端口的本地 HTTP/TCP 探测，不改变 FOFA 索引的端口与产品；'
            '带 * 表示忽略证书校验重试后得到 HTTP 响应，不代表证书有效；超时或连接失败不证明端口已关闭。</p>'
            if lang == "zh" else
            '<p class="fine">The Alive column is this run\'s local HTTP/TCP probe of the profiled ports and does not '
            'change the FOFA-indexed ports or products; * means an HTTP response after relaxing certificate verification '
            '(the certificate remains unverified); timeout or connection failure does not prove closure.</p>'
        )
    empty_ports = ""
    if not rows:
        if host_port_numbers(data):
            empty_ports = (
                '<p class="boundary">本次 Host 聚合为紧凑模式（detail=false），没有逐端口详情、产品明细或端口级更新时间；'
                '上面展示的是顶层聚合标签。需要这些字段时请使用详细模式重新查询。</p>'
                if lang == "zh" else
                '<p class="boundary">This Host aggregation is the compact form (detail=false): no per-port rows, '
                'product details or port update times were returned. Query again with detail=true for those fields.</p>'
            )
        else:
            empty_ports = (
                '<p class="boundary">FOFA Host API 没有返回端口明细；不能据此判断该主机没有开放端口。'
                '请核对 Host API 权限、目标以及索引更新时间。</p>'
                if lang == "zh" else
                '<p class="boundary">FOFA Host API returned no port details. Do not conclude that the host has no open '
                'ports; verify Host API access, the target and the index update time.</p>'
            )
    return f"""
<section id="host">
  <div class="section-head"><h2>{text["host_title"]}</h2><p>{_esc(data.get("host") or run.target)}</p></div>
  <ul class="facts">{"".join(facts)}</ul>
  {charts}
  {empty_ports}
  {table}
  {detail_table}
  {alive_note}
</section>"""


def _stats_section(run: AgentRun, text: dict[str, Any]) -> str:
    data = run.result_data if isinstance(run.result_data, dict) else {}
    lang = _report_lang(text)
    en = lang == "en"
    distinct = data.get("distinct") if isinstance(data.get("distinct"), dict) else {}
    total = data.get("size") if data.get("size") is not None else run.result_count
    total_number = int(total or 0)
    aggs = data.get("aggs") if isinstance(data.get("aggs"), dict) else {}
    populated = sum(1 for rows in aggs.values() if any(isinstance(item, dict) for item in (rows or [])))
    facts = [f"<li>{text['stats_total']} {_num(total)}</li>"]
    if distinct.get("ip") is not None:
        facts.append(f"<li>{text['distinct_ip']} {_num(distinct.get('ip'))}</li>")
    if distinct.get("ipc") is not None:
        facts.append(f"<li>{text['distinct_ipc']} {_num(distinct.get('ipc'))}</li>")
    if data.get("lastupdatetime"):
        facts.append(f"<li>{text['data_time']} {_esc(data.get('lastupdatetime'))}</li>")
    facts.append(f"<li>{'With buckets' if en else '有返回桶的维度'} {_num(populated)} / {_num(len(aggs))}</li>")
    blocks = []
    for field, rows in aggs.items():
        display_field = canonical_stats_field(str(field))
        title = _chart_title(display_field, lang)
        items = [item for item in (rows or []) if isinstance(item, dict)]
        if not items:
            message = (
                "This dimension returned no aggregate buckets for this query. That may reflect absent values or an "
                "upstream limitation; it does not prove no such asset exists."
                if en else "该维度本轮没有返回聚合桶，可能该查询在维度上没有取值或上游未返回；不能据此认定不存在该类资产。"
            )
            blocks.append(f'<article class="note"><h3>{_esc(title)}</h3><p>{_esc(message)}</p></article>')
            continue
        shown = items[:20]
        counts = [int(item.get("count") or 0) for item in shown]
        returned_sum = sum(counts)
        def pct(value: int) -> str:
            return f"{value / total_number:.1%}" if total_number else "—"
        ranked = [
            (f"{_agg_label(item, lang)} · {pct(counts[index])}", counts[index])
            for index, item in enumerate(shown[:8])
        ]
        body = "".join(
            f"<tr><td>{index}</td><td>{_esc(_agg_label(item, lang))}</td>"
            f"<td>{_num(item.get('count'))}</td><td>{pct(counts[index - 1])}</td></tr>"
            for index, item in enumerate(shown, start=1)
        )
        top_label = _agg_label(shown[0], lang)
        detail = (
            f"{top_label} ranks first with {_num(counts[0])} ({pct(counts[0])}). "
            f"The total across {english_count(len(shown), 'displayed bucket')} is {_num(returned_sum)} ({pct(returned_sum)})."
            if en else f"{top_label} 居首，共 {_num(counts[0])} 条（{pct(counts[0])}）。"
            f"展示的 {len(shown)} 个分组合计 {_num(returned_sum)} 条（{pct(returned_sum)}）。"
        )
        chart = _chart_card(title, _bars(_colored(ranked)))
        table = (
            f"<table><thead><tr><th>#</th><th>{text['value']}</th><th>{text['count']}</th>"
            f"<th>{text['share']}</th></tr></thead><tbody>{body}</tbody></table>"
        )
        framed = _table_block(
            table,
            label=text["export"],
            filename=f"fofamap-stats-{_slug(display_field)}.csv",
            table_id=f"stats-{_slug(display_field)}",
        )
        blocks.append(f'<div class="stats-dim">{chart}<p class="fine">{_esc(detail)}</p>{framed}</div>')
    scope_note = (
        f"The response includes {english_count(len(aggs), 'dimension')}, with data for {populated}. "
        "Each dimension usually lists only the top five groups. "
        f"Shares use the total of {_num(total)} as the denominator. Counts across dimensions can overlap."
        if en else f"本次返回 {len(aggs)} 个统计维度，其中 {populated} 个有返回桶。每维通常是上游前列（最多前 5 名），"
        f"不是完整资产清单；表格中的占比以统计总量 {_num(total)} 为分母，不同维度不可简单相加。"
    )
    note = f"<code>{_esc(run.query)}</code>" if run.query else ""
    return f"""
<section id="stats">
  <div class="section-head"><h2>{text["stats_title"]}</h2><p>{note}</p></div>
  <ul class="facts">{"".join(facts)}</ul>
  <p class="fine">{_esc(scope_note)}</p>
  {"".join(blocks)}
</section>"""

def _host_or_stats(run: AgentRun, text: dict[str, Any]) -> str:
    if run.action.value == "host_query" and run.result_data:
        return _host_section(run, text)
    if run.action.value == "stat_query" and run.result_data:
        return _stats_section(run, text)
    return ""


def _scan(run: AgentRun, scan_status: str, scan_error: str | None, text: dict[str, Any]) -> str:
    status = scan_label(scan_status, "zh" if text["html_lang"] == "zh-CN" else "en")
    error = f'<p class="warn">{_esc(scan_error)}</p>' if scan_error else ""
    templates = _esc(", ".join(run.scan_template_ids) or "—")
    severities = _esc(", ".join(run.scan_severities) or "—")
    tone = {
        "completed": "high",
        "recommendation_only_no_user_authorization": "mid",
        "declined": "watch",
        "blocked_by_agent_error": "watch",
    }.get(scan_status, "low")
    yes = text["yes"]
    no = text["no"]
    artifact = _esc(run.scan_artifact or text["none"])
    scope_facts = ""
    en = text["html_lang"] == "en"
    if run.scan_protocols:
        scope_facts += f"<li>{'Protocols' if en else '协议'} {_esc(', '.join(run.scan_protocols))}</li>"
    if run.scan_limits:
        scope_facts += f"<li>{'Limits' if en else '限制'} {_esc(str(run.scan_limits))}</li>"
    selection = ""
    if run.scan_selection.get("enabled"):
        rows = "".join(
            f"<tr><td>{_esc(row.get('target', ''))}</td><td>{_esc(row.get('action', ''))}</td><td>{_esc(row.get('reason', ''))}</td></tr>"
            for row in run.scan_selection.get("decisions", [])
        )
        title = "AI selection log" if en else "AI 筛选记录"
        columns = ("Target", "Decision", "Reason") if en else ("目标", "决策", "依据")
        headers = "".join(f"<th>{name}</th>" for name in columns)
        selection = (
            f'<h3>{title}</h3><div class="table-wrap"><table><thead><tr>{headers}</tr></thead>'
            f"<tbody>{rows}</tbody></table></div>"
        )
    return f"""
<section id="decision">
  <div class="section-head scan-head"><h2>{text["scan_title"]}</h2><span class="tag {tone}">{_esc(status)}</span></div>
  <ul class="facts">
    <li>{text["user_scan"]} {yes if run.scan_requested_by_user else no}</li>
    <li>{text["model_scan"]} {yes if run.scan_recommended else no}</li>
    <li>{text["targets"]} {_num(len(run.scan_targets))}</li>
    <li>{text["templates"]} {templates}</li>
    <li>{text["severity"]} {severities}</li>
    {scope_facts}
  </ul>
  <p class="artifact">{text["artifact"]} <code>{artifact}</code></p>
  <p class="scan-reason">{_esc(run.scan_reason or text["no_reason"])}</p>
  {error}
  {selection}
  {_scan_findings(run, text, "zh" if text["html_lang"] == "zh-CN" else "en")}
</section>"""


def _usage_line(run: AgentRun, lang: str, text: dict[str, Any]) -> str:
    usage = run_usage_parts(run, lang)
    line = f"{text['started']} {_esc(usage['started'])} · {text['elapsed']} {_esc(usage['elapsed'])}"
    if run.route_events:
        line += f" · {text['tokens']} {_esc(usage['tokens'])}"
    return line


def _models(run: AgentRun, text: dict[str, Any]) -> str:
    if not run.route_events:
        return ""
    lang = "zh" if text["html_lang"] == "zh-CN" else "en"
    rows = []
    for event in run.route_events:
        rows.append(
            "<tr>"
            f"<td>{_esc(route_task(event.get('task'), lang))}</td><td>{_esc(event.get('provider'))}</td>"
            f"<td>{_esc(event.get('model'))}</td><td>{text['yes'] if event.get('fallback') else text['no']}</td>"
            f"<td>{_num(event.get('input_tokens'))}</td><td>{_num(event.get('output_tokens'))}</td>"
            "</tr>"
        )
    return f"""
<section id="models">
  <div class="section-head"><h2>{text["models_title"]}</h2><p>{text["models_note"]}</p></div>
  <p class="meta">{_usage_line(run, lang, text)}</p>
  {
        _table_block(
            "<table><thead><tr>"
            f"<th>{text['task']}</th><th>{text['provider']}</th><th>{text['model']}</th>"
            f"<th>{text['fallback']}</th><th>{text['input']}</th><th>{text['output']}</th>"
            f"</tr></thead><tbody>{''.join(rows)}</tbody></table>",
            label=text["export"],
            filename="fofamap-models.csv",
            table_id="model-table",
        )
    }
</section>"""


def _timeline(run: AgentRun, lang: str, text: dict[str, Any]) -> str:
    if not run.steps:
        return ""
    items = "".join(
        f"<li><time>{step.started_at:%H:%M:%S}</time> <span>{_esc(state_label(step.state.value, lang))}</span>"
        f"{_esc(step.display_detail(lang))}</li>"
        for step in run.steps
    )
    steps = english_count(len(run.steps), "step") if lang == "en" else f"{len(run.steps)} {text['steps']}"
    return f"""
<details class="timeline">
  <summary>{text["timeline"]} · {steps}</summary>
  <ol>{items}</ol>
</details>"""


def _conclusion_list(conclusion: str, lang: str) -> str:
    separator = ". " if lang == "en" else "。"
    ending = "." if lang == "en" else "。"
    parts = [part.strip() for part in conclusion.split(separator) if part.strip()]
    items = []
    for part in parts:
        sentence = part if part.endswith(("。", ".", "！", "!", "？", "?")) else f"{part}{ending}"
        items.append(f"<li>{_esc(sentence)}</li>")
    return f'<ul class="conclusion">{"".join(items)}</ul>'


def _document_end(run: AgentRun, text: dict[str, Any]) -> str:
    mark = _img("hx0-mark.png", "footer-mark", text["logo_alt"])
    en = text["html_lang"] == "en"
    disclaimer = text["disclaimer"]
    if run.action.value == "stat_query":
        disclaimer = (
            "Aggregate buckets are FOFA top lists, not a complete asset inventory and not proof of a vulnerability."
            if en else "统计聚合是 FOFA 各维度前列桶，不是完整资产清单，也不能单独证明漏洞。"
        )
    elif run.action.value == "host_query":
        disclaimer = (
            "A host profile and local liveness responses do not establish ownership, authorization or a vulnerability."
            if en else "主机画像与本地存活响应不能单独证明资产归属、授权范围或漏洞。"
        )
    return f"""
</main>
<footer>
  <div class="footer-brand">
    {mark}
    <div class="footer-id">
      <strong>{text["studio"]}</strong>
      <span>{text["slogan"]}</span>
    </div>
    <nav class="footer-links" aria-label="{text["studio"]}">
      <a href="{_STUDIO_URL}" target="_blank" rel="noopener noreferrer">{text["site_label"]}</a>
      <a href="{_GITHUB_URL}" target="_blank" rel="noopener noreferrer">{text["github_label"]}</a>
    </nav>
  </div>
  <p class="footer-line">{text["studio_line"]}</p>
  <div class="footer-meta">
    <p>{_esc(disclaimer)}</p>
    <p>FofaMap v{VERSION}</p>
  </div>
</footer>
</div>
<script>
document.getElementById("print-report").addEventListener("click", () => window.print());
const links = [...document.querySelectorAll(".rail a")];
const sections = links.map(a => document.getElementById(a.hash.slice(1)));
let current = -1;
const markChapter = () => {{
  const end = Math.ceil(window.scrollY + window.innerHeight) >= document.documentElement.scrollHeight;
  const at = end ? links.length - 1 : Math.max(0, sections.filter(s => s && s.getBoundingClientRect().top <= 145).length - 1);
  if (at === current) return;
  current = at;
  links.forEach((a, i) => i === at ? a.setAttribute("aria-current", "location") : a.removeAttribute("aria-current"));
  const rail = links[at].parentElement;
  const delta = links[at].getBoundingClientRect().left - rail.getBoundingClientRect().left;
  if (delta < 0 || delta + links[at].offsetWidth > rail.clientWidth) rail.scrollLeft += delta - 16;
}};
window.addEventListener("scroll", markChapter, {{passive:true}});
markChapter();
document.querySelectorAll(".export").forEach((button) => {{
  button.addEventListener("click", () => {{
    const target = document.getElementById(button.dataset.target || "");
    if (!target) return;
    const lines = [];
    for (const row of target.rows) {{
      if (row.hidden) continue;
      const cells = [...row.cells].map((cell) => {{
        const raw = cell.querySelector(".sort-column")?.dataset.label
          ?? cell.querySelector("[data-export]")?.dataset.export ?? cell.innerText;
        let value = raw.replace(/\\s+/g, " ").trim().replaceAll('"', '""');
        if (/^[=+@-]/.test(value)) value = "'" + value;
        return /[",\\n]/.test(value) ? '"' + value + '"' : value;
      }});
      lines.push(cells.join(","));
    }}
    const blob = new Blob(["\\ufeff" + lines.join("\\r\\n")], {{type: "text/csv;charset=utf-8"}});
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = button.dataset.filename || "fofamap.csv";
    link.click();
    URL.revokeObjectURL(url);
  }});
}});
{TABLE_INTERACTIONS}
document.querySelectorAll("th .sort-column").forEach(b => b.parentElement.dataset.print = b.dataset.label);
</script>
</body>
</html>"""


def _dossier(run: AgentRun, lang: str, text: dict[str, Any]) -> str:
    if run.action.value == "stat_query":
        en = lang == "en"
        data = run.result_data if isinstance(run.result_data, dict) else {}
        aggs = data.get("aggs") if isinstance(data.get("aggs"), dict) else {}
        populated = sum(1 for rows in aggs.values() if any(isinstance(item, dict) for item in (rows or [])))
        dims = (", " if en else "、").join(_chart_title(canonical_stats_field(str(field)), lang) for field in aggs) or text["missing"]
        total = data.get("size") if data.get("size") is not None else run.result_count
        facts = [
            f"<li>{'统计总量' if not en else 'Total matches'}: {_num(total)}</li>",
            f"<li>{'返回维度' if not en else 'Returned dimensions'}: {_esc(dims)}</li>",
            f"<li>{'有返回桶' if not en else 'Dimensions with buckets'}: {populated} / {len(aggs)}</li>",
        ]
        if data.get("lastupdatetime"):
            facts.append(f"<li>{text['data_time']}: {_esc(data.get('lastupdatetime'))}</li>")
        heading = "统计口径与数据来源" if not en else "Statistical method and data source"
        note = (
            "The statistics API returns a short top list (usually five) per dimension. The total is the number of "
            "matches for the query, not the sum of the buckets; buckets are neither additive nor a complete asset "
            "inventory, and they cannot establish ownership or a vulnerability."
            if en else "统计接口按维度返回少量桶（通常前五名）。总量是查询命中的资产规模，不是各桶之和；桶之间不能相加，"
            "也不是完整资产清单，不能据此确认资产归属或漏洞。"
        )
        return (
            f'<section id="scope"><div class="section-head"><h2>{heading}</h2></div>'
            f'{_method(run, lang, text)}<ul class="facts">{"".join(facts)}</ul>'
            f'<aside class="boundary"><p>{_esc(note)}</p></aside></section>'
        )
    if run.action.value == "host_query":
        en = lang == "en"
        data = run.result_data if isinstance(run.result_data, dict) else {}
        probe = run.liveness if isinstance(run.liveness, dict) else {}
        facts = [
            f"<li>{'目标' if not en else 'Target'}: {_esc(run.target or data.get('host') or data.get('ip') or text['missing'])}</li>",
            f"<li>{text['updated']}: {_esc(data.get('update_time') or text['missing'])}</li>",
        ]
        if probe.get("enabled") and "checked" in probe:
            facts.append(
                f"<li>{'本地存活探测' if not en else 'Local liveness'}: "
                f"{'已测' if not en else 'checked'} {int(probe.get('checked') or 0)} · "
                f"{'有响应' if not en else 'responded'} {int(probe.get('responsive') or 0)} · "
                f"{'未响应' if not en else 'no response'} {int(probe.get('unresponsive') or 0)} · "
                f"{'未定' if not en else 'inconclusive'} {int(probe.get('inconclusive') or 0)}</li>"
            )
        else:
            facts.append(
                f"<li>{'本地存活探测' if not en else 'Local liveness'}: "
                f"{'本轮未启用' if not en else 'not enabled this run'}</li>"
            )
        heading = "画像来源与探测范围" if not en else "Profile source and probe scope"
        note = (
            "The profile is an indexed observation from the FOFA Host API. When local liveness is enabled, HTTP/TCP "
            "probes cover only the ports returned in this profile and this run's statuses do not prove that a service "
            "is offline, owned by the target or vulnerable. They also do not replace the owner's configuration records."
            if en else "画像来自 FOFA Host API 的索引观察。开启本地存活探测时，HTTP/TCP 探测只覆盖本次画像列出的端口，"
            "响应或超时都不能证明全部端口状态、资产归属或漏洞，也不替代负责人掌握的实际配置与变更记录。"
        )
        return (
            f'<section id="scope"><div class="section-head"><h2>{heading}</h2></div>'
            f'{_method(run, lang, text)}<ul class="facts">{"".join(facts)}</ul>'
            f'<aside class="boundary"><p>{_esc(note)}</p></aside></section>'
        )
    names = [field_label(field, lang) for field in (run.fields or []) if field not in _SKIP_FIELDS]
    joiner = ", " if lang == "en" else "、"
    sep = ": " if lang == "en" else "："
    field_line = joiner.join(names) or "—"
    largest = max((q.available_count for q in run.queries if q.available_count is not None), default=run.population_size or None)
    evidence = grade_counts(run)
    high = int(evidence.get("precision", 0) or 0)
    watch = int(evidence.get("recall", 0) or 0) + int(evidence.get("hypothesis", 0) or 0)
    products = _distribution(run, "product", unknown=text["unknown"], other=text["other"])
    product_line = joiner.join(name for name, _count in products[:3] if name not in (text["other"], text["unknown"]))
    values = {"sample": _num(len(run.assets)), "count": _num(run.result_count), "high": _num(high), "watch": _num(watch)}
    if lang == "en":
        values.update(sample=english_count(len(run.assets), "row"), count=english_count(run.result_count, "row"))
    mode = _result_mode(run)
    if mode == "sample":
        lead_key, plain_key = "lead", "lead_plain"
    elif mode == "full":
        lead_key, plain_key = "lead_full", "lead_full_plain"
    else:
        lead_key, plain_key = "lead_partial", "lead_partial_plain"
    lead = text[lead_key].format(products=_esc(product_line), **values) if product_line else text[plain_key].format(**values)
    if not evidence:
        lead = "No attribution grades recorded." if lang == "en" else "本次未记录归属证据等级。"
    visible, sampled, reason = _coverage_facts(run)
    period = ". " if lang == "en" else "。"
    if reason == "unknown" or not run.result_count:
        coverage_title = text["coverage_range_h"]
        coverage_body = (
            f"Retrieved rows: {_num(sampled)}. Coverage of the primary query cannot be established from these counts."
            if lang == "en" else f"本次取回 {_num(sampled)} 条。无法据此确定主查询的覆盖率。"
        )
    elif mode == "sample":
        stop = {
            "user_limit": text["coverage_stop_user"],
            "page_window": text["coverage_stop_page"],
        }.get(reason, text["coverage_stop_done"])
        coverage_title = text["coverage_h"]
        coverage_body = (
            f"{text['coverage_visible']}{sep}{_num(visible)}{period}"
            f"{text['coverage_sampled']}{sep}{_num(sampled)}{period}{stop} {text['coverage_limit']}"
        )
    elif mode == "full":
        coverage_title = text["coverage_range_h"]
        coverage_body = text["coverage_full_body"].format(
            visible=english_count(visible, "visible match", "visible matches") if lang == "en" else _num(visible),
            pulled=english_count(sampled, "row") if lang == "en" else _num(sampled),
        )
    else:
        stop = {
            "user_limit": text["coverage_stop_cap"],
            "page_window": text["coverage_stop_page"],
        }.get(reason, text["coverage_stop_cap"])
        coverage_title = text["coverage_range_h"]
        coverage_body = (
            f"{text['coverage_visible']}{sep}{_num(visible)}{period}"
            f"{text['coverage_sampled']}{sep}{_num(sampled)}{period}{stop} {text['coverage_partial_limit']}"
        )
    coverage = f'<aside class="boundary coverage"><strong>{coverage_title}</strong><p>{coverage_body}</p></aside>'
    scope_note = text["scope_note"] if mode == "sample" else text["scope_note_full"]
    listed = text["sample_vs"] if mode == "sample" else text["listed_vs"]
    grades = "".join(
        f'<li><span class="tag {grade.tone}">{grade.label(lang)}</span>{text[f"legend_{rank}"]}</li>'
        for rank, grade in GRADES.items()
    )
    cards = _priority_cards(run, lang)
    priority = f'<article class="wide"><h3>{text["priority_h"]}</h3>{cards}</article>' if cards else ""
    return f"""
<section id="scope">
  <div class="section-head"><h2>{text["scope_title"]}</h2><p>{scope_note}</p></div>
  <p class="lead-note">{lead if run.assets else text["asset_empty"]}</p>
  {_method(run, lang, text)}
  <div class="scope-grid">
    <article>
      <h3>{text["range_h"]}</h3>
      <ul>
        <li>{text["fields_label"]}{sep}{_esc(field_line)}</li>
        <li>{listed}{sep}{_num(len(run.assets))} / {_num(run.result_count)}</li>
        <li>{text["visible_label"]}{sep}{_num(largest)}</li>
      </ul>
    </article>
    <article>
      <h3>{text["legend_h"]}</h3>
      <ul class="grade-key">{grades}</ul>
    </article>
    {priority}
  </div>
  {coverage}
  <aside class="boundary"><strong>{text["boundary_h"]}</strong><p>{text["boundary_body"]}</p></aside>
</section>"""


def _priority_cards(run: AgentRun, lang: str) -> str:
    # Rows are already sorted by final grade. A missing grade is never a recommendation.
    cards = []
    for asset, rank in zip(run.assets, run.asset_confidence, strict=False):
        if len(cards) == 4:
            break
        if rank not in GRADES:
            continue
        label, tone = GRADES[rank].label(lang), GRADES[rank].tone
        host = asset.get("host") or asset.get("ip") or "—"
        detail = asset.get("product") or asset.get("server") or asset.get("title") or "—"
        port = asset.get("port") or "—"
        cards.append(
            f'<article class="pick"><span class="tag {tone}">{_esc(label)}</span>'
            f"<strong>{_cell(host)}</strong><em>{_cell(detail)} · {_cell(port)}</em></article>"
        )
    return f'<div class="picks">{"".join(cards)}</div>' if cards else ""


def _table_block(
    table: str,
    *,
    label: str,
    filename: str,
    table_id: str,
    field_labels: list[tuple[str, str]] | None = None,
) -> str:
    if not table.strip():
        return ""
    if f'id="{table_id}"' not in table:
        table = table.replace("<table", f'<table id="{table_id}"', 1)
    english = label == _COPY["en"]["export"]
    hint = "Sort columns · Shift+click for multiple" if english else "点击列名排序 · Shift 点击多列"
    reset = "Original order" if english else "恢复原顺序"
    field_controls = ""
    if field_labels:
        scroll = "Scroll sideways for more fields" if english else "横向滚动查看更多字段"
        hint += f'<span class="scroll-hint" hidden> · {scroll}</span>'
        options = "".join(
            f'<option value="{index}" data-field="{_esc(_slug(field))}">{_esc(title)}</option>'
            for index, (field, title) in enumerate(field_labels, start=1)
        )
        field_label = "Field" if english else "字段"
        export_label = "Export unique TXT" if english else "导出去重 TXT"
        field_controls = (
            f'<label class="column-picker">{field_label} <select id="{_esc(table_id)}-column">{options}</select></label>'
            f'<button type="button" class="export-column" data-target="{_esc(table_id)}" '
            f'data-select="{_esc(table_id)}-column">{export_label}</button>'
        )
    return (
        '<div class="table-block">'
        f'<p class="fine table-hint">{hint}</p>'
        '<div class="table-tools">'
        f'{field_controls}<button type="button" class="reset-order" data-reset="{_esc(table_id)}">{reset}</button>'
        f'<button type="button" class="export" data-target="{_esc(table_id)}" '
        f'data-filename="{_esc(filename)}">{_esc(label)}</button>'
        "</div>"
        f'<div class="table-wrap">{table}</div>'
        "</div>"
    )


def _img(name: str, class_name: str, alt: str) -> str:
    src = _logo(name)
    if not src:
        return ""
    return f'<img class="{class_name}" src="{src}" alt="{_esc(alt)}">'


def _logo(name: str) -> str:
    cached = _LOGO_CACHE.get(name)
    if cached is not None:
        return cached
    path = Path(__file__).resolve().parent / "assets" / name
    if not path.is_file():
        _LOGO_CACHE[name] = ""
        return ""
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    _LOGO_CACHE[name] = f"data:image/png;base64,{encoded}"
    return _LOGO_CACHE[name]


def _slug(value: str) -> str:
    cleaned = re.sub(r"[^A-Za-z0-9_-]+", "-", value).strip("-").lower()
    return cleaned or "field"


_LOGO_CACHE: dict[str, str] = {}


def _evidence_slices(run: AgentRun, lang: str) -> list[tuple[str, int, str]]:
    evidence = grade_counts(run)
    slices = []
    for key, grade in GRADES.items():
        count = int(evidence.get(key, 0) or 0)
        if count > 0:
            slices.append((grade.label(lang), count, grade.chart))
    if slices and run.asset_confidence and not run.assets_truncated and len(run.assets) >= run.result_count:
        missing = len(run.assets) - sum(evidence.values())
        if missing > 0:
            slices.append((UNGRADED.label(lang), missing, UNGRADED.chart))
    return slices


def _donut(slices: list[tuple[str, int, str]], *, center: str) -> str:
    total = sum(value for _name, value, _color in slices)
    radius = 46
    circ = 2 * math.pi * radius
    offset = 0.0
    rings: list[str] = []
    if total <= 0:
        rings.append(f'<circle cx="70" cy="70" r="{radius}" fill="none" stroke="#e6e8ee" stroke-width="14"/>')
    else:
        active = [item for item in slices if item[1] > 0]
        gap = 2.5 if len(active) > 1 else 0
        for name, value, color in active:
            length = max(circ * value / total - gap, 1)
            rings.append(
                f'<circle cx="70" cy="70" r="{radius}" fill="none" stroke="{color}" stroke-width="14" '
                f'stroke-dasharray="{length:.2f} {circ - length:.2f}" stroke-dashoffset="{(-offset):.2f}" '
                f'transform="rotate(-90 70 70)"><title>{_esc(name)} {_num(value)}</title></circle>'
            )
            offset += circ * value / total
    font_size = min(22, 100 // max(1, len(_num(total))))
    return (
        f'<svg class="donut" viewBox="0 0 140 140" role="img" aria-label="{_esc(center)}">'
        f"{''.join(rings)}"
        f'<text x="70" y="74" text-anchor="middle" fill="currentColor" font-size="{font_size}" font-weight="600">{_num(total)}</text>'
        "</svg>"
    )


def _legend(slices: list[tuple[str, int, str]]) -> str:
    if not slices:
        return "<ul class='legend'><li><i style='background:#e6e8ee'></i>—</li></ul>"
    items = "".join(f"<li><i style='background:{color}'></i>{_esc(name)} <b>{_num(value)}</b></li>" for name, value, color in slices)
    return f"<ul class='legend'>{items}</ul>"


def _chart_card(title: str, body: str) -> str:
    return f'<article class="chart"><h3>{_esc(title)}</h3>{body}</article>'


def _bars(rows: list[tuple[str, int, str]]) -> str:
    peak = max((value for _label, value, _color in rows), default=0) or 1
    parts = []
    for label, value, color in rows:
        width = 0 if value <= 0 else max(3, round(value / peak * 100))
        parts.append(
            '<div class="bar-row">'
            f'<span class="bar-name" title="{_esc(label)}">{_esc(label)}</span>'
            f'<span class="bar-track"><span class="bar-fill" style="width:{width}%;background:{color}"></span></span>'
            f'<span class="bar-num">{_num(value)}</span>'
            "</div>"
        )
    return "".join(parts)


def _colored(rows: list[tuple[str, int]]) -> list[tuple[str, int, str]]:
    return [(label, value, _PALETTE[index % len(_PALETTE)]) for index, (label, value) in enumerate(rows)]


def _chart_title(field: str, lang: str) -> str:
    return _CHART_TITLES.get(lang, _CHART_TITLES["zh"]).get(field, field)


def _alive_label(name: str, lang: str, text: dict[str, Any]) -> str:
    if name == "__other__":
        return str(text["other"])
    if str(name).startswith("Blocked"):
        return "已拦截" if lang == "zh" else "Blocked"
    return _ALIVE_LABELS.get(lang, _ALIVE_LABELS["zh"]).get(str(name), str(name))


def _alive_cell(value: Any, lang: str, text: dict[str, Any]) -> str:
    """Translate the visible label, retain the original observation and color its class."""
    if value in (None, "", [], {}):
        return _cell(value)
    label = _alive_label(str(value), lang, text)
    tone = alive_status_tone(value)
    export = f' data-export="{_esc(value)}"' if label != str(value) else ""
    return f'<span class="alive-status alive-{tone}"{export}>{_esc(label)}</span>'


def _liveness_summary(probe: dict[str, Any], lang: str) -> list[str]:
    """Use the same units and interpretation in both report formats."""
    zh = lang == "zh"
    if not probe.get("enabled"):
        return ["本轮未启用存活检测。" if zh else "Liveness checks were disabled for this run."]

    def count(key: str) -> str:
        return _num(probe.get(key))

    def unit(key: str, name: str) -> str:
        return name if probe.get(key) == 1 else name + "s"

    checked, responded, no_response = (count(key) for key in ("checked", "responsive", "unresponsive"))
    if "inconclusive" in probe:
        limited, unclear = count("rate_limited"), count("inconclusive")
        result = [
            f"本轮检测 {checked} 个不同目标，{responded} 个有响应（含 {limited} 个 HTTP 429），"
            f"{no_response} 个未响应，{unclear} 个结果未定。"
            if zh
            else f"Of {checked} distinct {unit('checked', 'target')} checked, {responded} responded "
            f"(including {limited} HTTP 429 {unit('rate_limited', 'response')}), "
            f"{no_response} gave no response and {unclear} had inconclusive results."
        ]
    else:
        # Older snapshots used different totals, including TLS in 'responsive'.
        result = [
            f"旧版记录共 {checked} 个目标，有响应 {responded} 个，未响应 {no_response} 个。"
            if zh
            else f"The previous format recorded {checked} {unit('checked', 'target')}, "
            f"{responded} responsive and {no_response} unresponsive."
        ]
    counters = (
        ("blocked", "个目标由本地策略拦截", f"{unit('blocked', 'target')} blocked by local policy"),
        ("deferred", "个目标暂停未测", f"{unit('deferred', 'target')} deferred without a check"),
        ("skipped_records", "条记录不适用", f"inapplicable {unit('skipped_records', 'row')}"),
        ("reused_records", "条重复记录复用本轮结果", f"duplicate {unit('reused_records', 'row')} using this run’s results"),
    )
    details = [f"{count(key)} {cn if zh else en}" for key, cn, en in counters if probe.get(key)]
    if details:
        result.append("，".join(details) + "。" if zh else ", ".join(details) + ".")
    unverified = probe.get("unverified_tls_responses")
    if unverified:
        result.append(
            f"其中 {count('unverified_tls_responses')} 个目标证书校验失败，忽略证书校验重试后得到 HTTP 状态（存活值带 *）；不代表证书有效。"
            if zh
            else f"{count('unverified_tls_responses')} {unit('unverified_tls_responses', 'target')} failed certificate verification "
            "and returned an HTTP status "
            "only after a retry without certificate verification (marked *). Certificate validity remains unconfirmed."
        )
    result.append(_COPY[lang]["alive_note"])
    return result


def _chart_fields(run: AgentRun) -> list[str]:
    selected = {str(field) for field in (run.fields or [])}
    available = {str(field) for field in (getattr(run, "field_tallies", {}) or {})}
    for asset in run.assets:
        available.update(str(key) for key in asset)
    if any(asset.get("alive_status") not in (None, "") for asset in run.assets):
        available.add("alive_status")
    chosen: list[str] = []
    for field in _CHART_ORDER:
        has_values = field in available or (field == "domain" and "host" in available)
        if not has_values:
            continue
        if field == "alive_status" or not selected or field in selected or (field == "domain" and "host" in selected):
            chosen.append(field)
    return chosen


def _distribution(
    run: AgentRun,
    field: str,
    *,
    unknown: str,
    other: str,
    limit: int = 8,
) -> list[tuple[str, int]]:
    counts = dict((getattr(run, "field_tallies", {}) or {}).get(field) or {})
    if not counts:
        return _tally(run.assets, field, unknown=unknown, other=other, limit=limit)
    extra = int(counts.pop("__other__", 0) or 0)
    ranked = sorted(((name, count) for name, count in counts.items() if name), key=lambda item: (-item[1], item[0]))
    if not ranked:
        return [(other, extra)] if extra else []
    if len(ranked) <= limit and not extra:
        return ranked
    head = ranked[: limit - 1]
    rest = sum(count for _name, count in ranked[limit - 1 :]) + extra
    return [*head, (other, rest)]


def _conclusion(run: AgentRun, lang: str, text: dict[str, Any]) -> str:
    if not run.assets and not (getattr(run, "field_tallies", None) or {}):
        return ""
    visible, pulled, _reason = _coverage_facts(run)
    mode = _result_mode(run)
    sentences: list[str] = []
    if lang == "zh":
        if mode == "sample":
            sentences.append(f"本次为抽样，取回 {_num(pulled)} 条，主查询可见 {_num(visible)} 条。")
        elif mode == "full":
            sentences.append(f"本次取回 {_num(pulled)} 条，已覆盖主查询可见结果。")
        else:
            sentences.append(f"本次取回 {_num(pulled)} 条，主查询可见 {_num(visible)} 条。结论只统计取回记录。")
    elif mode == "sample":
        sentences.append(f"This sample includes {english_count(pulled, 'row')}. The primary query shows {_num(visible)}.")
    elif mode == "full":
        sentences.append(f"This run retrieved {english_count(pulled, 'row')}, covering all visible results of the primary query.")
    else:
        sentences.append(
            f"This run retrieved {english_count(pulled, 'row')}. The primary query shows {_num(visible)}. "
            "The conclusion counts retrieved rows only."
        )
    if _reason == "unknown":
        sentences = [
            f"The distribution covers {english_count(pulled, 'retrieved record')}. Primary query coverage is undetermined."
            if lang == "en" else f"以下按本次取回的 {_num(pulled)} 条记录统计，主查询覆盖率未确定。"
        ]
    mentioned = 0
    for field in ("domain", "port", "protocol", "server", "city", "country"):
        ranked = _distribution(run, field, unknown=text["unknown"], other=text["other"])
        if not ranked or ranked[0][0] in {text["other"], text["unknown"]}:
            continue
        name, count = ranked[0]
        title = _chart_title(field, lang)
        if lang == "zh":
            sentences.append(f"{title}中，{name} 的记录数最多（{_num(count)} 条）。")
        else:
            sentences.append(f"{title} — {name} leads with {_num(count)} {'record' if count == 1 else 'records'}.")
        mentioned += 1
        if mentioned >= 3:
            break
    alive = _distribution(run, "alive_status", unknown=text["unknown"], other=text["other"])
    if alive and not run.liveness:
        parts = [f"{_alive_label(name, lang, text)} {_num(count)}" for name, count in alive if name != text["other"]]
        if lang == "zh":
            sentences.append(f"存活检测：{'，'.join(parts)}。{text['alive_note']}")
        else:
            sentences.append(f"Alive check: {', '.join(parts)}. {text['alive_note']}")
    return "".join(sentences) if lang == "zh" else " ".join(sentences)


_SEVERITY_EN = {
    "critical": "Critical",
    "high": "High",
    "medium": "Medium",
    "low": "Low",
    "info": "Info",
    "unknown": "Unknown",
}


def _scan_advice_block(run: AgentRun, text: dict[str, Any]) -> str:
    advice = (run.scan_advice or "").strip()
    if not advice:
        return ""
    return f'<article class="note advice"><h3>{text["fix_h"]}</h3>{_markdown(advice)}</article>'


def _scan_findings(run: AgentRun, text: dict[str, Any], lang: str) -> str:
    advice = _scan_advice_block(run, text)
    artifact = str(run.scan_artifact or "")
    path = Path(artifact)
    if path.suffix != ".jsonl" or not path.is_file():
        return f'<div class="scan-findings">{advice}</div>' if advice else ""
    from core.scanner import SEVERITY_LABELS, load_nuclei_result

    try:
        result = load_nuclei_result(path, target_count=len(run.scan_targets))
    except OSError:
        return f'<div class="scan-findings">{advice}</div>' if advice else ""
    labels = SEVERITY_LABELS if lang == "zh" else _SEVERITY_EN
    counts = [(labels.get(name, name), count) for name, count in result.severity_counts.items()]
    chart = _chart_card(text["th_sev"], _bars(_colored(counts))) if counts else ""
    rows = []
    for hit in result.grouped()[:40]:
        rows.append(
            "<tr>"
            f'<td class="tight">{_esc(labels.get(hit.severity, hit.severity))}</td>'
            f"<td>{_esc(hit.target)}</td>"
            f"<td>{_esc(hit.name or hit.template_id)}<br><small>{_esc(hit.protocol or 'template-defined')}</small></td>"
            f"<td>{_detail_pills(hit.details, hit.count)}</td>"
            "</tr>"
        )
    if lang == "zh":
        headline = result.headline()
    elif result.findings:
        headline = (
            f"Scanned {result.loaded_targets or result.target_count} targets, "
            f"{len(result.findings)} findings across {result.host_count} sites."
        )
    else:
        headline = f"Scanned {result.loaded_targets or result.target_count} targets, no findings."
    warnings = "".join(f'<p class="warn">{_esc(warning)}</p>' for warning in result.warnings)
    if not result.completed:
        headline = result.headline() if lang == "zh" else f"Scan incomplete; {len(result.findings)} partial matches recorded."
    elif lang == "en" and result.warnings and not result.findings:
        headline = "No matches recorded; network/request anomalies make coverage inconclusive."
    table = ""
    if rows:
        table = _table_block(
            "<table><thead><tr>"
            f'<th class="tight">{text["th_sev"]}</th><th>{text["th_site"]}</th>'
            f"<th>{text['th_check']}</th><th>{text['th_detail']}</th>"
            f"</tr></thead><tbody>{''.join(rows)}</tbody></table>",
            label=text["export"],
            filename="fofamap-nuclei.csv",
            table_id="nuclei-table",
        )
    empty = "" if rows else f"<p>{text['findings_empty']}</p>"
    return f"""
<div class="scan-findings">
  {warnings}
  <h3>{text["findings_title"]}</h3>
  <p>{_esc(headline)}</p>
  {chart}
  {table}
  {empty}
  {advice}
  <p class="fine">{text["findings_note"]}</p>
</div>"""


def _detail_pills(details: tuple[str, ...], count: int) -> str:
    labels = tuple(item for item in details if item) or ((str(count),) if count else ())
    if not labels:
        return ""
    chips = "".join(f"<span>{_esc(item)}</span>" for item in labels)
    return f'<div class="pills">{chips}</div>'


def _tally(assets: list[dict[str, Any]], field: str, *, unknown: str, other: str, limit: int = 6) -> list[tuple[str, int]]:
    counts: dict[str, int] = {}
    for asset in assets:
        raw = asset.get(field)
        if isinstance(raw, list):
            raw = "、".join(str(item) for item in raw if item)
        text = ("" if raw is None else str(raw).strip()) or unknown
        counts[text] = counts.get(text, 0) + 1
    ranked = sorted(counts.items(), key=lambda item: (-item[1], item[0]))
    if not ranked or (len(ranked) == 1 and ranked[0][0] == unknown):
        return []
    if len(ranked) <= limit:
        return ranked
    head = ranked[: limit - 1]
    rest = sum(count for _name, count in ranked[limit - 1 :])
    return [*head, (other, rest)]


def _trim(value: str, limit: int) -> str:
    text = " ".join(value.split())
    if len(text) <= limit:
        return text
    return text[: limit - 1] + "…"


def _model_event(run: AgentRun) -> dict[str, Any] | None:
    events = [event for event in run.route_events if event.get("model")]
    for event in events:
        if event.get("task") == "summarizer":
            return event
    return events[-1] if events else None


def _group_summary(summary: str) -> dict[str, str]:
    sections = _split_sections(summary)
    grouped: dict[str, list[str]] = {"analysis": [], "review": [], "advice": []}
    loose: list[str] = []
    for title, body in sections:
        key = _SECTION_GROUP.get(title)
        rendered = _markdown(body)
        block = f"<h4>{_inline(title)}</h4>{rendered}" if title else rendered
        if key:
            grouped[key].append(block)
        else:
            loose.append(block)
    if loose:
        grouped["analysis"] = loose + grouped["analysis"]
    return {key: "".join(value) for key, value in grouped.items() if value}


def _split_sections(summary: str) -> list[tuple[str, str]]:
    sections: list[tuple[str, str]] = []
    title = ""
    buffer: list[str] = []
    for line in summary.splitlines():
        if line.startswith("## "):
            if title or buffer:
                sections.append((title, "\n".join(buffer).strip()))
            title = line[3:].strip()
            buffer = []
        else:
            buffer.append(line)
    if title or any(line.strip() for line in buffer):
        sections.append((title, "\n".join(buffer).strip()))
    return sections


def _markdown(text: str) -> str:
    parts: list[str] = []
    lines = text.splitlines()
    index = 0
    while index < len(lines):
        line = lines[index].rstrip()
        if not line.strip():
            index += 1
            continue
        if line.startswith("### "):
            parts.append(f"<h4>{_inline(line[4:])}</h4>")
            index += 1
            continue
        if re.match(r"\d+\.\s+", line):
            items: list[str] = []
            while index < len(lines) and re.match(r"\d+\.\s+", lines[index]):
                items.append(re.sub(r"^\d+\.\s+", "", lines[index].strip()))
                index += 1
            parts.append("<ol>" + "".join(f"<li>{_inline(item)}</li>" for item in items) + "</ol>")
            continue
        if line.startswith("- "):
            items = []
            while index < len(lines) and lines[index].startswith("- "):
                items.append(lines[index][2:].strip())
                index += 1
            parts.append("<ul>" + "".join(f"<li>{_inline(item)}</li>" for item in items) + "</ul>")
            continue
        paragraph = [line.strip()]
        index += 1
        while index < len(lines) and lines[index].strip() and not _starts_block(lines[index]):
            paragraph.append(lines[index].strip())
            index += 1
        parts.append(f"<p>{_inline(' '.join(paragraph))}</p>")
    return "".join(parts) or "<p></p>"


def _starts_block(line: str) -> bool:
    return line.startswith(("- ", "### ", "## ")) or bool(re.match(r"\d+\.\s+", line))


def _inline(text: str) -> str:
    escaped = html.escape(text, quote=True)
    escaped = re.sub(r"`([^`]+)`", r"<code>\1</code>", escaped)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    return escaped


def _infer_fields(assets: list[dict[str, Any]]) -> list[str]:
    fields: list[str] = []
    for asset in assets:
        for key in asset:
            if key not in fields and key not in _SKIP_FIELDS:
                fields.append(key)
    return fields


def _cell(value: Any) -> str:
    if value in (None, "", [], {}):
        return "<span class='muted'>—</span>"
    text = str(value).replace("\r", " ").replace("\n", " ")
    if len(text) > 180:
        return f'<span data-export="{_esc(text)}" title="{_esc(text)}">{_esc(text[:177])}…</span>'
    return _esc(text)


def _esc(value: Any) -> str:
    return html.escape("" if value is None else str(value), quote=True)


def _num(value: Any) -> str:
    if value in (None, ""):
        return "—"
    try:
        return f"{int(value):,}"
    except (TypeError, ValueError):
        return _esc(value)
