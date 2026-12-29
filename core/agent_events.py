"""Agent timeline events. Keep interface text distinct from model and source text."""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime
from enum import Enum
from typing import TYPE_CHECKING, Any

from pydantic import BaseModel, Field, PrivateAttr

from utils.i18n import StepText, language
from utils.logger import logger

if TYPE_CHECKING:
    from core.agent import AgentRun


class AgentState(str, Enum):
    INTENT = "intent_parsing"
    RESEARCH = "research"
    VALIDATE = "query_validation"
    EXECUTE = "execute"
    EVALUATE = "evaluate"
    REFLECT = "reflect"
    REPAIR = "query_repair"
    SUMMARIZE = "summarize"
    COMPLETED = "completed"
    FAILED = "failed"


class AgentStep(BaseModel):
    state: AgentState
    detail: str
    started_at: datetime = Field(default_factory=datetime.now)
    data: dict[str, Any] = Field(default_factory=dict)
    # Both editions are rendered from the same run. Keep the public JSON schema
    # intact and do not translate arbitrary strings read from older snapshots.
    _wording: StepText | None = PrivateAttr(default=None)

    def display_detail(self, lang: str) -> str:
        if self._wording and self.detail in (self._wording.zh, self._wording.en):
            return self._wording.render(lang)
        return self.detail


def record_step(
    run: AgentRun,
    state: AgentState,
    detail: str,
    *,
    data: dict[str, Any] | None = None,
    on_progress: Callable[[AgentRun, AgentStep], None] | None = None,
) -> None:
    if run.steps and run.steps[-1].state in (AgentState.COMPLETED, AgentState.FAILED):
        raise RuntimeError("Cannot append a step after the run has finished")
    text = detail.render(language()) if isinstance(detail, StepText) else detail
    step = AgentStep(state=state, detail=text, data=data or {})
    if isinstance(detail, StepText):
        step._wording = detail
    run.state = state
    run.steps.append(step)
    if on_progress:
        try:
            on_progress(run, step)
        except Exception as exc:
            # Diagnostics from an observer can contain report data.
            logger.warning(f"Agent progress observer failed ({type(exc).__name__})")
