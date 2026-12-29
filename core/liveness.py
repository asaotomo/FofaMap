"""Explicit liveness intent, saved overrides and fresh scheduled HTTP/TCP observations."""

from __future__ import annotations

import re
from collections import Counter
from collections.abc import Iterable
from datetime import datetime, timezone
from typing import TYPE_CHECKING, Any

from config import settings
from core.alive_status import order_host_ports
from utils.helpers import FastChecker, asset_probe_target, insert_alive_status_field

if TYPE_CHECKING:
    from core.agent import AgentRun


_LOCAL_FIELDS = {"alive_status", "alive_checked_at", "alive_error"}


def liveness_intent(text: str) -> bool | None:
    matches = list(
        re.finditer(
            r"存活(?:检测|探测|验证)?|探活|可达性(?:检测|验证)|连通性(?:检测|验证)|检测.{0,5}存活|"
            r"alive\s*(?:check|test)|check\s*(?:liveness|reachability)|reachability\s*(?:check|test)",
            text,
            re.I,
        )
    )
    if not matches:
        return None
    result = None
    for match in matches:
        before = text[max(0, match.start() - 15) : match.start()]
        after = text[match.end() : match.end() + 8]
        disabled = bool(
            re.search(r"(?:不|无需|不要|不用|不需要|关闭|禁用)(?:进行|做|开启|执行|再做|再|任何|的)*\s*$", before)
            or re.search(r"\b(?:no|without|disable|skip|do not)\s*$", before, re.I)
            or re.match(r"\s*(?:关闭|禁用|不要做)", after)
        )
        result = not disabled
    return result


def resolve_liveness(task: str, override: bool | None, default: bool) -> tuple[bool, str]:
    explicit = liveness_intent(task)
    if explicit is not None:
        return explicit, "task_request" if explicit else "task_opt_out"
    if override is not None:
        return override, "task_setting"
    return default, "global_default"


def indexed_values(values: dict) -> dict:
    """Probe observations are not FOFA inventory changes."""
    return {key: value for key, value in values.items() if key not in _LOCAL_FIELDS}


class LivenessRun:
    """Reuse observations only within this run. A later run starts with empty state."""

    def __init__(self, timeout: int):
        self.timeout = timeout
        self.statuses: dict[str, int | str] = {}
        self.paused_hosts: set[str] = set()
        self.skipped_records = 0
        self.reused_records = 0

    async def observe(self, rows: list[dict]) -> None:
        targets = [asset_probe_target(row) for row in rows]
        pending = list(dict.fromkeys(target for target in targets if target and target not in self.statuses))
        skipped = targets.count(None)
        self.skipped_records += skipped
        self.reused_records += len(rows) - skipped - len(pending)
        if pending:
            observations = await FastChecker.check_alive(pending, timeout=self.timeout, paused_hosts=self.paused_hosts)
            self.statuses.update({target: observations.get(target, "Error") for target in pending})
        for row, target in zip(rows, targets, strict=True):
            row["alive_status"] = self.statuses[target] if target else "N/A"

    def summary(self, source: str) -> dict:
        results = summarize_observations(self.statuses.values())
        results["skipped_records"] += self.skipped_records
        return {
            **results,
            "enabled": True,
            "source": source,
            "checked_at": datetime.now(timezone.utc).isoformat(),
            "timeout_seconds": self.timeout,
            "reused_records": self.reused_records,
            "note": "HTTP statuses ending in * were obtained by retrying after certificate verification failed; "
            "they show a response, not a valid certificate. Unverified results stay distinct from direct verified statuses. "
            "TLS and DNS errors are inconclusive. "
            "A timeout does not establish that the service is offline.",
        }


async def probe_host_ports(
    data: dict[str, Any],
    *,
    target: str | None = None,
    timeout: int | None = None,
    observations: LivenessRun | None = None,
) -> dict[str, Any]:
    """Probe every port listed in a FOFA host profile and attach local observations.

    HTTP-family protocols (http/https/ws/wss/tls/ssl and ports with no protocol)
    are probed with HTTP; other protocols use TCP; UDP rows are reported as N/A.
    ``alive_status`` is written onto each port dict, so host tables can share the
    same alive-first ordering and response-code colours as asset rows. The
    returned summary counts distinct probe targets. Nothing here changes the
    FOFA-indexed port list or turns a probe into ownership/vulnerability evidence.
    """
    raw_ports = data.get("ports") if isinstance(data.get("ports"), list) else []
    host = str(data.get("host") or data.get("ip") or target or "").strip()
    runner = observations or LivenessRun(timeout if timeout is not None else settings.fast_check.timeout)
    rows: list[dict[str, Any]] = []
    ports: list[dict[str, Any]] = []
    for port in raw_ports:
        if not isinstance(port, dict):
            continue
        rows.append(
            {
                "host": host,
                "ip": str(data.get("ip") or "").strip(),
                "port": port.get("port"),
                "protocol": str(port.get("protocol") or port.get("base_protocol") or "").strip().lower(),
            }
        )
        ports.append(port)
    if rows:
        await runner.observe(rows)
        for port, row in zip(ports, rows, strict=True):
            port["alive_status"] = row.get("alive_status", "N/A")
        data["ports"] = order_host_ports(ports)
    return runner.summary("host_profile")


def summarize_observations(statuses: Iterable[int | str]) -> dict:
    """Summarize supplied results, without issuing requests or inferring that a service is down."""
    counts = Counter(map(str, statuses))
    codes: dict[int, int] = {}
    unverified_tls_responses = 0
    for status, count in counts.items():
        match = re.fullmatch(r"([1-5][0-9]{2})(\*?)", status)
        if not match:
            continue
        code = int(match.group(1))
        codes[code] = codes.get(code, 0) + count
        if match.group(2):
            unverified_tls_responses += count
    blocked = sum(n for status, n in counts.items() if status.startswith("Blocked"))
    checked = sum(counts.values()) - blocked - counts["Deferred"] - counts["N/A"]
    responsive = sum(codes.values()) + counts["Open"]
    unresponsive = counts["Timeout"] + counts["ConnErr"]
    return {
        "checked": checked,
        "responsive": responsive,
        "http_responses": sum(codes.values()),
        "http_success": sum(n for code, n in codes.items() if 200 <= code < 300),
        "tcp_open": counts["Open"],
        "tls_errors": counts["TLS"],
        "unresponsive": unresponsive,
        "inconclusive": checked - responsive - unresponsive,
        "unverified_tls_responses": unverified_tls_responses,
        "blocked": blocked,
        "rate_limited": codes.get(429, 0),
        "deferred": counts["Deferred"],
        "skipped_records": counts["N/A"],
        "status_counts": dict(counts),
    }


async def probe_scheduled_assets(run: AgentRun, *, enabled: bool, source: str, timeout: int) -> dict:
    if not enabled:
        return {"enabled": False, "source": source}
    observations = LivenessRun(timeout)
    await observations.observe(run.assets)
    run.fields = insert_alive_status_field(run.fields)
    # A schedule may have tallies for the previous data set. Reflect the fresh observations in reports.
    run.field_tallies["alive_status"] = dict(Counter(str(row["alive_status"]) for row in run.assets))
    return observations.summary(source)
