"""Read-only citations for advisories and public product background."""

from __future__ import annotations

import asyncio
import re
from collections.abc import Callable
from datetime import date, datetime, timedelta, timezone
from typing import Any
from urllib.parse import parse_qsl, urlencode, urlsplit

from utils.datetime_compat import parse_iso_datetime
from utils.i18n import StepText, t

# Only cite these exact origins. Do not open search results or follow redirects.
_PUBLISHERS = {
    "registry": {
        "nvd.nist.gov", "www.cve.org", "cve.org", "cveawg.mitre.org", "www.cisa.gov", "www.kb.cert.org",
        "www.cnnvd.org.cn", "www.cnvd.org.cn", "www.cert.org.cn", "cert.europa.eu",
        "www.csa.gov.sg", "www.govcert.gov.hk", "www.cisecurity.org", "www.ipa.go.jp", "krcert.or.kr",
        "www.govcert.bg", "cirt.gy", "www.sk-cert.sk",
    },
    "vendor": {
        "msrc.microsoft.com", "support.microsoft.com", "support.apple.com", "security.googleblog.com",
        "chromereleases.googleblog.com", "access.redhat.com", "ubuntu.com", "www.debian.org",
        "www.mozilla.org", "www.oracle.com", "sec.cloudapps.cisco.com", "security.paloaltonetworks.com",
        "www.apache.org", "httpd.apache.org", "tomcat.apache.org", "logging.apache.org",
        "www.php.net", "www.openssl.org", "openssl-library.org", "nodejs.org", "www.postgresql.org",
        "www.vmware.com", "support.broadcom.com", "www.fortiguard.com", "www.atlassian.com",
        "nginx.org", "www.openssh.com", "kubernetes.io", "www.docker.com", "about.gitlab.com", "www.jenkins.io",
        "wordpress.org", "redis.io", "react.dev", "nextjs.org",
        "trust.kingdee.com", "vip.kingdee.com", "club.kdcloud.com",
    },
    "news": {"www.bleepingcomputer.com", "thehackernews.com", "www.securityweek.com", "www.freebuf.com", "www.secrss.com"},
}
_KINDS = {
    "registry": ("公共机构与数据库", "Agency or database"),
    "vendor": ("厂商与项目", "Vendor or project"),
    "news": ("安全媒体", "Security news"),
    "community": ("公开消息，未经独立核实", "Public message, independently unverified"),
}
_STATUS = {
    "disabled": ("未开启联网，未检索公告", "Web search off · advisories not checked"),
    "unavailable": ("当前模型不支持公告检索", "Advisory search unavailable for this model"),
    "failed": ("公告检索失败，无法判断时效性", "Advisory search failed · freshness unknown"),
    "empty": ("已检索，未找到符合条件的来源", "Search completed · no qualifying sources"),
    "stale": ("已检索，未找到可确认发布日期的近期来源", "Search completed · no verifiably recent sources"),
    "found": ("已检索，找到可供核对的来源", "Search completed · references available"),
    "news_only": ("仅找到媒体报道，尚无一手公告佐证", "News coverage only · no primary advisory found"),
    "inferred": ("已根据公开消息生成 AI 推断候选，适用性待核实", "AI candidates generated from public messages; applicability unverified"),
}
_FAILURES = {
    "timeout": ("公告检索超时", "Advisory search timed out"),
    "auth": ("公告检索未获授权，请检查模型服务权限", "Advisory search denied. Check provider access."),
    "limited": ("公告检索触发限流，请稍后再试", "Advisory search rate limited. Try again later."),
    "format": ("搜索服务返回的格式无法识别", "Unexpected response format from the search service"),
}
_ID = re.compile(
    r"(?i)(?<![a-z0-9])(?:CVE-\d{4}-\d{4,12}|GHSA-[a-z0-9]{4}(?:-[a-z0-9]{4}){2}|"
    r"CNVD-\d{4}-\d{3,12}|CNNVD-\d{6}-\d{3,12}|(?:QVD|XVE)-\d{4}-\d{3,12}|[a-z]{1,12}PSIRT-\d{4}-\d{3,12})(?![a-z0-9])"
)
_SECURITY = re.compile(
    r"漏洞|安全(?:公告|通告|新闻|更新|补丁)|修复公告|在野利用|零日|(?<![a-z0-9])[0零][ -]?day(?![a-z])|vulnerabilit(?:y|ies)|"
    r"security (?:advisories|advisory|bulletin|news|patch|update)|zero[ -]day|(?<![a-z])cve(?![a-z])",
    re.I,
)
_RECENT = re.compile(r"最新|近期|最近|新披露|刚发布|本月|今日|今天|本周|\b(latest|recent\w*|new|today|this week|this month)\b", re.I)
# Limit outgoing terms to public identifiers and common public software names.
# Never send an asset, organization, credentials or the raw task to this extra request.
_PRODUCT = re.compile(
    r"(?<![A-Za-z0-9_.@/-])(?:PHP|Apache(?:[ -]+Tomcat)?|OpenSSL|OpenSSH|Linux|Windows|Microsoft|Oracle|Citrix|Cisco|Chrome|Firefox|"
    r"Ubuntu|Debian|VMware|Fortinet|Android|iOS|macOS|nginx|Tomcat|Redis|MySQL|PostgreSQL|WordPress|Java|Node\.js|"
    r"Kubernetes|Docker|GitLab|Jenkins|Atlassian|React|Next\.js|MongoDB|Xinference|LiteLLM|IIS|ASP\.NET|ThinkPHP|Laravel)"
    r"(?![A-Za-z0-9_.@/-])",
    re.I,
)
_BACKGROUND = re.compile(
    r"背景|新闻|近期动态|最新动态|发布(?:信息|说明|动态)|最新版本|版本更新|\b(?:background|news|recent developments|"
    r"release notes|releases?|latest version|product updates)\b",
    re.I,
)
_RELEASE = re.compile(r"发布(?:信息|说明)|最新版本|版本更新|\b(?:release notes|releases?|latest version)\b", re.I)
_SKIP_WEB = re.compile(
    r"(?:不要|不用|无需|不需要|禁止)(?:再|使用)?(?:联网|搜索公开资料|查找公开资料)|"
    r"\b(?:no web search|do not browse|without (?:web search|public references))\b",
    re.I,
)
_REPORT = re.compile(r"报告|简报|\b(?:report|briefing)\b", re.I)
_BACKGROUND_DECISION_SCHEMA = {
    "type": "object",
    "additionalProperties": False,
    "properties": {"search": {"type": "boolean"}},
    "required": ["search"],
}
_UNSAFE = re.compile(r"[\x00-\x1f\x7f-\x9f\u202a-\u202e\u2066-\u2069\ud800-\udfff]")
_MAX_SOURCES = 5
_PUBLICATION_ZONE = timezone(timedelta(hours=8))


def _source(row: Any) -> dict[str, str] | None:
    if not isinstance(row, dict):
        return None
    raw = row.get("url")
    if isinstance(raw, str):
        raw = raw.split("#", 1)[0]
    if not isinstance(raw, str) or len(raw) > 512 or not re.fullmatch(r"https://[A-Za-z0-9._~%/?=&+-]+(?:#[\w.-]*)?", raw):
        return None
    parts = urlsplit(raw)
    host = parts.netloc.lower()
    kind = next((key for key, hosts in _PUBLISHERS.items() if host in hosts), None)
    if host == "github.com" and re.fullmatch(r"/[\w.-]+/[\w.-]+/security/advisories/GHSA-[a-z0-9-]+", parts.path):
        kind = "vendor"
    if host == "github.com" and re.fullmatch(r"/advisories/GHSA-[a-z0-9-]+", parts.path):
        kind = "registry"
    if host == "fofa.info" and re.fullmatch(r"/[a-z0-9-]+-hotspot/?", parts.path):
        kind = "vendor"
    if not kind or not parts.path.strip("/") or re.search(r"%(?:0[ad]|00|5c)|^//", parts.path, re.I):
        return None
    # Drop tracking / signed query strings. Preserve the CVE record's identifier only.
    url = f"https://{host}{parts.path}"
    article_ids = [(key, value) for key, value in parse_qsl(parts.query)
                   if key.lower() in {"id", "p", "article", "post", "nttid", "bbsid"}
                   and re.fullmatch(r"[A-Za-z0-9_-]{1,100}", value)]
    if article_ids and host not in {"www.cve.org", "cve.org"}:
        url += "?" + urlencode(article_ids)
    if host in {"www.cve.org", "cve.org"} and parts.path.lower() == "/cverecord":
        cve = re.search(r"(?:^|&)id=(CVE-\d{4}-\d{4,12})(?:&|$)", parts.query, re.I)
        if not cve:
            return None
        url += "?id=" + cve[1].upper()
    title = row.get("title")
    if not isinstance(title, str):
        return None
    title = " ".join(_UNSAFE.sub(" ", title[:512]).split())[:180]
    if not title or re.search(r"\b(?:PoC|payload|exploit code)\b|漏洞利用代码|复现教程", title, re.I):
        return None
    published = ""
    value = row.get("date") or row.get("published")
    if isinstance(value, str):
        try:
            timestamp = parse_iso_datetime(value[:48])
            if timestamp.tzinfo is not None:
                timestamp = timestamp.astimezone(_PUBLICATION_ZONE)
            published = timestamp.date().isoformat()
        except (ValueError, OverflowError):
            pass
    return {"title": title, "url": url, "published": published, "kind": kind}


def _sources(rows: Any, topic: str, today: date, days: int) -> tuple[list[dict[str, str]], bool]:
    unique = {}
    outdated = False
    for raw in rows[:32] if isinstance(rows, list) else []:
        item = _source(raw)
        if not item:
            continue
        text = f"{item['title']} {item['url']}"
        if topic and not re.search(rf"(?<![a-z0-9]){re.escape(topic)}(?![a-z0-9])", text, re.I):
            continue
        published = item["published"]
        if published and published > today.isoformat():
            continue
        if days and (not published or (today - date.fromisoformat(published)).days >= days):
            outdated = True
            continue
        if item["url"] not in unique or published > unique[item["url"]]["published"]:
            unique[item["url"]] = item
    ordered = sorted(unique.values(), key=lambda s: s["published"], reverse=True)
    ordered.sort(key=lambda s: s["kind"] == "news")
    return ordered[:_MAX_SOURCES], outdated


def _topic(intent: str) -> str:
    public_id = _ID.search(intent)
    if public_id:
        return public_id[0].upper()
    product = _PRODUCT.search(intent)
    return product[0] if product else ""


def _window(intent: str, today: date | None = None) -> int:
    today = today or datetime.now(_PUBLICATION_ZONE).date()
    period = re.search(r"(?:最近|过去|近|\b(?:last|past))\s*([1-9][0-9]{0,2})\s*(?:天|日|days?\b)", intent, re.I)
    if period:
        return int(period[1])
    if re.search(r"今日|今天|\btoday\b", intent, re.I):
        return 1
    if re.search(r"本周|这周|this week", intent, re.I):
        return today.weekday() + 1
    if re.search(r"本月|这个月|this month", intent, re.I):
        return today.day
    if re.search(r"近七天|过去一周|\b(?:last|past) seven days\b", intent, re.I):
        return 7
    return 30 if _RECENT.search(intent) else 0


def needs_advisories(intent: str) -> bool:
    return bool(_SECURITY.search(intent) or _ID.search(intent))


def requests_recent_advisories(intent: str) -> bool:
    """A publication window applies to public references only."""
    return needs_advisories(intent) and _window(intent) > 0


def requests_vulnerability_assets(intent: str) -> bool:
    """Separate finding exposed assets from reading publication metadata."""
    security = needs_advisories(intent) or bool(re.search(r"php\s*2\s*shell|log4shell|spring4shell", intent, re.I))
    security = security or bool(_PRODUCT.search(intent) and re.search(r"高危|严重|\b(?:critical|high.risk)\b", intent, re.I))
    return security and bool(re.search(
        r"资产|暴露|测绘|排查|查找.*(?:主机|服务器)|\b(?:assets?|expos(?:ed|ure)|inventory|servers?|hosts?)\b", intent, re.I,
    ))


def advisory_only_request(intent: str) -> bool:
    return requests_recent_advisories(intent) and not requests_vulnerability_assets(intent)


async def check_advisories(
    planner: Any, intent: str, enabled: bool | None, *, progress: Callable[[str, str], None] | None = None
) -> dict[str, Any]:
    """One bounded, independent metadata search for security-related requests."""
    if not needs_advisories(intent):
        return {}
    status = _search_permission(planner, enabled)
    if status:
        return {"status": status}
    return await _lookup(planner, intent, progress=progress)


def _search_permission(planner: Any, enabled: bool | None) -> str:
    profile = getattr(planner, "profile", None)
    if enabled is False:
        return "disabled"
    from utils.model_setup import deepseek_search_supported

    if not callable(getattr(planner, "web_search", None)) or not deepseek_search_supported(
        getattr(planner, "name", ""), getattr(profile, "base_url", "")
    ):
        return "unavailable"
    if enabled is None and not profile.search_enabled:
        return "disabled"
    return ""


async def review_public_context(
    router: Any, planner: Any, intent: str, enabled: bool | None, *, progress: Callable[[str, str], None],
    evidence: list[dict[str, str]] | None = None,
    public_topic: str = "",
) -> dict[str, Any]:
    """Look up public references only when the request benefits from them."""
    advisory = needs_advisories(intent)
    explicit_background = bool(_BACKGROUND.search(intent))
    topic = public_topic or _topic(intent)
    optional_background = bool(topic and _REPORT.search(intent))
    if _SKIP_WEB.search(intent):
        enabled = False
    status = _search_permission(planner, enabled)
    if status:
        detail = {
            "disabled": StepText("已跳过：未开启联网搜索。", "Skipped: web search is off."),
            "unavailable": StepText("已跳过：当前规划模型不支持联网搜索。", "Skipped: web search is unavailable for the current planner."),
        }[status]
        progress(t("检索判断", "Web search decision"), detail)
        if advisory:
            return {"status": status}
        return {"status": status, "purpose": "background"} if explicit_background else {}
    if advisory:
        return await _lookup(planner, intent, progress=progress, evidence=evidence, public_topic=public_topic)
    if not topic or not (explicit_background or optional_background):
        detail = StepText(
            "暂无前置公告或背景主题。规划阶段将按需收集公开资料。",
            "No advisory or background topic was identified. Public sources will be consulted as needed during planning.",
        )
        if explicit_background:
            detail = StepText("已跳过：未识别到可检索的公开产品名称。", "Skipped: no recognized public product name was found.")
        progress(t("检索判断", "Web search decision"), detail)
        return {}
    if not explicit_background:
        stage = t("检索判断", "Web search decision")
        progress(stage, StepText("正在判断报告是否需要近期公开资料。", "Checking whether the report needs recent public references."))
        try:
            result = await asyncio.wait_for(router.generate(
                "planner",
                system=(
                    "Decide whether recent public product news or release notes would help the requested report. "
                    "Return search=true only when they add context the user needs. Use false for ordinary inventory, "
                    "exports, counts, or if the user asks to skip public references. Decide on background only."
                ),
                prompt=f"Public product: {topic}\nUser request: {intent}",
                schema=_BACKGROUND_DECISION_SCHEMA,
            ), timeout=8)
            decision = result.structured
            if not isinstance(decision, dict) or type(decision.get("search")) is not bool:
                raise ValueError("Invalid public background decision")
        except Exception:
            progress(stage, StepText("已跳过：未能取得判断，继续生成报告。", "Skipped: decision unavailable. Continuing with the report."))
            return {}
        if not decision["search"]:
            progress(stage, StepText(
                "已跳过：本次报告无需近期公开资料。", "Skipped: this report does not need recent public sources.",
            ))
            return {}
    return await _lookup(planner, intent, background=True, progress=progress)


async def _lookup(
    planner: Any, intent: str, *, background: bool = False, progress: Callable[[str, str], None] | None = None,
    evidence: list[dict[str, str]] | None = None,
    public_topic: str = "",
) -> dict[str, Any]:
    now = datetime.now(timezone.utc)
    today = now.astimezone(_PUBLICATION_ZONE).date()
    topic, days = public_topic or _topic(intent), _window(intent, today)
    if background and not days:
        days = 30
    review = {"checked_at": now.isoformat(timespec="seconds"), "topic": topic, "days": days}
    if background:
        review["purpose"] = "background"
        if _RELEASE.search(intent):
            terms = t("官方版本发布 更新日志", "release notes changelog")
        else:
            terms = t("官方动态 新闻", "official updates news")
        query = f'"{topic}" {terms}'
    else:
        query = f"{topic} security advisory security updates patch news 安全公告 修复补丁".strip()
        if evidence is not None and _RECENT.search(intent) and not _ID.search(intent):
            severity = "critical" if re.search(r"超高危|严重|\bcritical\b", intent, re.I) else "high severity"
            if re.search(r"[\u4e00-\u9fff]", topic):
                query = f"{topic} 最新 漏洞 安全公告 影响版本 修复"
            else:
                query = f"{topic} latest {severity} CVE security advisories {today.strftime('%B %Y')}"
    if days:
        query += f" after:{today - timedelta(days=days)}"
    if progress:
        scope_zh = topic or "通用安全资讯"
        scope_en = topic or "General security news"
        if days:
            scope_zh += f" · 近 {days} 天"
            scope_en += " · Today" if days == 1 else f" · Last {days} days"
        if background:
            stage = t("背景资料检索", "Background research")
            detail = StepText(f"正在查找公开产品资料 · {scope_zh}", f"Looking up public product references · {scope_en}")
        else:
            stage = t("公告检索", "Advisories")
            detail = StepText(f"正在查找公告与新闻 · {scope_zh}", f"Looking up advisories and news · {scope_en}")
        progress(stage, detail)
    try:
        rows = await asyncio.wait_for(planner.web_search(query, count=12, need_content=evidence is not None), timeout=10)
    except asyncio.TimeoutError:
        return {**review, "status": "failed", "reason": "timeout"}
    except Exception as exc:
        # No upstream payloads or credential-bearing exception messages in reports.
        code = getattr(exc, "status_code", None)
        if getattr(exc, "code", None) == "model_response_error":
            reason = "format"
        else:
            reason = "auth" if code in (401, 403) else "limited" if code == 429 else "service"
        return {**review, "status": "failed", "reason": reason}
    if not isinstance(rows, list):
        return {**review, "status": "failed", "reason": "format"}
    sources, outdated = _sources(rows, topic, today, days)
    if evidence is not None:
        # Only bounded excerpts from qualified, dated sources reach the resolver.
        # These excerpts are transient and never written into an AgentRun/report.
        for raw in rows[:32]:
            item = _source(raw)
            if not item:
                continue
            excerpt = " ".join(_UNSAFE.sub(" ", str(raw.get("summary") or raw.get("snippet") or "")
                                                   + " " + str(raw.get("content") or "")[:6000]).split())[:3000]
            title = item["title"]
            if topic and re.search(rf"(?<![a-z0-9]){re.escape(topic)}(?![a-z0-9])", excerpt, re.I):
                item["title"] = f"{topic} · {title}"
            qualified, _ = _sources([item], topic, today, days)
            if qualified and item["kind"] != "news" and not any(row["url"] == item["url"] for row in evidence):
                evidence.append({**qualified[0], "excerpt": excerpt})
            if len(evidence) >= _MAX_SOURCES:
                break
        sources, _ = _sources([*sources, *evidence], topic, today, days)
    if progress:
        progress(
            t("来源筛选", "Source review"),
            StepText(
                f"返回 {len(rows)} 条，按站点、主题与日期筛选并去重，保留 {len(sources)} 条",
                f"Kept {len(sources)} of {len(rows)} after site, topic, date and duplicate checks.",
            ),
        )
    if sources:
        status = "news_only" if all(s["kind"] == "news" for s in sources) else "found"
    else:
        status = "stale" if outdated else "empty"
    return {**review, "status": status, "sources": sources, "returned": len(rows)}


def review_view(review: dict[str, Any], language: str) -> dict[str, Any]:
    """Revalidate saved metadata and localize it when rendering either report edition."""
    en = int(language == "en")
    checked = ""
    today = datetime.now(_PUBLICATION_ZONE).date()
    try:
        timestamp = parse_iso_datetime(str(review.get("checked_at", ""))[:48])
        if timestamp.tzinfo is not None:
            checked = timestamp.astimezone(timezone.utc).isoformat(timespec="seconds")
            today = timestamp.astimezone(_PUBLICATION_ZONE).date()
    except (ValueError, OverflowError):
        pass
    supplied_topic = str(review.get("topic", ""))[:64]
    topic = _topic(supplied_topic) or (supplied_topic if re.fullmatch(r"[\w +.-]{2,64}", supplied_topic) else "")
    days = review.get("days", 0)
    if type(days) is not int or not 0 <= days <= 999:
        days = 0
    status = str(review.get("status", ""))
    sources = []
    if status == "inferred":
        from core.published_queries import public_source

        sources = [source for row in review.get("sources", [])[:5] if (source := public_source(row))]
    if status in ("found", "news_only"):
        sources, outdated = _sources(review.get("sources"), topic, today, days)
        if not sources:
            status = "stale" if outdated else "empty"
        elif all(item["kind"] == "news" for item in sources):
            status = "news_only"
    for item in sources:
        item["kind"] = _KINDS[item["kind"]][en]
    detail = []
    background = review.get("purpose") == "background"
    if checked:
        default_topic = ("公开产品资料", "Public product references") if background else (
            "通用安全资讯，未限定产品", "General security news, no product filter",
        )
        detail.append(topic or default_topic[en])
        if days:
            detail.append((f"近 {days} 天", "Today" if days == 1 else f"Last {days} days")[en])
    overrides = {
        "disabled": ("未开启联网，未检索背景资料", "Web search off · background not checked"),
        "unavailable": ("当前模型不支持背景资料检索", "Background search unavailable for this model"),
        "failed": ("背景资料检索失败，无法判断时效性", "Background search failed · freshness unknown"),
        "news_only": ("仅找到媒体报道，尚无一手来源佐证", "News coverage only · no primary source found"),
    } if background else {}
    label = overrides.get(status, _STATUS.get(status, _STATUS["unavailable"]))
    if status == "failed":
        failure = _FAILURES.get(str(review.get("reason")))
        if failure:
            label = (
                failure[0].replace("公告检索", "背景资料检索"), failure[1].replace("Advisory search", "Background search"),
            ) if background else failure
    note = (
        "公开资料用于解释产品背景，请通过原文核对细节。",
        "Public references describe the product. Check the original pages for details.",
    ) if background else (
        "资产影响待核实，请对照厂商公告检查版本和补丁。",
        "Impact is unverified. Check versions and patches against vendor guidance.",
    )
    detail.append(note[en])
    return {
        "status": label[en],
        "status_code": status,
        "checked_at": checked,
        "sources": sources,
        "note": " · ".join(detail),
    }
