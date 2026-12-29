"""Bounded continuation metadata for exports stopped by page or record limits.

The token carries only offsets and identifiers. The server also stores the exact
issued token in the original job result and checks that immutable copy on resume.
This makes the token restart-safe without storing a new signing secret.
"""

from __future__ import annotations

import base64
import binascii
import hashlib
import hmac
import json
from typing import Any

from core.models import ExportRequest

TOKEN_VERSION = 1
_TOKEN_FIELDS = {"v", "job_id", "offset", "page", "skip_rows", "page_size", "budget", "check"}


def budget_fingerprint(budget_id: str | None) -> str | None:
    """Return a stable non-reversible binding for an in-memory or SQLite budget handle."""
    if budget_id is None:
        return None
    return hashlib.sha256(("fofamap-budget:" + budget_id).encode("utf-8")).hexdigest()


def _canonical(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def _checksum(payload: dict[str, Any]) -> str:
    return hashlib.sha256(_canonical(payload).encode("ascii")).hexdigest()


def _encode(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


def _decode(text: str) -> bytes:
    padded = text + "=" * (-len(text) % 4)
    return base64.b64decode(padded.encode("ascii"), altchars=b"-_", validate=True)


def encode_resume_token(
    *, job_id: str, offset: int, page: int, skip_rows: int, page_size: int,
    budget_binding: str | None,
) -> str:
    payload = {
        "v": TOKEN_VERSION,
        "job_id": job_id,
        "offset": offset,
        "page": page,
        "skip_rows": skip_rows,
        "page_size": page_size,
        "budget": budget_binding,
    }
    payload["check"] = _checksum(payload)
    return _encode(_canonical(payload).encode("ascii"))


def decode_resume_token(value: str) -> dict[str, Any]:
    """Decode a continuation token and validate its shape and self-checksum."""
    if not isinstance(value, str) or not value or len(value) > 4096:
        raise ValueError("resume_token is invalid")
    try:
        payload = json.loads(_decode(value).decode("ascii"))
    except (ValueError, UnicodeError, binascii.Error):
        raise ValueError("resume_token is invalid") from None
    if not isinstance(payload, dict) or set(payload) != _TOKEN_FIELDS:
        raise ValueError("resume_token is invalid")
    check = payload.pop("check")
    if not isinstance(check, str) or not hmac.compare_digest(check, _checksum(payload)):
        raise ValueError("resume_token failed its integrity check")
    if payload["v"] != TOKEN_VERSION or type(payload["v"]) is not int:
        raise ValueError("resume_token version is not supported")
    if not isinstance(payload["job_id"], str) or not payload["job_id"]:
        raise ValueError("resume_token is invalid")
    for field in ("offset", "page", "skip_rows", "page_size"):
        if type(payload[field]) is not int:
            raise ValueError("resume_token is invalid")
    offset, page = payload["offset"], payload["page"]
    skip, page_size = payload["skip_rows"], payload["page_size"]
    if offset < 0 or page < 1 or page_size < 1 or not 0 <= skip < page_size:
        raise ValueError("resume_token offsets are invalid")
    if page != offset // page_size + 1 or skip != offset % page_size:
        raise ValueError("resume_token offsets are inconsistent")
    budget = payload["budget"]
    if budget is not None and (
        not isinstance(budget, str) or len(budget) != 64
        or any(ch not in "0123456789abcdef" for ch in budget)
    ):
        raise ValueError("resume_token budget binding is invalid")
    return payload


def build_continuation(
    *, job_id: str, request: ExportRequest, coverage: dict[str, Any], records: int,
    start_row_offset: int | None, budget_binding: str | None,
    previous_job_id: str | None = None, root_job_id: str | None = None,
    segment_index: int = 0,
) -> dict[str, Any]:
    """Return continuation metadata for a finished export segment.

    Only stable-total exports stopped at a caller-declared page/record ceiling
    are offered continuation. Explicit cursors, continuous mode and server-side
    dedupe_by need state that cannot be reconstructed from a row offset alone.
    """
    search = request.search
    remaining = coverage.get("remaining_estimate")
    total = coverage.get("reported_total")
    size = coverage.get("page_size")
    if not isinstance(size, int) or size < 1:
        return {"available": False, "reason": "invalid_page_size"}
    if remaining == 0:
        return {"available": False, "reason": "complete"}
    if not isinstance(remaining, int) or remaining < 0:
        return {"available": False, "reason": "unknown_remaining"}
    if search.cursor or search.continuous or search.dedupe_by:
        return {"available": False, "reason": "unsupported_search_mode"}
    if coverage.get("total_changed") or not isinstance(total, int):
        return {"available": False, "reason": "unknown_or_changed_total"}
    if start_row_offset is None or not isinstance(start_row_offset, int) or start_row_offset < 0:
        return {"available": False, "reason": "unknown_start_offset"}
    if not isinstance(records, int) or records <= 0:
        return {"available": False, "reason": "no_progress"}
    reason = coverage.get("stop_reason")
    at_page_ceiling = (
        reason in {"page_limit", "record_limit"}
        or (reason == "empty_page" and coverage.get("pages_received", 0) >= search.max_pages)
    )
    if not at_page_ceiling:
        return {"available": False, "reason": "not_stopped_at_declared_limit"}
    next_offset = start_row_offset + records
    if next_offset + remaining != total:
        return {"available": False, "reason": "inconsistent_remaining_estimate"}
    next_page = next_offset // size + 1
    skip_rows = next_offset % size
    token = encode_resume_token(
        job_id=job_id, offset=next_offset, page=next_page, skip_rows=skip_rows,
        page_size=size, budget_binding=budget_binding,
    )
    return {
        "available": True,
        "next_start_page": next_page,
        "skip_rows_in_page": skip_rows,
        "next_row_offset": next_offset,
        "remaining_estimate": remaining,
        "reported_total": total,
        "page_size": size,
        "resume_token": token,
        "budget_required": budget_binding is not None,
        "root_job_id": root_job_id or job_id,
        "previous_job_id": previous_job_id,
        "segment_index": segment_index,
        "rows_before_segment": start_row_offset,
        "rows_in_segment": records,
        "rows_through_segment": next_offset,
    }
