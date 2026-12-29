"""Authenticated, in-memory checks that require no FOFA or model calls."""

from __future__ import annotations

from datetime import date
from typing import Annotated, Any, Literal

from fastapi import APIRouter, Depends
from pydantic import BaseModel, ConfigDict, FailFast, Field, field_validator

from core.field_selection import MAX_ATTEMPTS, SelectionPolicy
from core.fields import account_tier
from core.inventory_quality import InventoryEntry, review_inventory
from core.liveness import summarize_observations
from service.auth import require_service_auth

router = APIRouter(prefix="/v1", dependencies=[Depends(require_service_auth)], tags=["Local checks"])


class ObservationRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True, hide_input_in_errors=True)
    statuses: Annotated[list[
        Annotated[int, Field(ge=100, le=599)]
        | Annotated[str, Field(pattern=r"^([1-5][0-9]{2}\*?|Open|TLS|DNS|ConnErr|Timeout|Error|Blocked|Deferred|N/A)$")]
    ], FailFast()] = Field(min_length=1, max_length=10_000, examples=[[200, "429*", "TLS", "Deferred"]])


class ObservationResult(BaseModel):
    checked: int
    responsive: int
    http_responses: int
    http_success: int
    tcp_open: int
    tls_errors: int
    unverified_tls_responses: int = 0
    unresponsive: int
    inconclusive: int
    blocked: int
    rate_limited: int
    deferred: int
    skipped_records: int
    status_counts: dict[str, int]


@router.post("/liveness/summary", response_model=ObservationResult)
def liveness_summary(request: ObservationRequest):
    """Count supplied values once per entry. Accepts no URLs and makes no outgoing requests.

    A trailing * marks an HTTP response with an unverified certificate. Both 429 and 429* count as rate limited.
    Blocked, Deferred and N/A are excluded from the checked total.
    """
    return summarize_observations(request.statuses)


class FieldSelectionRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True, strict=True)

    intent: str = Field(default="", max_length=4000)
    vip_level: int | None = Field(default=None, ge=0)
    tier: Literal["", "registered", "personal", "professional", "business", "enterprise"] = ""
    size: int = Field(default=100, ge=1, le=10_000)
    max_records: int | None = Field(default=None, ge=1, le=1000)
    max_pages: int | None = Field(default=None, ge=1, le=20)
    # Invalid model choices belong to the policy so callers receive correction feedback.
    proposal: dict[str, Any] | None = Field(default=None, description="Proposed fields (list of names) and max_pages (integer).")
    attempt: int = Field(default=1, ge=1, le=MAX_ATTEMPTS)


class SelectionPlan(BaseModel):
    fields: list[str]
    size: int
    max_pages: int
    max_records: int


class FieldSelectionResult(BaseModel):
    status: Literal["propose", "retry", "accepted", "fallback"]
    constraints: dict[str, Any]
    feedback: list[str]
    selection: SelectionPlan


@router.post("/fields/selection", response_model=FieldSelectionResult)
def select_fields(request: FieldSelectionRequest):
    """Check a caller's column and page proposal locally. Omit proposal for the constraints and a local suggestion.

    The supplied vip_level takes priority over tier. With no limits the default is one page.
    On retry, use the feedback to revise the proposal and increment attempt up to three.
    """
    tier = account_tier(request.vip_level) if request.vip_level is not None else request.tier
    # When only a row cap is given, the selected columns can reduce the effective page size.
    pages = request.max_pages or (20 if request.max_records is not None else 1)
    policy = SelectionPolicy(
        intent=request.intent,
        tier=None if tier in {"", "registered"} else tier,
        size=request.size,
        max_records=request.max_records or min(1000, request.size * pages),
        max_pages=pages,
    )
    return policy.review(request.proposal, attempt=request.attempt)


class InventoryQualityRequest(BaseModel):
    model_config = ConfigDict(extra="forbid", hide_input_in_errors=True, strict=True)

    records: Annotated[list[InventoryEntry], FailFast()] = Field(min_length=1, max_length=10_000)
    as_of: date
    stale_after_days: int = Field(default=90, ge=0, le=36_500)

    @field_validator("as_of", mode="before")
    @classmethod
    def calendar_date(cls, value: Any) -> date:
        if not isinstance(value, str) or len(value) != 10 or value[4] != "-" or value[7] != "-":
            raise ValueError("Expected YYYY-MM-DD")
        return date.fromisoformat(value)


class InventoryQualityResult(BaseModel):
    as_of: date
    stale_after_days: int
    total_rows: int
    unique_asset_ids: int
    counts: dict[str, int]
    examples: dict[str, list[int]]


@router.post("/inventory/quality", response_model=InventoryQualityResult)
def inventory_quality(request: InventoryQualityRequest):
    """Check supplied inventory rows in memory. Return counts and at most five one-based row numbers per issue."""
    return review_inventory(request.records, as_of=request.as_of, stale_after_days=request.stale_after_days)
