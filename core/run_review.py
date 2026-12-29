"""Read-only, count-only view of the agent's execution log for delivery channels."""

from __future__ import annotations

from typing import Any


def execution_counts(raw: dict[str, Any] | None) -> dict[str, int]:
    """Never infer executions from returned assets or pass query text to a summary."""
    if not isinstance(raw, dict):
        return {}
    counts = {}
    for key in ("planned", "executed", "pages_used", "page_cap", "records_examined", "record_cap"):
        value = raw.get(key)
        if type(value) is int and value >= 0 and (not key.endswith("_cap") or value > 0):
            counts[key] = value
    if isinstance(raw.get("unexecuted"), list):
        counts["skipped"] = len(raw["unexecuted"])
    if "planned" in counts and "executed" in counts:
        gap = counts["planned"] - counts["executed"]
        if gap < 0 or gap != counts.get("skipped", gap):
            # Inconsistent legacy logs must never produce a full-completion claim.
            counts.pop("planned")
            counts.pop("executed")
        else:
            counts["skipped"] = gap
    return counts


def execution_labels(counts: dict[str, int], lang: str) -> list[tuple[str, str]]:
    """Usage and limits have different units from unique assets and provider billing."""
    en = lang == "en"
    labels = []
    for actual, limit, title in (
        ("executed", "planned", "Queries run / planned" if en else "已执行 / 计划策略"),
        ("pages_used", "page_cap", "Pages used / limit" if en else "已用页数 / 上限"),
        ("records_examined", "record_cap", "Rows before deduplication / limit" if en else "去重前记录 / 上限"),
    ):
        if actual in counts:
            cap = f"{counts[limit]:,}" if limit in counts else "—"
            labels.append((title, f"{counts[actual]:,} / {cap}"))
    return labels


def execution_notice(counts: dict[str, int], lang: str) -> str:
    if missing := counts.get("skipped"):
        if lang == "en" and missing == 1:
            return "1 planned query returned no page. It may have been skipped or rejected. No conclusion can be drawn from this gap."
        return (
            f"{missing:,} planned queries returned no page. They may have been skipped or rejected. "
            "No conclusion can be drawn from those gaps."
            if lang == "en" else f"{missing:,} 条策略未执行或未成功返回页面。这部分缺少观测依据，不能据此判断没有资产。"
        )
    return ""
