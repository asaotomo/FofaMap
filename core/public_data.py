"""Machine-readable views for account and Agent responses."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:
    from core.agent import AgentRun


_CREDENTIAL_FIELDS = {
    "key", "apikey", "apikeys", "fofakey", "fofaapikey", "fallbackapikeys", "xapikey", "accesskey", "accesskeysecret",
    "token", "apitoken", "authtoken", "accesstoken", "refreshtoken", "idtoken", "approvaltoken", "xauthtoken",
    "password", "passphrase", "secret", "secretkey", "privatekey", "clientsecret", "apisecret", "authorization",
    "cookie", "setcookie", "sessionid", "sessiontoken", "bearertoken",
}


def public_account(value: Any) -> Any:
    """Copy account JSON, excluding credential fields at any depth. Keep the client's own data intact."""
    if isinstance(value, list):
        return [public_account(item) for item in value]
    if isinstance(value, dict):
        return {
            key: public_account(item)
            for key, item in value.items()
            if re.sub(r"[\s._-]+", "", key.casefold()) not in _CREDENTIAL_FIELDS
        }
    return value


def public_agent_error(error: dict[str, Any]) -> dict[str, Any]:
    """Never re-emit upstream bodies, which may echo prompts, queries and credentials."""
    from core.agent import UnverifiedScopeError

    code = error.get("code")
    if not isinstance(code, str) or not re.fullmatch(r"[A-Za-z][A-Za-z0-9_.-]{0,79}", code):
        code = "agent_error"
    safe: dict[str, Any] = {
        "code": code,
        "message": UnverifiedScopeError.message_en if code == UnverifiedScopeError.code else "Agent failed",
    }
    for field in ("api_code", "status_code"):
        if field in error and (error[field] is None or type(error[field]) is int):
            safe[field] = error[field]
    if isinstance(error.get("retryable"), bool):
        safe["retryable"] = error["retryable"]
    return safe


def public_agent_run(run: AgentRun) -> AgentRun:
    """Copy just the failed diagnostics before serving or persisting a run."""
    if run.error is None:
        return run
    from core.agent_events import AgentStep

    error = public_agent_error(run.error)
    # Build a new step so a different report language cannot reveal the old
    # diagnostic, even when one edition already matches the public message.
    steps = [
        AgentStep(state=step.state, started_at=step.started_at, detail=error["message"], data=dict(error))
        if step.state.value == "failed" else step
        for step in run.steps
    ]
    return run.model_copy(update={"error": error, "steps": steps})
