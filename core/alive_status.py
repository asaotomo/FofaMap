"""Shared liveness observation classes for ordering and status-code colours.

A liveness answer is a local HTTP/TCP observation, not a FOFA field and not an
ownership or vulnerability claim. ``*`` responses are still responses obtained
after relaxing certificate verification; the star is preserved in the label.
"""

from __future__ import annotations

import re
from typing import Any

_HTTP_CODE = re.compile(r"^([1-5])([0-9]{2})(\*?)$")

TONE_LABELS = {
    "info": "1xx",
    "success": "2xx",
    "redirect": "3xx",
    "client": "4xx",
    "server": "5xx",
    "open": "Open",
    "timeout": "Timeout",
    "error": "Error",
    "deferred": "Deferred / N/A",
    "blocked": "Blocked",
    "unknown": "unknown",
}

# Dark terminal: saturated but soft tones that remain readable on the existing
# navy background. HTML uses corresponding darker ink on the light report.
# The response-code classes (1xx-5xx) and the non-response observations are
# intentionally distinct so colour alone does not merge different meanings.
ALIVE_TERMINAL_COLORS = {
    "info": "#8fd0d8",
    "success": "#86d9ad",
    "redirect": "#8dc3ea",
    "client": "#e2b56f",
    "server": "#ee9494",
    "open": "#86d8dd",
    "timeout": "#c7a17b",
    "error": "#c99aab",
    "deferred": "#93a2b3",
    "blocked": "#b7a0d2",
    "unknown": "#9aa8b9",
}
ALIVE_HTML_COLORS = {
    "info": "#256b73",
    "success": "#1a6b4a",
    "redirect": "#1d5f8a",
    "client": "#8a5a0f",
    "server": "#9b2c2c",
    "open": "#126a73",
    "timeout": "#8a6a3a",
    "error": "#7a4b5c",
    "deferred": "#5f6f7f",
    "blocked": "#6b4f86",
    "unknown": "#5b6b7c",
}


def is_alive_observation(value: Any) -> bool:
    """True for an HTTP response (including unverified-TLS ``*``) or an open TCP port."""
    text = str(value if value is not None else "").strip()
    return text == "Open" or bool(_HTTP_CODE.fullmatch(text))


def _port_number(port: dict[str, Any]) -> int:
    try:
        return int(str(port.get("port")).strip())
    except (TypeError, ValueError):
        return 0


def order_host_ports(ports: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Order host-profile ports with local liveness first, then by port number.

    Without any ``alive_status`` every row is non-alive and this is exactly the
    previous port-number ordering. Equal keys stay in the order FOFA returned.
    """
    return sorted(
        (port for port in ports if isinstance(port, dict)),
        key=lambda port: (not is_alive_observation(port.get("alive_status")), _port_number(port)),
    )


def alive_status_tone(value: Any) -> str:
    """Return a visual class for a liveness observation.

    HTTP response codes are grouped by their first digit (1xx-5xx); TCP ``Open``,
    timeouts, probe errors, deferred checks and locally blocked probes have their
    own tones. ``200*`` and ``302*`` keep the class of their code and the star.
    """
    text = str(value if value is not None else "").strip()
    if text == "Open":
        return "open"
    match = _HTTP_CODE.fullmatch(text)
    if match:
        return {
            "1": "info",
            "2": "success",
            "3": "redirect",
            "4": "client",
            "5": "server",
        }[match.group(1)]
    if text == "Timeout":
        return "timeout"
    if text in {"ConnErr", "DNS", "TLS", "Error"}:
        return "error"
    if text in {"Deferred", "N/A"}:
        return "deferred"
    if text.startswith("Blocked"):
        return "blocked"
    return "unknown"
