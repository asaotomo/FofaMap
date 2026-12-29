"""Extract complete FOFA expressions from public search results without executing page content."""

from __future__ import annotations

import html
import ipaddress
import re
from datetime import datetime
from typing import Any
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from core.advisories import _ID, _PUBLICATION_ZONE, _UNSAFE, _source
from core.query_validation import FIELDS, validate_query
from utils.datetime_compat import parse_iso_datetime

_ATOM = r'(?P<field>[a-z_][a-z0-9_.]*)\s*(?P<op>==|!=|\*=|>=|<=|=|>|<)\s*(?P<value>"(?:[^"\\]|\\.)*"|true\b|false\b|-?\d+\b)'
_TOKEN = re.compile(rf"(?<![a-z0-9_.])(?:{_ATOM})|&&|\|\||[()]", re.I)


def public_source(row: Any) -> dict[str, str] | None:
    """Accept public article metadata, retaining its actual trust category."""
    known = _source(row)
    if known:
        return known
    if not isinstance(row, dict) or not isinstance(row.get("url"), str):
        return None
    raw = row["url"]
    if len(raw) > 1500 or _UNSAFE.search(raw):
        return None
    try:
        parts = urlsplit(raw)
        host = (parts.hostname or "").lower()
        if parts.scheme != "https" or parts.username or parts.password or parts.port not in (None, 443):
            return None
        if not re.fullmatch(r"[a-z0-9.-]+", host) or "." not in host or not parts.path.strip("/"):
            return None
        if host.endswith((".local", ".internal", ".localhost", ".lan")) or re.search(r"%(?:00|0a|0d|5c)", raw, re.I):
            return None
        try:
            if not ipaddress.ip_address(host).is_global:
                return None
        except ValueError:
            pass
    except ValueError:
        return None
    title = row.get("title")
    if not isinstance(title, str) or not title.strip():
        return None
    title = " ".join(_UNSAFE.sub(" ", title[:512]).split())[:180]
    # Keep article identity parameters; remove tracking and credential parameters.
    query = urlencode([(key, value) for key, value in parse_qsl(parts.query) if key.lower() in {"id", "p", "article", "post"}])
    url = urlunsplit(("https", host, parts.path, query, ""))
    published = ""
    try:
        timestamp = parse_iso_datetime(str(row.get("date") or row.get("published") or "")[:48])
        if timestamp.tzinfo:
            timestamp = timestamp.astimezone(_PUBLICATION_ZONE)
        published = timestamp.date().isoformat()
    except (ValueError, OverflowError):
        pass
    return {"title": title, "url": url, "published": published, "kind": "community"}


def published_queries(content: str) -> list[str]:
    """Parse whole token runs, never a valid-looking prefix of an invalid query."""
    text = html.unescape(str(content)[:24000]).replace("“", '"').replace("”", '"')
    text = re.sub(r"<[^>]+>", "\n", text)
    runs: list[list[re.Match[str]]] = []
    previous = 0
    for match in _TOKEN.finditer(text):
        if not runs or text[previous:match.start()].strip():
            runs.append([])
        runs[-1].append(match)
        previous = match.end()
    found = []
    for run in runs:
        if not any(token.group("field") for token in run):
            continue
        parts = []
        for token in run:
            if token.group("field"):
                parts.append(f'{token.group("field").lower()}{token.group("op")}{token.group("value")}')
            else:
                parts.append(token[0])
        query = " ".join(parts)
        if validate_query(query) or not all(token.group("field") in FIELDS for token in run if token.group("field")):
            continue
        if query not in found:
            found.append(query)
    return found[:8]


def query_key(query: str) -> str:
    """Whitespace outside literals is irrelevant; literal contents are preserved."""
    return "".join(match[0] for match in re.finditer(r'"(?:[^"\\]|\\.)*"|\S', query))


def collect_query_sources(rows: Any, *, products: list[str], days: int = 0) -> list[dict[str, Any]]:
    sources = []
    today = datetime.now(_PUBLICATION_ZONE).date()
    for raw in rows[:16] if isinstance(rows, list) else []:
        source = public_source(raw)
        if not source:
            continue
        published = source["published"]
        age = (today - datetime.fromisoformat(published).date()).days if published else None
        if age is not None and age < 0 or days and (age is None or age >= days):
            continue
        content = str(raw.get("summary") or raw.get("snippet") or "")[:3000] + "\n" + str(raw.get("content") or "")[:20000]
        text = f"{source['title']}\n{content}"
        if products and not any(re.search(rf"(?<![a-z0-9]){re.escape(product)}(?![a-z0-9])", text, re.I) for product in products):
            continue
        queries = published_queries(content)
        identifiers = list(dict.fromkeys(match[0].upper() for match in _ID.finditer(text)))
        if not queries or not identifiers:
            continue
        bindings = []
        readable = html.unescape(re.sub(r"<[^>]+>", "\n", content))
        id_matches = list(_ID.finditer(readable))
        for query in queries:
            if len(identifiers) == 1:
                bound = identifiers
            else:
                pieces = []
                for token in _TOKEN.finditer(query):
                    pieces.append(r"\s*".join(re.escape(token.group(key)) for key in ("field", "op", "value"))
                                  if token.group("field") else re.escape(token[0]))
                location = re.search(r"\s*".join(pieces), readable, re.I)
                offset = location.start() if location else -1
                preceding = [match for match in id_matches if 0 <= offset - match.end() < 1500]
                bound = [preceding[-1][0].upper()] if preceding else []
            if bound:
                bindings.append({"query": query, "identifiers": bound})
        if not bindings:
            continue
        if any(item["url"] == source["url"] for item in sources):
            continue
        severity = "critical" if re.search(r"critical|超高危|严重|致命", text, re.I) else (
            "high" if re.search(r"\bhigh\b|高危", text, re.I) else "unknown"
        )
        sources.append({**source, "queries": [row["query"] for row in bindings], "query_bindings": bindings,
                        "identifiers": identifiers, "severity": severity})
        if len(sources) >= 8:
            break
    return sources
