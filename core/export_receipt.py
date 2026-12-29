"""Describe a finished export without claiming snapshot completeness."""

from core.fields import search_page_size
from core.models import SearchRequest


def export_window(search: SearchRequest, *, skip_rows: int = 0, start_offset: int | None = None) -> dict:
    size = search_page_size(search.size, search.fields)
    if start_offset is None and not search.cursor:
        start_offset = (search.page - 1) * size
    return {
        "start_page": None if search.cursor else search.page,
        "page_size": size,
        "max_pages": search.max_pages,
        "max_records": search.max_records,
        "row_ceiling": min(search.max_records, max(0, size * search.max_pages - skip_rows)),
        "start_row_offset": start_offset,
        "skip_rows_in_page": skip_rows,
    }


def export_coverage(search: SearchRequest, *, pages: int, written: int, total: int | None,
                    changed: bool, last_empty: bool, has_cursor: bool, cursor_stopped: bool,
                    cursor_fallback: str | None = None, skip_rows: int = 0,
                    start_offset: int | None = None) -> dict:
    window = export_window(search, skip_rows=skip_rows, start_offset=start_offset)
    # Only a stable total and a known starting offset support a count estimate.
    remaining = None
    if total is not None and not changed and not search.cursor and not search.dedupe_by:
        offset = window["start_row_offset"]
        if offset + written <= total:
            remaining = total - offset - written
    if cursor_stopped:
        reason = "cursor_stopped"
    elif remaining == 0:
        reason = "reported_total_reached"
    elif written >= search.max_records:
        reason = "record_limit"
    elif last_empty:
        reason = "empty_page"
    elif pages >= search.max_pages:
        reason = "page_limit"
    elif search.cost_budget is not None:
        reason = "end_or_cost_limit"
    elif not has_cursor and (search.cursor or search.continuous or search.page == 1):
        reason = "no_continuation"
    else:
        reason = "stream_ended"
    coverage = {**window, "pages_received": pages, "reported_total": total, "total_changed": changed,
                "remaining_estimate": remaining, "stop_reason": reason,
                "whole_population": False if search.cursor or search.page != 1 or skip_rows or
                window["start_row_offset"] not in (None, 0) else
                (None if remaining is None else remaining == 0)}
    if cursor_fallback:
        coverage["cursor_page_fallback"] = cursor_fallback
    return coverage


def export_progress(search, *, attempts, pages, written, total, changed, fallback, reserved, charged,
                    skip_rows: int = 0, start_offset: int | None = None):
    window = export_window(search, skip_rows=skip_rows, start_offset=start_offset)
    target = window["row_ceiling"]
    if total is not None and not changed and not search.cursor and not search.dedupe_by:
        offset = window["start_row_offset"]
        remaining = total - offset
        if remaining >= written:
            target = min(target, remaining)
    return {
        "pages_requested": attempts, "pages_received": pages, "rows_written": written,
        "reported_total": total, "estimated_percent": round(100 * written / target, 2) if target else None,
        "target_rows": target, "numbered_fallback": fallback in ("numbered_after_empty", "continued"),
        "budget_used": {"pages": attempts, "records": reserved} if reserved is not None else None,
        "reported_consumed_fpoint": charged,
    }
