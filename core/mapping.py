"""Offline asset-mapping methodology helpers: bounded discovery plans and exposure triage.

These functions never call FOFA, a model or the network. They turn a user's seed,
scope and objective into a small, validated query plan, and summarize an already
returned FOFA sample without claiming that observed exposure is a confirmed
vulnerability.
"""

from __future__ import annotations

import csv
import ipaddress
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any
from urllib.parse import urlsplit

from core.membership import membership_for
from core.query_validation import validate_query as _validate_query
from core.rules import FofaRule, match_vulnerability_rules, rule_query_for_tier, search_rules

PLAN_VERSION = "2026-12-26"
TRIAGE_MAX_ROWS = 200
PREVIEW_CAPS = {"quick": 10, "standard": 25, "deep": 50}
_DEFAULT_FIELDS = ["host", "ip", "port", "protocol", "title", "domain", "status_code", "server", "country", "org", "asn"]
_DOMAIN_RE = re.compile(r"^(?=.{1,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}$", re.I)
_ASN_RE = re.compile(r"^(?:AS|ASN)?\s*(\d{1,10})$", re.I)
_ICON_RE = re.compile(r"^-?\d{1,20}$")


def _pick(language: str, zh: str, en: str) -> str:
    return en if language == "en" else zh


def _norm_language(language: str | None) -> str:
    return "en" if (language or "").strip().lower().startswith("en") else "zh"


def _quote(value: str) -> str:
    return '"' + value.replace("\\", "\\\\").replace('"', '\\"') + '"'


def _clean_text(value: str, *, max_len: int = 256) -> str:
    text = " ".join(str(value or "").strip().split())
    if not text or len(text) > max_len or any(ord(ch) < 32 for ch in text):
        raise ValueError("value is empty, too long, or contains control characters")
    return text


SCENARIO_ALIASES = {
    "quick": "quick",
    "quick_lookup": "quick",
    "lookup": "quick",
    "快速": "quick",
    "快速查询": "quick",
    "red": "red_external",
    "red_team": "red_external",
    "red_external": "red_external",
    "红队": "red_external",
    "红队侦察": "red_external",
    "攻击面": "red_external",
    "外部攻击面": "red_external",
    "blue": "blue_inventory",
    "blue_team": "blue_inventory",
    "blue_inventory": "blue_inventory",
    "蓝队": "blue_inventory",
    "资产盘点": "blue_inventory",
    "资产基线": "blue_inventory",
    "incident": "incident_scope",
    "incident_response": "incident_scope",
    "incident_scope": "incident_scope",
    "应急": "incident_scope",
    "应急排查": "incident_scope",
    "事件范围": "incident_scope",
    "vulnerability": "vulnerability_exposure",
    "vuln": "vulnerability_exposure",
    "vulnerability_exposure": "vulnerability_exposure",
    "漏洞": "vulnerability_exposure",
    "漏洞排查": "vulnerability_exposure",
    "高危漏洞": "vulnerability_exposure",
}

SCENARIOS: dict[str, dict[str, Any]] = {
    "quick": {
        "zh": {
            "name": "快速查询",
            "objective": "用最小成本验证一个种子是否有可观测资产，先看样本与匹配总量，不展开全量。",
            "focus": ["先跑种子查询并阅读 total", "只取少量字段做人工/模型判断", "不足时再升级到红队或蓝队场景"],
            "deliverables": ["样本行", "匹配总量", "下一步是否扩面的建议"],
        },
        "en": {
            "name": "Quick lookup",
            "objective": "Validate whether a seed has observable assets with minimal cost; read the sample and matched population before expanding.",
            "focus": ["Run the seed query and read total", "Take only a small field set for judgement", "Escalate to a red or blue scenario only if needed"],
            "deliverables": ["Sample rows", "Matched population", "Whether and how to expand"],
        },
    },
    "red_external": {
        "zh": {
            "name": "红队：外部攻击面发现",
            "objective": "在授权范围内尽量完整地发现外部可达资产、影子资产和高价值入口，为后续人工验证提供候选。",
            "focus": ["域名、证书、IP、ASN、组织、favicon/fid 多线索扩面", "远程访问、管理后台、CI/CD、API 文档、数据库/缓存、云存储、边界与 IoT 设备", "关注 dev/staging/test/uat/old/vpn 等影子资产命名线索", "同一证书/相同指纹/相同组织的横向扩展只作关联候选"],
            "deliverables": ["按根域/端口/协议聚类的外部资产候选", "高价值入口优先清单与证据字段", "缺口与下一轮查询建议"],
        },
        "en": {
            "name": "Red team: external attack-surface discovery",
            "objective": "Within the authorized scope, discover externally reachable assets, shadow assets and high-value entry points as candidates for later manual validation.",
            "focus": ["Expand through domains, certificates, IPs, ASNs, organizations, favicon/fid", "Remote access, admin consoles, CI/CD, API docs, databases/caches, cloud storage, edge and IoT devices", "Watch dev/staging/test/uat/old/vpn naming for shadow assets", "Shared certificates, fingerprints or organizations are association candidates, not proof of ownership"],
            "deliverables": ["External asset candidates grouped by root domain/port/protocol", "Prioritized high-value entry list with evidence fields", "Gaps and next-query suggestions"],
        },
    },
    "blue_inventory": {
        "zh": {
            "name": "蓝队：资产盘点与暴露面基线",
            "objective": "形成可复核的资产基线，识别未知资产、暴露入口和归属/状态缺口，支撑持续监测与收敛。",
            "focus": ["先建立当前目录快照再与 CMDB/CMDB 提取核对", "补齐 host、IP、端口、协议、标题、证书/备案、组织等归属字段", "区分 FOFA 更新时间与内部核验时间", "对高价值暴露做责任人确认、补丁/访问控制与收敛跟踪"],
            "deliverables": ["当前快照与字段质量说明", "未知/疑似影子资产候选", "暴露面优先清单与持续监测建议"],
        },
        "en": {
            "name": "Blue team: inventory and exposure baseline",
            "objective": "Build a reviewable asset baseline, find unknown or shadow assets and attribution/state gaps, then support continuous monitoring and reduction.",
            "focus": ["Snapshot the current catalogue before reconciling with CMDB extracts", "Enrich ownership fields such as host, IP, port, protocol, title, certificate/ICP and org", "Keep FOFA update time separate from internal verification time", "Track owner confirmation, patches/access controls and exposure reduction for high-value entries"],
            "deliverables": ["Current snapshot and field-quality notes", "Unknown or suspected shadow-asset candidates", "Prioritized exposure list and monitoring suggestions"],
        },
    },
    "incident_scope": {
        "zh": {
            "name": "应急：事件影响面与同源线索",
            "objective": "围绕已知指标或疑似失陷资产，快速找出同证书、同组织、同指纹等相关候选，为事件范围判断提供线索。",
            "focus": ["从已确认指标出发做最小范围查询", "证书、favicon/fid、CNAME、ASN/组织、ICP 等横向关联仅作为同源候选", "不要把 FOFA 更新时间和历史命中当作入侵时间或失陷证明", "对候选先交叉印证，再决定是否授权主动验证"],
            "deliverables": ["同源候选清单及证据字段", "建议的人工验证顺序", "范围假设与未覆盖缺口"],
        },
        "en": {
            "name": "Incident response: scope and related infrastructure",
            "objective": "Starting from known indicators or suspected compromised assets, find certificate/org/fingerprint-related candidates to support incident scoping.",
            "focus": ["Start from confirmed indicators and query the smallest useful scope", "Certificate, favicon/fid, CNAME, ASN/org and ICP links are association candidates only", "Do not treat FOFA update times or historical hits as compromise time/proof", "Corroborate candidates before requesting authorized active validation"],
            "deliverables": ["Related candidates with evidence fields", "Suggested manual validation order", "Scope assumptions and uncovered gaps"],
        },
    },
    "vulnerability_exposure": {
        "zh": {
            "name": "漏洞暴露面排查",
            "objective": "把官方/本地高危漏洞规则转成受范围约束的暴露面查询，优先找出可能的受影响版本或产品暴露，不执行利用。",
            "focus": ["先用 fofa_rules 或 fofa_mapping_plan 的规则种子取得准确查询", "用 severity/CVE/版本范围筛选高风险候选", "版本、标题、banner 仅说明暴露面，不等于漏洞可利用", "修复版本与官方公告要单独核对"],
            "deliverables": ["受影响候选与版本证据", "环境/地域/端口分布", "仍需人工或授权扫描验证项"],
        },
        "en": {
            "name": "Vulnerability exposure scoping",
            "objective": "Turn an official or local high-risk rule into a scoped exposure query for potentially affected versions or products, without exploitation.",
            "focus": ["Get the exact query first via fofa_rules or a rule seed in fofa_mapping_plan", "Use severity/CVE/version range to focus on high-risk candidates", "Version, title and banner only show exposure, not exploitability", "Check fixed versions and official advisories separately"],
            "deliverables": ["Potentially affected candidates with version evidence", "Environment/region/port distribution", "Items still needing manual or authorized scan validation"],
        },
    },
}

SEED_TYPE_ALIASES = {
    "auto": "auto", "domain": "domain", "域名": "domain", "root_domain": "domain", "根域": "domain",
    "ip": "ip", "ipv4": "ip", "ipv6": "ip", "主机": "ip", "地址": "ip",
    "cidr": "cidr", "subnet": "cidr", "网段": "cidr", "网段/子网": "cidr",
    "asn": "asn", "as": "asn", "自治域": "asn",
    "org": "org", "organization": "org", "organisation": "org", "company": "org", "企业": "org", "组织": "org", "单位": "org",
    "cert": "cert", "certificate": "cert", "证书": "cert",
    "icon_hash": "icon_hash", "icon": "icon_hash", "favicon": "icon_hash", "favicon_hash": "icon_hash", "图标": "icon_hash", "图标哈希": "icon_hash",
    "url": "url", "网址": "url", "网站": "url",
    "rule": "rule", "product": "rule", "vulnerability": "rule", "vuln": "rule", "产品": "rule", "规则": "rule", "漏洞规则": "rule",
}

DEPTH_ALIASES = {"quick": "quick", "brief": "quick", "快": "quick", "快速": "quick", "轻量": "quick", "standard": "standard", "normal": "standard", "标准": "standard", "balanced": "standard", "deep": "deep", "full": "deep", "深": "deep", "深入": "deep", "全面": "deep"}


def _norm_choice(value: str, aliases: dict[str, str], name: str) -> str:
    key = (value or "").strip().lower()
    if key in aliases:
        return aliases[key]
    raise ValueError(f"Unknown {name}: {value!r}. Allowed: {', '.join(sorted(set(aliases.values())))}")


def _exact_rule(keyword: str, *, vulnerability_only: bool = False) -> FofaRule | None:
    needle = keyword.strip().lower()
    if not needle:
        return None
    matches = match_vulnerability_rules(keyword, limit=10) if vulnerability_only else search_rules(keyword, limit=30)
    exact = [rule for rule in matches if needle in {rule.name.lower(), *rule.aliases, *(cve.lower() for cve in rule.cve)}]
    if exact:
        return exact[0]
    if vulnerability_only and len(matches) == 1:
        return matches[0]
    return None


def _normalize_rule(seed: str) -> dict[str, Any]:
    rule = _exact_rule(seed)
    if rule is None:
        rule = _exact_rule(seed, vulnerability_only=True)
    if rule is None:
        raise ValueError(
            "不能唯一匹配本地规则。请先用 fofa_rules(keyword=...) 查到准确名称，再把返回的 query 作为查询或传入更精确的名称/CVE。"
        )
    return rule


def _normalize_seed(seed: str, seed_type: str) -> tuple[str, str, dict[str, Any]]:
    raw = " ".join(str(seed or "").strip().split())
    if not raw:
        raise ValueError("seed is required; omit only to read a scenario playbook")
    st = _norm_choice(seed_type or "auto", SEED_TYPE_ALIASES, "seed_type")
    prefix_map = {"org:": "org", "cert:": "cert", "icon:": "icon_hash", "asn:": "asn", "domain:": "domain"}
    if st == "auto":
        lower = raw.lower()
        for prefix, kind in prefix_map.items():
            if lower.startswith(prefix):
                return _normalize_seed(raw[len(prefix):], kind)
        if _DOMAIN_RE.match(raw) and "/" not in raw:
            return _normalize_seed(raw, "domain")
        try:
            return _normalize_seed(raw, "cidr" if "/" in raw else "ip")
        except ValueError:
            pass
        if raw.lower().startswith("http://") or raw.lower().startswith("https://"):
            return _normalize_seed(raw, "url")
        asn = _ASN_RE.match(raw)
        if asn and raw.lower().startswith(("as", "asn")):
            return _normalize_seed(str(asn.group(1)), "asn")
        rule = _exact_rule(raw)
        if rule is not None:
            return "rule", rule.name, {"rule": rule}
        raise ValueError(
            "无法自动识别 seed_type。请显式传入 domain/ip/cidr/asn/org/cert/icon_hash/url/rule；组织、证书等自由文本必须显式指定类型。"
        )
    if st == "url":
        parsed = urlsplit(raw if "://" in raw else "http://" + raw)
        host = parsed.hostname or ""
        try:
            ipaddress.ip_address(host)
            return _normalize_seed(host, "ip")
        except ValueError:
            pass
        if not _DOMAIN_RE.match(host):
            raise ValueError("URL does not contain a valid hostname")
        return "domain", host.lower(), {}
    if st == "domain":
        domain = raw.lower().strip(".")
        if not _DOMAIN_RE.match(domain):
            raise ValueError("invalid domain name")
        try:
            domain = domain.encode("idna").decode("ascii")
        except UnicodeError as exc:
            raise ValueError("invalid internationalized domain name") from exc
        return "domain", domain, {}
    if st == "ip":
        try:
            return "ip", str(ipaddress.ip_address(raw)), {}
        except ValueError as exc:
            raise ValueError("invalid IP address") from exc
    if st == "cidr":
        network = ipaddress.ip_network(raw, strict=False)
        return "cidr", str(network), {}
    if st == "asn":
        match = _ASN_RE.match(raw)
        if not match:
            raise ValueError("invalid ASN; use digits or AS<digits>")
        return "asn", match.group(1), {}
    if st == "icon_hash":
        if not _ICON_RE.match(raw):
            raise ValueError("invalid icon hash; expected signed/unsigned integer")
        return "icon_hash", raw, {}
    if st in {"org", "cert"}:
        return st, _clean_text(raw), {}
    if st == "rule":
        rule = _normalize_rule(raw)
        return "rule", rule.name, {"rule": rule}
    raise ValueError("unsupported seed_type")


def _base_queries(kind: str, value: str, rule: FofaRule | None, depth: str, *, rule_query: str = "", rule_fallback: bool = False) -> list[dict[str, str]]:
    if kind == "domain":
        items = [
            {"query": f'domain="{value}"', "stage": "discover", "purpose": "根域基础盘点（先看总量、端口与暴露入口）", "strategy": "recall"},
        ]
        if depth in {"standard", "deep"}:
            items.append({"query": f'cert.domain="{_quote_escape(value)}"', "stage": "expand", "purpose": "证书中的根域，发现跨根域/同证资产候选", "strategy": "balanced"})
        if depth == "deep":
            items.append({"query": f'cert="{_quote_escape(value)}"', "stage": "expand", "purpose": "证书全文包含该域名的资产（召回优先，注意同证/CDN噪声）", "strategy": "recall"})
        return items
    if kind in {"ip", "cidr"}:
        return [{"query": f'ip="{value}"', "stage": "discover", "purpose": "按 IP/网段盘点服务、端口和协议", "strategy": "precision"}]
    if kind == "asn":
        return [{"query": f'asn="{value}"', "stage": "discover", "purpose": "按 ASN 盘点网络出口与托管资产（共享云需排除）", "strategy": "balanced"}]
    if kind == "org":
        items = [{"query": f'org={_quote(value)}', "stage": "discover", "purpose": "按 ASN 组织名盘点（可能包含共享云/托管噪声）", "strategy": "balanced"}]
        if depth in {"standard", "deep"}:
            items.append({"query": f'cert.subject.org={_quote(value)}', "stage": "expand", "purpose": "按证书持有者组织交叉印证企业资产", "strategy": "balanced"})
        return items
    if kind == "cert":
        items = [{"query": f'cert={_quote(value)}', "stage": "discover", "purpose": "证书内容全文匹配，发现同证资产候选", "strategy": "recall"}]
        if depth in {"standard", "deep"} and _DOMAIN_RE.match(value.strip(".")):
            items.append({"query": f'cert.subject.cn={_quote(value.strip("."))}', "stage": "expand", "purpose": "证书 CN 精确匹配", "strategy": "balanced"})
        return items
    if kind == "icon_hash":
        return [{"query": f'icon_hash="{value}"', "stage": "discover", "purpose": "按网站图标指纹发现同源应用/面板候选", "strategy": "precision"}]
    if kind == "rule" and rule is not None:
        purpose = (
            f"本地高危漏洞规则：{rule.name}（暴露面，不代表已确认漏洞）"
            if rule.kind == "vulnerability"
            else f"本地产品规则：{rule.name}（{rule.category}，APP 指纹）"
        )
        if rule_fallback:
            purpose += "；当前会员等级不支持 product.version 精确版本过滤，使用通用暴露面回退查询（需进一步核对版本）"
        return [{"query": rule_query or rule.query, "stage": "discover", "purpose": purpose, "strategy": "precision"}]
    raise ValueError("unsupported seed combination")


def _quote_escape(value: str) -> str:
    return value.replace("\\", "\\\\").replace('"', '\\"')


def _apply_scope(query: str, scope_query: str) -> str:
    return f"({query}) && ({scope_query})" if scope_query else query


def _pivot_templates(kind: str, language: str) -> list[dict[str, str]]:
    items = [
        ("org", 'org="{value}"', "ASN 组织线索；共享云/托管噪声较多，需与证书/标题交叉印证"),
        ("asn", 'asn="{value}"', "同一 ASN 的出口资产；不能直接等同于同一单位"),
        ("fid", 'fid="{value}"', "FOFA 聚合站点指纹，适合找同模板应用"),
        ("icon_hash", 'icon_hash="{value}"', "相同网站图标的应用/面板候选，可能共享 CDN 或模板"),
        ("cname_domain", 'cname_domain="{value}"', _pick(language, "CNAME 指向可能反映客户或托管关系，不能证明域名或服务归属。", "A CNAME may reflect a customer or hosting relationship. It does not establish ownership.")),
        ("icp", 'icp="{value}"', "ICP 备案号，可关联同一备案主体的站点（需核对主体）"),
    ]
    if kind in {"domain", "cert"}:
        items.insert(0, ("cert.subject.cn", 'cert.subject.cn="{value}"', "证书 CN，可发现跨根域证书复用候选"))
    return [{"from_field": field, "query_template": template, "why": why} for field, template, why in items]


def _optional_enrichment(kind: str, membership: Any, language: str) -> list[dict[str, Any]]:
    if membership is None:
        return [{
            "tool": "fofa_account",
            "when": _pick(language, "先确认账号等级、Host/Stats API 权限与额度", "Check account tier, Host/Stats API and quota first"),
            "optional": True,
        }]
    items: list[dict[str, Any]] = []
    if membership.stats_api:
        items.append({
            "tool": "fofa_stats",
            "when": _pick(language, "需要快速看端口/协议/服务/地域/组织等 Top5 分布时；每次调用间隔至少 5 秒", "For top-5 distributions of port/protocol/server/country/org; wait at least 5 seconds between calls"),
            "suggested_fields": ["port", "protocol", "server", "country", "org"],
            "note": _pick(language, "统计是官网公布的 Top5，不是完整资产清单，product 不可聚合", "Official top-5 buckets, not a complete inventory; product is not aggregatable"),
        })
    else:
        items.append({
            "tool": "fofa_stats",
            "when": _pick(language, "当前账号无 Stats API，不要调用；改用 fofa_search 取小样本后在本地按字段分组", "Stats API unavailable for this membership; use a small fofa_search sample and group locally instead"),
            "available": False,
        })
    if membership.host_api:
        items.append({
            "tool": "fofa_host_profile",
            "when": _pick(language, "对单个观测到的 IP 或 FQDN 做主机聚合画像（对根域先观测到具体 host/IP 再调用）", "Profile one observed IP or FQDN (call on an observed host/IP, not a bare root domain)"),
            "suggested_args": {"host": "<observed IP or FQDN>", "detail": True},
            "note": _pick(language, "Host 聚合每秒最多 1 次；主机画像仍是观测汇总", "At most one Host request per second; still an observation summary"),
        })
    else:
        items.append({
            "tool": "fofa_host_profile",
            "when": _pick(language, "当前账号无 Host API，不要调用；改用 fofa_search 的 ip= / host= 查询", "Host API unavailable for this membership; use fofa_search with ip= / host= instead"),
            "available": False,
        })
    if kind == "rule":
        items.append({"tool": "fofa_rules", "when": _pick(language, "需确认规则版本/别名/其他相似产品时，按名称或 CVE 精准查询", "Use for exact rule version/alias/similar-product lookup")})
    return items


def build_mapping_plan(
    seed: str = "",
    *,
    seed_type: str = "auto",
    scenario: str = "quick",
    depth: str = "standard",
    scope_query: str = "",
    vip_level: int | None = None,
    language: str = "",
) -> dict[str, Any]:
    """Return a quota-free, validated, source-aware mapping plan; never performs discovery."""
    lang = _norm_language(language)
    scenario_key = _norm_choice(scenario or "quick", SCENARIO_ALIASES, "scenario")
    depth_key = _norm_choice(depth or "standard", DEPTH_ALIASES, "depth")
    scene = SCENARIOS[scenario_key][lang]
    scope = " ".join(str(scope_query or "").strip().split())
    if scope:
        errors = _validate_query(scope)
        if errors:
            raise ValueError("invalid scope_query: " + "; ".join(errors))
    membership = membership_for(vip_level) if vip_level is not None else None
    capabilities = None
    if membership is not None:
        capabilities = {
            "vip_level": membership.vip_level,
            "field_tier": membership.field_tier,
            "host_api": membership.host_api,
            "stats_api": membership.stats_api,
            "requests_per_second": membership.requests_per_second,
        }
    result: dict[str, Any] = {
        "quota_spent": 0,
        "network_called": False,
        "plan_version": PLAN_VERSION,
        "scenario": {"key": scenario_key, **scene},
        "depth": depth_key,
        "preview_record_cap": PREVIEW_CAPS[depth_key],
        "suggested_fields": _DEFAULT_FIELDS,
        "capabilities": capabilities,
        "scope_query": scope or None,
        "stages": [],
        "optional_enrichment": [],
        "pivot_templates": [],
        "guardrails": [
            _pick(lang, "只做被动索引查询；不执行漏洞利用，不进行未授权主动扫描或连接验证。", "Passive index queries only; no exploitation or unauthorized active scanning/connection validation."),
            _pick(lang, "total 是匹配总量，不是已收集或已确认资产；样本、统计 Top5 和分页上限都不能当作完整清单。", "total is the matched population, not collected/confirmed assets; samples, top-5 stats and page caps are not a complete inventory."),
            _pick(lang, "host、IP、标题、证书、ICP、favicon/fid 只能作为关联或归属线索，需交叉印证；不得仅凭指纹确认归属或漏洞。", "host/IP/title/certificate/ICP/favicon/fid are association clues only; corroborate before ownership or vulnerability claims."),
            _pick(lang, "after/before 是 FOFA 更新时间，不是首次发现时间或入侵时间。", "after/before filter FOFA update time, not first-seen or compromise time."),
            _pick(lang, "遵守用户声明的范围与条数上限；FOFA 计费、字段和接口权限以 fofa_account 为准。", "Respect the user's scope and record caps; confirm billing, fields and API access with fofa_account."),
            _pick(lang, "不要把全部原始行或整库规则塞进模型上下文；逐阶段取小样本，必要时用 fofa_export 落盘。", "Do not dump all rows or the whole rule library into model context; work stage by stage and use fofa_export for large sets."),
        ],
        "warnings": [],
        "stop_conditions": [
            _pick(lang, "鉴权、额度、语法或限流错误：停止扩展并如实汇报，不把错误当空结果。", "Auth/quota/syntax/rate-limit errors: stop expanding and report them; never treat an error as an empty result."),
            _pick(lang, "样本已足够支持当前判断时即停止扩面，不为了“全面”无限消耗额度。", "Stop when the sample is sufficient for the decision; do not burn quota chasing an illusion of completeness."),
            _pick(lang, "任何主动验证或漏洞扫描必须另有明确授权范围、方案和审批，不在本计划内执行。", "Any active validation or vulnerability scan needs a separately authorized scope, plan and approval; not executed by this plan."),
        ],
    }
    if not str(seed or "").strip():
        result.update({
            "seed": None,
            "role": "scenario_playbook_only",
            "next_step": _pick(lang, "传入 seed 与 seed_type 可生成具体查询计划；例如 seed='example.com', seed_type='domain'。", "Pass seed and seed_type to generate a concrete query plan, e.g. seed='example.com', seed_type='domain'."),
        })
        result["guardrails"] = result["guardrails"]
        return result
    kind, value, extra = _normalize_seed(seed, seed_type or "auto")
    rule = extra.get("rule")
    seed_info: dict[str, Any] = {"type": kind, "value": value}
    rule_query = ""
    rule_fallback = False
    if rule is not None:
        rule_query, rule_fallback = rule_query_for_tier(rule, vip_level)
        seed_info["rule"] = {
            "name": rule.name,
            "category": rule.category,
            "kind": rule.kind,
            "cve": list(rule.cve),
            "severity": rule.severity or None,
            "verified": rule.verified,
            "verified_at": rule.verified_at or None,
            "min_tier": rule.min_tier or None,
            "fallback_used": rule_fallback,
        }
        if rule_fallback:
            result["warnings"].append(_pick(
                lang,
                f"当前会员等级不足以执行 {rule.min_tier} 级查询；已改用通用暴露面回退查询，不代表受影响版本清单。需要精确版本枚举请确认 fofa_account 等级或升级会员后用 fofa_rules 查看精确 query。",
                f"Current membership is below the required {rule.min_tier} tier; a broad exposure fallback was used and is not an affected-version inventory. Confirm fofa_account tier or use the precise query from fofa_rules on a qualifying plan.",
            ))
            seed_info["rule"]["fallback_query"] = rule.fallback_query
    result["seed"] = seed_info
    base = _base_queries(kind, value, rule, depth_key, rule_query=rule_query, rule_fallback=rule_fallback)
    stages: list[dict[str, Any]] = []
    for index, item in enumerate(base, start=1):
        query = _apply_scope(item["query"], scope)
        errors = _validate_query(query)
        if errors:
            raise ValueError("generated query failed local validation: " + "; ".join(errors))
        stages.append({
            "order": index,
            "id": item["stage"],
            "title": _pick(lang, "发现种子资产" if item["stage"] == "discover" else "交叉线索扩面", "Discover seed assets" if item["stage"] == "discover" else "Expand through correlated clues"),
            "goal": item["purpose"],
            "tool": "fofa_search",
            "query": query,
            "strategy": item["strategy"],
            "suggested_fields": _DEFAULT_FIELDS,
            "preview_record_cap": PREVIEW_CAPS[depth_key],
            "suggested_args": {"size": min(100, PREVIEW_CAPS[depth_key]), "max_records": PREVIEW_CAPS[depth_key], "max_pages": 1},
            "check_after": _pick(lang, "先读 total、样本行与 usage；确认没有语法/权限错误后再决定是否扩面", "Read total, sample rows and usage; decide on expansion only after checking for syntax/permission errors"),
        })
    result["stages"] = stages
    result["optional_enrichment"] = _optional_enrichment(kind, membership, lang)
    result["pivot_templates"] = _pivot_templates(kind, lang)
    if scenario_key == "red_external":
        result["prioritization_hints"] = [
            _pick(lang, "先看远程访问/VPN/远程桌面、管理后台、CI/CD、API 文档、数据库/缓存、对象存储和边界设备等入口。", "Prioritize remote access/VPN/RDP, admin consoles, CI/CD, API docs, databases/caches, object storage and edge devices."),
            _pick(lang, "将 dev/test/staging/uat/old/vpn 等命名和证书/备案/组织不一致项标记为影子资产候选并人工核对。", "Flag dev/test/staging/uat/old/vpn naming and cert/ICP/org mismatches as shadow-asset candidates for manual review."),
            _pick(lang, "高价值目标只代表暴露面；后续主动验证须另行取得授权并走扫描审批。", "High-value targets are exposure candidates only; later active validation needs separate authorization and scan approval."),
        ]
    elif scenario_key == "blue_inventory":
        result["monitoring_hints"] = [
            _pick(lang, "将本轮验证过的查询与条数保存为基线；定时映射前用 fofa_schedule_list 检查 worker 心跳，再创建/更新任务。", "Save validated queries and caps as the baseline; before scheduling, check worker heartbeat with fofa_schedule_list, then create/update tasks."),
            _pick(lang, "将内部 CMDB 导出交给 fofa_inventory_quality 查重复、责任人和时效问题，不要把 FOFA 更新时间当内部核验日期。", "Use fofa_inventory_quality on CMDB extracts for duplicates/owner/freshness; keep FOFA update time separate from internal verification dates."),
            _pick(lang, "变更跟踪优先看新增主机/端口/高价值入口，而非只看总量变化。", "Track new hosts/ports/high-value entries, not just population changes."),
        ]
    elif scenario_key == "incident_scope":
        result["incident_hints"] = [
            _pick(lang, "以已确认指标为锚点，先窄后宽；同证书/同图标/同组织只是同源候选。", "Anchor on confirmed indicators; start narrow then widen. Same cert/icon/org are only related candidates."),
            _pick(lang, "FOFA 历史与更新时间不能证明首次出现或失陷时间；结合日志、EDR、时间线和人工确认。", "FOFA history/update time cannot prove first-seen or compromise time; use logs, EDR, timeline and manual confirmation."),
        ]
    elif scenario_key == "vulnerability_exposure":
        result["vulnerability_hints"] = [
            _pick(lang, "优先核对受影响/修复版本和官方公告；版本指纹、标题或报错只能说明暴露面，不能确认可利用。", "Check affected/fixed versions and the official advisory; version/title/errors show exposure only, not exploitability."),
            _pick(lang, "修复后复测同一查询的快照变化，可辅助验证收敛，但仍需人工或授权扫描确认。", "Re-running the same query after remediation can show exposure changes, but closure still needs manual or authorized validation."),
        ]
    return result


# ---------------------------------------------------------------------------
# Surface triage: deterministic, compact, evidence-linked signals
# ---------------------------------------------------------------------------

_SIGNAL_DEFS: tuple[dict[str, Any], ...] = (
    {
        "id": "remote_access", "zh": "远程访问 / VPN / 远程桌面", "en": "Remote access / VPN / remote desktop",
        "ports": {22, 23, 3389, 5900, 5901, 2222, 1194},
        "patterns": [r"\bvpn\b", r"anyconnect", r"globalprotect", r"openvpn", r"fortinet", r"fortigate", r"pulse\s*secure", r"citrix", r"remote desktop", r"远程桌面", r"jumpserver", r"堡垒机", r"webvpn", r"ssl vpn", r"guacamole", r"rd web"],
        "why_zh": "外部可达的远程入口是红队高价值目标，也是蓝队收敛暴露面的重点；需核实访问控制、MFA、补丁与授权。",
        "why_en": "Externally reachable remote entry points are high-value red-team targets and blue-team exposure priorities; validate access control, MFA, patches and authorization.",
    },
    {
        "id": "admin_console", "zh": "管理后台 / 管理控制台", "en": "Admin consoles / management panels",
        "ports": set(),
        "patterns": [r"admin(?:istration)?\b", r"管理后台", r"后台管理", r"管理控制台", r"管理平台", r"安全管理", r"dashboard", r"控制台", r"console", r"jenkins", r"gitlab", r"portainer", r"rancher", r"kibana", r"grafana", r"zabbix", r"nacos", r"xxl-job", r"\bdruid\b", r"phpmyadmin", r"webmin", r"cpanel", r"rundeck", r"argocd"],
        "why_zh": "管理面暴露可直接导致配置泄露或未授权操作；高价值但需结合认证、访问控制和授权范围核实。",
        "why_en": "Exposed management planes can lead to configuration disclosure or unauthorized operations; validate authentication, access control and authorization.",
    },
    {
        "id": "dev_cicd", "zh": "开发 / CI/CD / 镜像与制品库", "en": "Dev / CI-CD / registry and artifact services",
        "ports": set(),
        "patterns": [r"jenkins", r"gitlab", r"gitea", r"\bgogs\b", r"nexus", r"sonarqube", r"harbor", r"\bdrone\b", r"argocd", r"teamcity", r"bamboo", r"ci/cd", r"持续集成", r"制品库", r"artifact"],
        "why_zh": "CI/CD、SCM 与制品库往往持有凭据或部署能力，是供应链攻击高价值目标；先确认外网暴露与认证边界。",
        "why_en": "CI/CD, SCM and artifact services often hold credentials or deployment capability; confirm external exposure and authentication boundaries.",
    },
    {
        "id": "database_cache", "zh": "数据库 / 缓存 / 消息服务", "en": "Databases / caches / messaging services",
        "ports": {3306, 5432, 6379, 27017, 9200, 9300, 11211, 1433, 1521, 5984, 9042, 2181, 5672, 15672, 8500, 2379, 2380, 8529, 7001},
        "patterns": [r"\bredis\b", r"mongodb", r"elasticsearch", r"\bmysql\b", r"postgresql", r"mariadb", r"\boracle\b", r"memcached", r"couchdb", r"cassandra", r"clickhouse", r"neo4j", r"rabbitmq", r"kafka", r"zookeeper"],
        "why_zh": "数据与缓存服务如果外部可达，可能造成数据泄露或横向移动；指纹/横幅不证明弱口令或未授权，需进一步核实。",
        "why_en": "Externally reachable data/cache services can expose data or enable lateral movement; a banner does not prove weak auth or unauthorized access.",
    },
    {
        "id": "api_docs", "zh": "API 文档 / 调试 / 指标端点", "en": "API docs / debug / metrics endpoints",
        "ports": set(),
        "patterns": [r"swagger", r"openapi", r"api documentation", r"api docs", r"graphql", r"springdoc", r"actuator", r"/v2/api-docs", r"/v3/api-docs", r"redoc", r"postman", r"metrics", r"debug"],
        "why_zh": "API 文档、调试和指标端点可能泄露接口、内部主机或配置；是否敏感取决于认证与数据，不要直接认定为漏洞。",
        "why_en": "API docs, debug and metrics endpoints may reveal interfaces, internal hosts or configuration; sensitivity depends on auth and data, not automatically a vulnerability.",
    },
    {
        "id": "cloud_storage", "zh": "对象存储 / 云存储 / 文件服务", "en": "Object storage / cloud storage / file services",
        "ports": {445, 2049},
        "patterns": [r"minio", r"\bs3\b", r"object storage", r"对象存储", r"bucket", r"\boss\b", r"ceph", r"webdav", r"\bnfs\b", r"\bsmb\b", r"nextcloud", r"owncloud"],
        "why_zh": "存储与文件服务可能承载备份、制品或敏感数据；需确认是否公网可达、是否匿名可读写及归属。",
        "why_en": "Storage/file services may hold backups, artifacts or sensitive data; validate public reachability, anonymous read/write and ownership.",
    },
    {
        "id": "mail_collab", "zh": "邮件 / 协作 / 工单系统", "en": "Mail / collaboration / ticketing systems",
        "ports": {25, 110, 143, 465, 587, 993, 995},
        "patterns": [r"outlook web", r"\bowa\b", r"exchange", r"webmail", r"邮箱", r"邮件系统", r"roundcube", r"zimbra", r"confluence", r"\bjira\b", r"mattermost", r"rocket\.chat", r"sharepoint"],
        "why_zh": "邮件与协作系统承载身份和内部信息，是钓鱼与凭证窃取目标；需核实版本、认证与暴露必要性。",
        "why_en": "Mail/collaboration systems carry identity and internal information and are credential-phishing targets; validate version, authentication and exposure necessity.",
    },
    {
        "id": "network_iot", "zh": "网络边界 / IoT / 摄像头 / 打印与存储设备", "en": "Network edge / IoT / cameras / printers and storage devices",
        "ports": {23, 161, 554, 631, 9100},
        "patterns": [r"\brouter\b", r"\bswitch\b", r"firewall", r"防火墙", r"路由器", r"交换机", r"mikrotik", r"fortigate", r"palo alto", r"huawei", r"hikvision", r"dahua", r"camera", r"摄像头", r"webcam", r"printer", r"打印机", r"\bups\b", r"\bnas\b", r"synology", r"qnap", r"embedded", r"web管理"],
        "why_zh": "边界与 IoT 设备固件更新慢、默认口令/管理面问题常见；暴露面值得优先确认，但不要直接推断存在漏洞。",
        "why_en": "Edge/IoT devices are often slow to patch and may expose management/default issues; prioritize exposure confirmation without inferring a vulnerability.",
    },
    {
        "id": "default_or_noise", "zh": "默认页 / 错误页 / 通用中间件提示（低置信线索）", "en": "Default/error pages and generic middleware hints (low confidence)",
        "ports": set(),
        "patterns": [r"welcome to nginx", r"iis windows server", r"iis\d", r"index of /", r"test page", r"default web site", r"403 forbidden", r"404 not found", r"bad gateway", r"it works", r"apache2 ubuntu default page", r"tomcat"],
        "why_zh": "默认页/错误页/通用 Server 头只能作为技术栈或基线线索，置信度低，不代表资产重要或存在漏洞。",
        "why_en": "Default/error pages and generic Server headers are low-confidence technology or baseline hints, not proof of asset importance or vulnerability.",
    },
)

_NOISE_PATTERN = re.compile(r"welcome to nginx|iis windows server|iis\d|index of /|test page|default web site|403 forbidden|404 not found|bad gateway|it works|apache2 ubuntu default page", re.I)


def _clip(value: Any, limit: int = 140) -> str:
    text = " ".join(str(value if value is not None else "").split())
    text = "".join(ch if ch.isprintable() else " " for ch in text)
    return text[:limit] + ("…" if len(text) > limit else "")


def _row_endpoint(row: dict[str, Any]) -> str:
    raw_host = _clip(row.get("host") or row.get("domain") or row.get("ip") or "?", 140)
    port = str(row.get("port") or "").strip()
    proto = str(row.get("protocol") or "").strip()
    if "://" in raw_host:
        try:
            parsed = urlsplit(raw_host)
            hostname = parsed.hostname or raw_host
            shown_port = str(parsed.port) if parsed.port else port
            return f"{parsed.scheme}://{hostname}{':' + shown_port if shown_port else ''}"
        except ValueError:
            return raw_host
    prefix = f"{proto}://" if proto and proto in {"http", "https", "ftp", "ssh", "rdp", "smb", "ldap", "smtp", "imap", "pop3", "redis", "mongodb"} else ""
    return f"{prefix}{raw_host}{':' + port if port and ':' not in raw_host else ''}"


def _row_text(row: dict[str, Any]) -> str:
    parts: list[str] = []
    for key in ("title", "server", "header", "banner", "product", "app", "body", "protocol", "host", "domain"):
        value = row.get(key)
        if value is None:
            continue
        text = str(value)
        parts.append(text[:3000])
    return " ".join(parts).lower()


def _pivot_candidates(rows: list[dict[str, Any]], language: str) -> list[dict[str, str]]:
    found: dict[str, dict[str, str]] = {}
    field_patterns = {
        "org": (lambda v: bool(v and len(v) <= 160 and not re.search(r'[\r\n\x00"]', v)), lambda v: f'org={_quote(v)}', "org"),
        "asn": (lambda v: bool(re.fullmatch(r"\d{1,10}", v or "")), lambda v: f'asn="{v}"', "asn"),
        "icon_hash": (lambda v: bool(re.fullmatch(r"-?\d{1,20}", v or "")), lambda v: f'icon_hash="{v}"', "icon_hash"),
        "fid": (lambda v: bool(v and len(v) <= 120 and not re.search(r'[\r\n\x00"\\]', v)), lambda v: f'fid={_quote(v)}', "fid"),
        "cname_domain": (lambda v: bool(_DOMAIN_RE.match(v or "")), lambda v: f'cname_domain={_quote(v)}', "cname_domain"),
        "icp": (lambda v: bool(v and len(v) <= 120 and not re.search(r'[\r\n\x00"\\]', v)), lambda v: f'icp={_quote(v)}', "icp"),
    }
    cautions = {
        "org": _pick(language, "网络组织可能是运营商、IDC 或云服务商，不能据此认定资产归属，不建议单独据此扩面。", "The network organization may be an ISP, data center or cloud provider. Ownership is unverified. Do not expand scope on this evidence alone."),
        "cname_domain": _pick(language, "CNAME 可能反映客户或托管关系，不能证明归属。", "A CNAME may reflect hosting or customer relationships, not ownership."),
    }
    for row in rows:
        for field, (ok, build, _label) in field_patterns.items():
            value = str(row.get(field) or "").strip()
            if not value or not ok(value):
                continue
            query = build(value)
            if _validate_query(query) or query in found:
                continue
            found[query] = {
                "from_field": field,
                "value": value[:120],
                "query": query,
                "why": cautions.get(field) or _pick(language, "从已观测行提取的关联线索；先验证语法再查询，结果仅作同源候选。", "Association clue extracted from an observed row; validate syntax and treat results as related candidates only."),
            }
            if field in {"org", "asn", "cname_domain"}:
                found[query]["ownership_confidence"] = "low"
                found[query]["ownership_basis"] = "network_association_only"
                found[query]["scope_recommendation"] = "do_not_expand"
            if len(found) >= 6:
                return list(found.values())
    return list(found.values())


TRIAGE_ARTIFACT_MAX_ROWS = 1_000_000
TRIAGE_ARTIFACT_MAX_BYTES = 512 * 1024 * 1024
_TRIAGE_ARTIFACT_SUFFIXES = {".jsonl", ".csv"}


def _artifact_rows(path: Path):
    """Yield JSON objects from a FofaMap JSONL/CSV export without loading the file in memory."""
    suffix = path.suffix.lower()
    if suffix == ".jsonl":
        with path.open("r", encoding="utf-8") as handle:
            for line_number, line in enumerate(handle, start=1):
                if not line.strip():
                    continue
                try:
                    row = json.loads(line)
                except json.JSONDecodeError as exc:
                    raise ValueError(f"invalid JSONL at line {line_number}") from exc
                if not isinstance(row, dict):
                    raise ValueError(f"JSONL line {line_number} is not an object")
                yield row
    elif suffix == ".csv":
        with path.open("r", encoding="utf-8-sig", newline="") as handle:
            for row in csv.DictReader(handle):
                if isinstance(row, dict):
                    yield row
    else:
        raise ValueError("only FofaMap JSONL or CSV export artifacts can be triaged; export with format=jsonl/csv")


def _pivot_candidates_for_rows(rows: list[dict[str, Any]], language: str) -> list[dict[str, str]]:
    return _pivot_candidates(rows, language)


def _scan_surface(
    records: Any,
    *,
    total: int | None,
    perspective: str,
    language: str,
    max_rows: int,
    source_mode: str,
) -> dict[str, Any]:
    lang = _norm_language(language)
    persp = (perspective or "both").strip().lower()
    if persp not in {"both", "red", "blue"}:
        raise ValueError("perspective must be both, red or blue")
    if total is not None and (not isinstance(total, int) or isinstance(total, bool) or total < 0):
        raise ValueError("total must be a non-negative integer or null")
    compiled = [(definition, re.compile("|".join(definition["patterns"]), re.I)) for definition in _SIGNAL_DEFS]
    endpoints: set[int] = set()
    ports: Counter[str] = Counter()
    protocols: Counter[str] = Counter()
    servers: Counter[str] = Counter()
    status_codes: Counter[str] = Counter()
    countries: Counter[str] = Counter()
    signal_counts: Counter[str] = Counter()
    signal_examples: dict[str, list[dict[str, Any]]] = {definition["id"]: [] for definition in _SIGNAL_DEFS}
    flagged_endpoints: set[int] = set()
    pivots: dict[str, dict[str, str]] = {}
    certificate_rows = 0
    subject_examples: dict[str, str] = {}
    present_fields: set[str] = set()
    row_count = 0
    for row in records:
        if not isinstance(row, dict):
            raise ValueError("each row must be an object of FOFA field values")
        row_count += 1
        if max_rows and row_count > max_rows:
            raise ValueError(f"artifact exceeds the {max_rows}-record triage limit; split the export or raise a narrower query")
        endpoint = _row_endpoint(row)
        endpoint_hash = hash(endpoint)
        endpoints.add(endpoint_hash)
        for counter, key in ((ports, "port"), (protocols, "protocol"), (servers, "server"), (status_codes, "status_code"), (countries, "country")):
            value = str(row.get(key) or "").strip()
            if value:
                counter[value[:80]] += 1
                present_fields.add(key)
        # Count all observations independently of the bounded candidate list.
        subject = row.get("cert.subject.org")
        if isinstance(subject, str) and subject.strip():
            certificate_rows += 1
            if len(subject_examples) < 3:
                label = _clip(" ".join(subject.split()), 120)
                subject_examples.setdefault(label.casefold(), label)
        for key in ("title", "org", "asn"):
            if row.get(key):
                present_fields.add(key)
        text = _row_text(row)
        port = None
        try:
            port = int(str(row.get("port") or "").strip())
        except ValueError:
            pass
        for definition, regex in compiled:
            hit = regex.search(text)
            port_hit = bool(definition["ports"] and port in definition["ports"])
            if not hit and not port_hit:
                continue
            signal_counts[definition["id"]] += 1
            flagged_endpoints.add(endpoint_hash)
            if len(signal_examples[definition["id"]]) < 3:
                evidence: list[str] = []
                if hit:
                    evidence.append(_pick(lang, f"文本命中：{_clip(hit.group(0), 60)}", f"text match: {_clip(hit.group(0), 60)}"))
                if port_hit and port is not None:
                    evidence.append(_pick(lang, f"端口：{port}", f"port: {port}"))
                title = _clip(row.get("title"))
                if title:
                    evidence.append(_pick(lang, f"title={title}", f"title={title}"))
                signal_examples[definition["id"]].append({"endpoint": endpoint, "evidence": evidence[:4]})
        if len(pivots) < 6:
            for candidate in _pivot_candidates_for_rows([row], lang):
                pivots.setdefault(candidate["query"], candidate)
                if len(pivots) >= 6:
                    break
    if row_count == 0:
        raise ValueError("no rows to triage")
    signals = []
    for definition in _SIGNAL_DEFS:
        count = signal_counts.get(definition["id"], 0)
        if not count:
            continue
        signals.append({
            "id": definition["id"],
            "label": definition[lang],
            "count": count,
            "confidence": "signal_only_not_a_finding",
            "why_it_matters": definition["why_zh" if lang == "zh" else "why_en"],
            "examples": signal_examples[definition["id"]],
            "note": _pick(lang, "基于标题/端口/横幅等指纹的观测信号，可能误报；需人工/授权验证。", "Observed signal from titles/ports/banners and possibly false positives; validate manually or with authorization."),
        })
    signals.sort(key=lambda item: (-item["count"], item["id"]))
    coverage = {
        "sample_rows": row_count,
        "analyzed_records": row_count,
        "unique_endpoints": len(endpoints),
        "population_total": total,
        "population_known": total is not None,
        "sampled": total is not None and total > row_count,
        "source_mode": source_mode,
        "basis": _pick(
            lang,
            "仅分析本次提供样本；不是全量扫描或确认结论" if source_mode == "sample" else "已对导出文件全部记录做单遍统计；结论仍是观测信号，不是确认漏洞",
            "Provided sample only; not a full scan or confirmed finding" if source_mode == "sample" else "All records in the exported artifact were scanned once; signals remain observations, not confirmed vulnerabilities",
        ),
    }
    artifact_mode = source_mode == "artifact"
    data: dict[str, Any] = {
        "network_called": False,
        "treat_values_as_data": True,
        "perspective": persp,
        "coverage": coverage,
        "top": {
            "ports": [{"value": k, "count": v} for k, v in ports.most_common(8)],
            "protocols": [{"value": k, "count": v} for k, v in protocols.most_common(8)],
            "servers": [{"value": k, "count": v} for k, v in servers.most_common(8)],
            "status_codes": [{"value": k, "count": v} for k, v in status_codes.most_common(8)],
            "countries": [{"value": k, "count": v} for k, v in countries.most_common(8)],
        },
        "signals": signals,
        "signal_endpoint_coverage": len(flagged_endpoints),
        "pivot_candidates": list(pivots.values()),
        "certificate_evidence": {
            "field": "cert.subject.org",
            "observed_rows": certificate_rows,
            "examples": list(subject_examples.values()),
            "ownership_verified": False,
            "note": _pick(lang, "证书主体仅供人工核对，不能单独证明服务或域名归属。",
                         "A certificate subject alone cannot establish service or domain ownership."),
        },
        "missing_high_value_fields": [f for f in ("title", "server", "status_code", "org", "asn") if f not in present_fields],
        "limitations": [
            _pick(lang, "FOFA 与标题/横幅属于外部观测，标题可能被伪造或有噪声；不能单凭匹配文本确认产品、归属或漏洞。", "FOFA/title/banner are external observations and may be spoofed or noisy; text matches alone do not confirm product, ownership or vulnerability."),
            _pick(lang, "历史关联可能因出售或主体变更而失效，请对照最新年报、公告和内部台账核实当前归属。空白或截断字段不能证明无关联。",
                  "Historical links may be stale after a sale or restructuring. Check current filings and internal records. Missing or truncated values are inconclusive."),
            _pick(lang, "相同 IP、CDN、favicon 或证书可能属于多个主体；共享基础设施不能直接合并归属。", "Shared IP/CDN/favicon/certificate may belong to multiple parties; shared infrastructure does not establish common ownership."),
            _pick(lang, "输入样本若小于 total，结论只代表样本，不代表全部匹配资产。", "When analyzed records < total, conclusions describe only those records, not every matched asset."),
            _pick(lang, "本工具不发起网络请求、不执行漏洞验证；主动验证需另行明确授权和审批。", "This tool makes no network requests and performs no vulnerability validation; active validation needs separate authorization and approval."),
        ],
        "recommended_next_steps": [
            _pick(lang, "先核实高价值信号的归属、暴露入口是否必要和认证/访问控制状态，再决定是否收敛或进一步验证。", "Validate ownership, exposure necessity and authentication/access control for high-value signals before reduction or further validation."),
            _pick(lang, "对 pivot_candidates 逐条用 fofa_validate_query 校验并受控查询；不要把关联候选直接当同源失陷。", "Validate pivot_candidates with fofa_validate_query and query them with caps; do not treat related candidates as confirmed compromise."),
            _pick(lang, "若样本覆盖不足，补充缺失字段或提高条数/时间范围后再研判，并记录 coverage/usage。", "If coverage is insufficient, add missing fields or raise caps/time window, then reassess with coverage/usage recorded."),
        ],
    }
    if artifact_mode:
        data["complete_review_hint"] = _pick(
            lang,
            "已覆盖导出文件中的全部记录；为了控制上下文，这里只返回聚合、Top 值和少量证据示例。完整原始行保留在 artifact.path，可按需筛选/读取。",
            "All records in the exported artifact are covered; to keep context bounded only aggregates, top values and a few evidence examples are returned. Full raw rows remain at artifact.path for on-demand reading.",
        )
    else:
        data["complete_review_hint"] = _pick(
            lang,
            "当前仅研判传入样本。若需要覆盖全部匹配结果，先用 fofa_export(format=jsonl/csv) 导出完整结果，再把返回的 job_id（或 artifact_path）传给 fofa_surface_triage 分析整份文件；fofa_job_status 也会给出 artifact_path。",
            "This reviews only the supplied sample. For complete coverage, export the full result with fofa_export(format=jsonl/csv), then pass its job_id (or artifact_path) to fofa_surface_triage; fofa_job_status also exposes artifact_path.",
        )
    if persp in {"both", "red"}:
        data["red_team_use"] = [
            _pick(lang, "优先人工审阅 remote_access、admin_console、dev_cicd、api_docs、cloud_storage 与 network_iot 信号。", "Manually review remote_access, admin_console, dev_cicd, api_docs, cloud_storage and network_iot signals first."),
            _pick(lang, "把高置信候选按授权流程交给后续验证；不要根据本输出直接尝试登录、利用或扫描。", "Pass high-confidence candidates to an authorized validation workflow; do not attempt login, exploitation or scanning from this output."),
        ]
    if persp in {"both", "blue"}:
        data["blue_team_use"] = [
            _pick(lang, "将高价值暴露候选与 CMDB/责任人核对，区分应公开业务与影子/过期资产，跟踪收敛与复测。", "Reconcile high-value exposure candidates with CMDB/owners, separate intended services from shadow/stale assets, and track reduction/retest."),
            _pick(lang, "用缺失字段和样本覆盖说明数据质量，不以一次抽样代表完整资产台账。", "Use missing fields and sample coverage as data-quality notes; one sample is not a complete asset register."),
        ]
    return data


def triage_surface(
    rows: list[dict[str, Any]],
    *,
    total: int | None = None,
    perspective: str = "both",
    language: str = "",
) -> dict[str, Any]:
    """Summarize up to 200 inline FOFA sample rows into compact, evidence-linked exposure signals."""
    if not isinstance(rows, list) or not rows:
        raise ValueError("rows must be a non-empty sample of already returned FOFA records")
    if len(rows) > TRIAGE_MAX_ROWS:
        raise ValueError(f"rows is limited to {TRIAGE_MAX_ROWS} per inline triage call; use fofa_export + job_id/artifact_path for full results")
    if any(not isinstance(row, dict) for row in rows):
        raise ValueError("each row must be an object of FOFA field values")
    return _scan_surface(rows, total=total, perspective=perspective, language=language, max_rows=TRIAGE_MAX_ROWS, source_mode="sample")


def triage_artifact(
    artifact_path: str | Path,
    *,
    total: int | None = None,
    perspective: str = "both",
    language: str = "",
) -> dict[str, Any]:
    """Stream and triage every record in a FofaMap JSONL/CSV export artifact."""
    path = Path(artifact_path).expanduser()
    if not path.exists() or not path.is_file():
        raise ValueError("artifact path is not a readable regular file")
    size = path.stat().st_size
    if size > TRIAGE_ARTIFACT_MAX_BYTES:
        raise ValueError("artifact is too large for triage (512 MiB limit); split the export")
    if path.suffix.lower() not in _TRIAGE_ARTIFACT_SUFFIXES:
        raise ValueError("only FofaMap JSONL or CSV export artifacts can be triaged; export with format=jsonl/csv")
    data = _scan_surface(
        _artifact_rows(path), total=total, perspective=perspective, language=language,
        max_rows=TRIAGE_ARTIFACT_MAX_ROWS, source_mode="artifact",
    )
    data["artifact"] = {
        "path": str(path.resolve()),
        "format": path.suffix.lower().lstrip("."),
        "bytes": size,
        "records_analyzed": data["coverage"]["sample_rows"],
        "full_rows_preserved": True,
    }
    return data


def mapping_schema_version() -> dict[str, str]:
    return {"plan_version": PLAN_VERSION, "triage_max_rows": str(TRIAGE_MAX_ROWS), "artifact_max_rows": str(TRIAGE_ARTIFACT_MAX_ROWS)}
