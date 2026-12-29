"""In-memory quality checks for user-supplied CMDB records."""

from __future__ import annotations

import re
from datetime import date, datetime, timezone

from pydantic import BaseModel, ConfigDict, Field


class InventoryEntry(BaseModel):
    """An internal inventory record. Missing fields and malformed dates are auditable."""

    model_config = ConfigDict(extra="forbid", strict=True, hide_input_in_errors=True)

    asset_id: str | None = Field(default=None, max_length=128)
    owner: str | None = Field(default=None, max_length=256)
    observed_at: str | None = Field(default=None, max_length=64)
    source: str | None = Field(default=None, max_length=256)


_ISSUES = (
    "missing_asset_id",
    "duplicate_groups",
    "duplicate_rows",
    "missing_owner",
    "owner_conflict_groups",
    "missing_source",
    "missing_date",
    "invalid_date",
    "stale",
    "future",
)
_EXAMPLE_LIMIT = 5
_DAY = r"[0-9]{4}-[0-9]{2}-[0-9]{2}"
_TIMESTAMP = re.compile(
    rf"({_DAY}[T ][0-9]{{2}}:[0-9]{{2}}(?::[0-9]{{2}}(?:\.[0-9]+)?)?)"
    r"(Z|[+-][0-9]{2}:[0-5][0-9])"
)


def _utc_day(value: str) -> date:
    if re.fullmatch(_DAY, value):
        return date.fromisoformat(value)
    timestamp = _TIMESTAMP.fullmatch(value)
    if timestamp is None:
        raise ValueError("Expected a calendar date or a timestamp with a UTC offset")
    clock, offset = timestamp.groups()
    # Subsecond precision cannot change the UTC day for whole-minute offsets.
    # Python 3.10 accepts only some fractional lengths and requires +00:00 for Z.
    normalized = clock.partition(".")[0] + ("+00:00" if offset == "Z" else offset)
    return datetime.fromisoformat(normalized).astimezone(timezone.utc).date()


def review_inventory(records: list[InventoryEntry], *, as_of: date, stale_after_days: int = 90) -> dict:
    """Count issues without returning record contents or inferring asset identity.

    Nonblank internal IDs are compared verbatim. A group example marks the
    first row revealing the duplicate or conflicting nonblank owner. Row
    numbers start at 1, and each issue lists at most five examples.
    """
    if not isinstance(as_of, date) or isinstance(as_of, datetime):
        raise ValueError("as_of must be a calendar date")
    if not isinstance(stale_after_days, int) or isinstance(stale_after_days, bool) or stale_after_days < 0:
        raise ValueError("stale_after_days must be a nonnegative integer")

    counts = dict.fromkeys(_ISSUES, 0)
    examples: dict[str, list[int]] = {issue: [] for issue in _ISSUES}

    def mark(issue: str, row: int) -> None:
        counts[issue] += 1
        if len(examples[issue]) < _EXAMPLE_LIMIT:
            examples[issue].append(row)

    first_owner: dict[str, str] = {}
    duplicates: set[str] = set()
    conflicts: set[str] = set()
    for row, entry in enumerate(records, start=1):
        owner = (entry.owner or "").strip()
        if not owner:
            mark("missing_owner", row)
        if not (entry.source or "").strip():
            mark("missing_source", row)

        identifier = entry.asset_id or ""
        if not identifier.strip():
            mark("missing_asset_id", row)
        elif identifier not in first_owner:
            first_owner[identifier] = owner
        else:
            mark("duplicate_rows", row)
            if identifier not in duplicates:
                duplicates.add(identifier)
                mark("duplicate_groups", row)
            if not first_owner[identifier]:
                first_owner[identifier] = owner
            elif owner and first_owner[identifier] != owner and identifier not in conflicts:
                conflicts.add(identifier)
                mark("owner_conflict_groups", row)

        value = (entry.observed_at or "").strip()
        if not value:
            mark("missing_date", row)
            continue
        try:
            observed = _utc_day(value)
        except (ValueError, OverflowError):
            mark("invalid_date", row)
            continue
        age = (as_of - observed).days
        if age < 0:
            mark("future", row)
        elif age > stale_after_days:
            mark("stale", row)

    return {
        "as_of": as_of.isoformat(),
        "stale_after_days": stale_after_days,
        "total_rows": len(records),
        "unique_asset_ids": len(first_owner),
        "counts": counts,
        "examples": examples,
    }
