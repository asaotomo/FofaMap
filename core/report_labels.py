"""Shared human-readable labels for report editions. Machine values remain unchanged."""

from __future__ import annotations

from typing import TYPE_CHECKING

from core.run_review import execution_counts

if TYPE_CHECKING:
    from core.agent import AgentRun


def english_count(count: int, singular: str, plural: str | None = None) -> str:
    word = singular if count == 1 else (plural or singular + "s")
    return f"{count:,} {word}"


_STATE = {
    "zh": {
        "completed": "已完成",
        "failed": "未完成",
        "intent_parsing": "需求解析",
        "query_validation": "语法校验",
        "execute": "资产查询",
        "evaluate": "结果评估",
        "reflect": "动态反思",
        "query_repair": "语句修正",
        "summarize": "生成总结",
        "research": "背景资料检索",
    },
    "en": {
        "completed": "Completed",
        "failed": "Incomplete",
        "intent_parsing": "Intent",
        "query_validation": "Validation",
        "execute": "Search",
        "evaluate": "Evaluation",
        "reflect": "Reflection",
        "query_repair": "Repair",
        "summarize": "Summary",
        "research": "Background research",
    },
}
_ACTION = {
    "zh": {"fofa_search": "资产检索", "host_query": "主机画像", "stat_query": "统计聚合", "icon_query": "图标检索"},
    "en": {"fofa_search": "Asset search", "host_query": "Host profile", "stat_query": "Statistics", "icon_query": "Icon search"},
}
_STRATEGY = {
    "zh": {"precision": "精准", "balanced": "均衡", "recall": "召回", "hypothesis": "假设"},
    "en": {"precision": "Precision", "balanced": "Balanced", "recall": "Recall", "hypothesis": "Hypothesis"},
}
_SCAN = {
    "zh": {
        "not_requested": "未请求扫描",
        "failed": "扫描失败",
        "disabled_by_administrator": "管理员已禁用扫描",
        "awaiting_scan_plan_approval": "等待审批扫描方案",
        "approval_required_interactive_cli": "需在交互式终端审批",
        "component_install_declined": "已拒绝安装组件",
        "no_scan_targets_or_incomplete_plan": "没有待扫描目标或方案不完整",
        "no_targets": "没有待扫描目标",
        "no_scan_targets": "没有待扫描目标",
        "recommendation_only_no_user_authorization": "仅有建议，尚未授权",
        "declined": "审批未通过",
        "cancelled": "用户停止扫描，结果不完整",
        "no_targets_after_selection": "筛选后无待扫描目标",
        "report_only": "仅生成报告，未扫描",
        "completed": "已执行",
        "blocked_by_agent_error": "因侦察失败而停止",
        "user_requested_agent_not_recommended": "用户要求，模型未推荐",
        "not_recommended_by_agent": "模型不建议扫描",
        "incomplete_or_empty_scan_plan": "扫描方案不完整",
    },
    "en": {
        "not_requested": "Scan not requested",
        "failed": "Scan failed",
        "disabled_by_administrator": "Scanning disabled by the administrator",
        "awaiting_scan_plan_approval": "Awaiting scan plan approval",
        "approval_required_interactive_cli": "Approval required in the interactive CLI",
        "component_install_declined": "Component installation declined",
        "no_scan_targets_or_incomplete_plan": "No targets or incomplete plan",
        "no_targets": "No scan targets",
        "no_scan_targets": "No scan targets",
        "recommendation_only_no_user_authorization": "Recommended only, not authorized",
        "declined": "Approval declined",
        "cancelled": "Cancelled with partial results",
        "no_targets_after_selection": "No targets after selection",
        "report_only": "Report only (no scan)",
        "completed": "Executed",
        "blocked_by_agent_error": "Stopped after reconnaissance failed",
        "user_requested_agent_not_recommended": "Requested by user, not recommended",
        "not_recommended_by_agent": "Model does not recommend a scan",
        "incomplete_or_empty_scan_plan": "Scan plan incomplete",
    },
}

_RESEARCH = {
    "host_supplied": ("宿主提供，未联网核验", "Supplied by the host, not verified online"),
    "disabled": ("未启用", "Disabled"),
    "completed": ("已完成", "Completed"),
    "failed": ("检索失败", "Research failed"),
    "skipped": ("已跳过", "Skipped"),
    "no_findings": ("未提取到资料", "No findings"),
    "no_queries": ("没有检索问题", "No research questions"),
    "extraction_failed": ("资料提取失败", "Extraction failed"),
    "no_results": ("无结果", "No results"),
    "not_needed": ("无需检索", "No research needed"),
    "unavailable": ("不可用", "Unavailable"),
}


def research_status(status: str, lang: str) -> str:
    return _RESEARCH.get(status, (status, status))[lang == "en"]


def state_label(state: str, lang: str) -> str:
    return _STATE[lang].get(state, state)


def action_label(action: str, lang: str) -> str:
    return _ACTION[lang].get(action, action)


def strategy_label(strategy: str, lang: str) -> str:
    return _STRATEGY[lang].get(strategy, strategy)


def scan_label(status: str, lang: str) -> str:
    return _SCAN[lang].get(status, status)


def report_status(run: AgentRun, lang: str) -> tuple[str, bool]:
    """Keep the execution outcome and coverage warning consistent across formats."""
    if run.error or run.state.value == "failed":
        return state_label("failed", lang), True
    incomplete = bool(execution_counts(run.query_execution).get("skipped")) or run.query_execution.get("coverage_complete") is False
    if incomplete and run.state.value == "completed":
        return ("Gaps in execution" if lang == "en" else "策略执行不完整"), True
    return state_label(run.state.value, lang), incomplete
