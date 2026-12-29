"""Pure helpers for deterministic multi-stage mapping runs."""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable
from typing import Any

from core.agent import _asset_identity

RUN_PLAN_DEFAULT_FIELDS = (
    "host",
    "ip",
    "port",
    "protocol",
    "title",
    "domain",
    "status_code",
    "server",
    "org",
    "cert.subject.org",
)


def allocate_shared_pages(total_pages: int, stage_count: int) -> list[int]:
    """Split a shared page budget across stages deterministically in plan order."""
    if stage_count <= 0:
        return []
    if total_pages < 0:
        raise ValueError("total_pages must be non-negative")
    base, extra = divmod(total_pages, stage_count)
    return [base + (1 if index < extra else 0) for index in range(stage_count)]


def _row_key(row: dict[str, Any]) -> tuple[str, ...]:
    return (*_asset_identity(row), str(row.get("ip") or "").strip().lower())


def merge_plan_rows(stages: Iterable[tuple[int, list[dict[str, Any]]]]) -> tuple[list[dict[str, Any]], int]:
    """Merge stage rows in plan order and annotate each row with its matching stage orders.

    Duplicate endpoints keep their first observation; empty fields are filled from later
    observations. Returns merged rows and the number of cross-stage duplicates removed.
    """
    merged: dict[tuple[str, ...], dict[str, Any]] = {}
    order: list[tuple[str, ...]] = []
    duplicates = 0
    for stage_order, rows in stages:
        for original in rows:
            row = dict(original)
            key = _row_key(row)
            existing = merged.get(key)
            if existing is None:
                row["matched_stage_orders"] = [stage_order]
                merged[key] = row
                order.append(key)
                continue
            duplicates += 1
            stage_orders = existing.setdefault("matched_stage_orders", [])
            if stage_order not in stage_orders:
                stage_orders.append(stage_order)
            for field, value in row.items():
                if field == "matched_stage_orders":
                    continue
                if not existing.get(field) and value:
                    existing[field] = value
    return [merged[key] for key in order], duplicates


def _top_counts(rows: list[dict[str, Any]], field: str, limit: int = 8) -> list[dict[str, Any]]:
    counts: Counter[str] = Counter()
    for row in rows:
        value = str(row.get(field) or "").strip()
        if value:
            counts[value] += 1
    return [{"value": value, "count": count} for value, count in counts.most_common(limit)]


def summarize_rows(rows: list[dict[str, Any]]) -> dict[str, Any]:
    """Build a compact, deterministic evidence summary from already returned rows."""
    hosts = {str(row.get("host") or "").strip().lower() for row in rows if str(row.get("host") or "").strip()}
    ips = {str(row.get("ip") or "").strip().lower() for row in rows if str(row.get("ip") or "").strip()}
    return {
        "unique_assets": len(rows),
        "unique_hosts": len(hosts),
        "unique_ips": len(ips),
        "top": {
            "ports": _top_counts(rows, "port"),
            "protocols": _top_counts(rows, "protocol"),
            "servers": _top_counts(rows, "server"),
            "status_codes": _top_counts(rows, "status_code"),
            "certificate_subjects": _top_counts(rows, "cert.subject.org"),
            "network_orgs": _top_counts(rows, "org"),
        },
    }


def compact_triage(triage: dict[str, Any]) -> dict[str, Any]:
    """Keep the actionable triage fields without the long explanatory sections."""
    return {
        "perspective": triage.get("perspective"),
        "coverage": triage.get("coverage"),
        "signals": [
            {
                "id": signal.get("id"),
                "label": signal.get("label"),
                "count": signal.get("count"),
                "confidence": signal.get("confidence"),
            }
            for signal in triage.get("signals") or []
        ],
        "signal_endpoint_coverage": triage.get("signal_endpoint_coverage"),
        "certificate_evidence": triage.get("certificate_evidence"),
        "missing_high_value_fields": triage.get("missing_high_value_fields"),
    }
