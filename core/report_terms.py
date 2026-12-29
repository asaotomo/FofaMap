"""Bilingual report labels for known codes. Keep external text and unrecognized codes literal."""

from __future__ import annotations

from collections.abc import Iterable
from urllib.parse import urlsplit

_FIELDS = {
    "host": ("主机", "Host"),
    "ip": ("IP", "IP"),
    "port": ("端口", "Port"),
    "protocol": ("协议", "Protocol"),
    "base_protocol": ("传输协议", "Transport protocol"),
    "status_code": ("状态码", "Status code"),
    "title": ("标题", "Title"),
    "country": ("国家", "Country"),
    "country_name": ("国家或地区名称", "Country or region name"),
    "city": ("城市", "City"),
    "region": ("地区", "Region"),
    "longitude": ("经度", "Longitude"),
    "latitude": ("纬度", "Latitude"),
    "domain": ("域名", "Domain"),
    "link": ("链接", "Link"),
    "cname": ("CNAME", "CNAME"),
    "cname_domain": ("CNAME 域名", "CNAME domain"),
    "alive_status": ("存活检测", "Liveness"),
    "alive_checked_at": ("检测时间", "Checked at"),
    "alive_error": ("检测错误", "Check error"),
    "lastupdatetime": ("更新时间", "Updated"),
    "product": ("产品", "Product"),
    "product.version": ("产品版本", "Product version"),
    "product_category": ("产品类别", "Product category"),
    "server": ("服务器", "Server"),
    "org": ("组织", "Organization"),
    "icp": ("备案", "ICP filing"),
    "as": ("ASN", "ASN"),
    "asn": ("ASN", "ASN"),
    "os": ("操作系统", "OS"),
    "asset_type": ("资产类型", "Asset type"),
    "fid": ("特征 ID", "FID"),
    "fidv2": ("特征 ID v2", "FIDv2"),
    "header_hash": ("响应头哈希", "Header hash"),
    "banner_hash": ("横幅哈希", "Banner hash"),
    "banner_fid": ("横幅特征 ID", "Banner FID"),
    "icon_hash": ("图标哈希", "Icon hash"),
    "jarm": ("JARM", "JARM"),
    "tls.ja3s": ("TLS JA3S", "TLS JA3S"),
    "tls.version": ("TLS 版本", "TLS version"),
    "cert": ("证书", "Certificate"),
    "cert.issuer.org": ("证书颁发机构", "Certificate issuer organization"),
    "cert.issuer.cn": ("证书颁发者通用名", "Issuer common name"),
    "cert.subject.org": ("证书主体组织", "Certificate subject organization"),
    "cert.subject.cn": ("证书主体通用名", "Subject common name"),
    "cert.sn": ("证书序列号", "Certificate serial number"),
    "cert.not_before": ("证书生效时间", "Certificate valid from"),
    "cert.not_after": ("证书到期时间", "Certificate valid until"),
    "cert.domain": ("证书域名", "Certificate domain"),
    "cert.is_valid": ("证书是否有效", "Valid certificate"),
    "cert.is_match": ("证书域名是否匹配", "Certificate domain matches"),
    "cert.is_equal": ("证书颁发者与主体是否相同", "Certificate issuer matches subject"),
    "evidence": ("证据", "Evidence"),
}
_TASKS = {
    "planner": ("任务规划", "Planning"),
    "entity_resolver": ("主体识别", "Entity resolution"),
    "constraints": ("约束提取", "Constraint extraction"),
    "field_selection": ("字段选择", "Field selection"),
    "query_repair": ("语句修正", "Query correction"),
    "reflector": ("动态反思", "Reflection"),
    "summarizer": ("生成总结", "Summary"),
}
_SITE_STATUS = {
    "corroborated": ("交叉印证", "Corroborated"),
    "observed": ("已观测", "Observed"),
    "candidate": ("待验证", "Unverified"),
}
_SITE_CONFIDENCE = {"high": ("高", "High"), "medium": ("中", "Medium"), "low": ("低", "Low")}
_SITE_EVIDENCE = {
    "entity_resolution": ("主体识别线索", "Entity resolution"),
    "name_in_title": ("标题包含名称", "Name in title"),
    "icp_observed": ("有备案记录", "ICP filing observed"),
    "certificate_observed": ("有证书记录", "Certificate observed"),
    "fofa_precision": ("FOFA 精准策略", "FOFA precision strategy"),
    "fofa_balanced": ("FOFA 均衡策略", "FOFA balanced strategy"),
    "fofa_hypothesis": ("FOFA 假设策略", "FOFA hypothesis strategy"),
    "fofa_recall": ("FOFA 召回策略", "FOFA recall strategy"),
}


def _label(table: dict[str, tuple[str, str]], value: object, lang: str) -> str:
    key = "" if value is None else str(value)
    return table[key][lang == "en"] if key in table else key


def field_label(value: object, lang: str) -> str:
    return _label(_FIELDS, value, lang)


def route_task(value: object, lang: str) -> str:
    return _label(_TASKS, value, lang)


def site_status(value: object, lang: str) -> str:
    return _label(_SITE_STATUS, value, lang)


def site_confidence(value: object, lang: str) -> str:
    return _label(_SITE_CONFIDENCE, value, lang)


def site_evidence(values: Iterable[str], lang: str) -> str:
    return (" · " if lang == "en" else "、").join(_label(_SITE_EVIDENCE, item, lang) for item in values)


def site_evidence_summary(context: dict, item, lang: str) -> str:
    """Show source verification only for the site explicitly linked in this run."""
    domain = item.domain.lower().rstrip(".")
    verified = False
    domains = context.get("domains")
    if context.get("status") == "verified" and isinstance(domains, list) and domain in domains:
        for source in context.get("sources") or []:
            if not isinstance(source, dict) or not source.get("source_url"):
                continue
            try:
                url = urlsplit(str(source.get("url") or ""))
            except ValueError:
                continue
            if (url.scheme in {"http", "https"} and url.username is None
                    and (url.hostname or "").rstrip(".").removeprefix("www.") == domain):
                verified = True
                break
    evidence = site_evidence(item.evidence, lang)
    if not verified:
        return evidence
    label = "Official source verified" if lang == "en" else "官网来源已核验"
    return (" · " if lang == "en" else "、").join(filter(None, (label, evidence)))


def attribution_note(run, lang: str) -> str:
    """Describe recorded evidence without changing the grades or inferring missing values."""
    en = lang == "en"
    if not run.organization_names or not any(item.status == "observed" for item in run.website_candidates):
        return ""
    note = ("Observed means a candidate domain was found. Verifying a website source does not establish service ownership."
            if en else "“已观测”表示查到了候选域名。核验官网来源只能确认网站出处，不能确认每项服务的归属。")
    if run.asset_confidence and len(run.asset_confidence) == len(run.assets) and set(run.asset_confidence) == {"hypothesis"}:
        count = len(run.assets)
        note += (f" Records with unverified service ownership: {count}."
                 if en else f" 当前展示的 {count} 条服务归属均待验证。")
    if run.assets and not run.assets_truncated:
        absent = [key for key in ("icp", "cert.subject.cn") if not any(key in row for row in run.assets)]
        if absent:
            note += (" The records omit " + ", ".join(absent) + ". Missing fields are not negative evidence."
                     if en else " 本次记录未包含 " + "、".join(absent) + "，缺列不代表没有备案或证书。")
    return note
