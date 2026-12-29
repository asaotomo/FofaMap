"""Group only visible report rows by exact, explicitly recorded values."""

from __future__ import annotations

from collections import Counter

_EMPTY = {"", "-", "--", "–", "—", "n/a", "none", "null", "unknown", "unidentified", "未知", "未识别", "暂无", "不适用"}
_NON_ORG = {"product", "service", "website"}
_LOWER_ASCII = str.maketrans("ABCDEFGHIJKLMNOPQRSTUVWXYZ", "abcdefghijklmnopqrstuvwxyz")


def _text(value: object) -> str:
    if not isinstance(value, str):
        return ""
    value = value.strip()
    return "" if value.casefold() in _EMPTY else value


def _domain(value: object) -> str:
    """Accept a whole domain value only. Do not extract names from URLs, hosts or text."""
    name = _text(value)
    if not name or len(name) > 254:
        return ""
    labels = name.removesuffix(".").split(".")
    if len(labels) < 2 or labels[-1].isdigit():
        return ""
    for label in labels:
        if len(label) > 63 or label.startswith("-") or label.endswith("-") or not label.replace("-", "").isalnum():
            return ""
    return name.lower() if name.isascii() else name.translate(_LOWER_ASCII)


def _group(name: str, kind: str, entity: int | None = None) -> dict:
    # Index buckets during the single pass over the table, then emit them in insertion order.
    return {"name": name, "kind": kind, "entity": entity, "domains": {}}


def _bucket(group: dict, name: str, basis: str, related: list[int]) -> dict:
    buckets = group["domains"]
    key = (name, basis)
    if key not in buckets:
        buckets[key] = {"name": name, "rows": [], "related": related.copy(), "basis": basis}
    return buckets[key]


def build_groups(entities: list[dict], assets: list[dict], fields: list[str]) -> list[dict]:
    """Return row references, preserving source entity indices and the displayed table's row numbers.

    A matching field explains a grouping only. Neither an organization field nor a domain proves ownership.
    """
    groups: dict[int, dict] = {}
    by_org: dict[str, list[int]] = {}
    by_domain: dict[str, list[int]] = {}
    for index, entity in enumerate(entities):
        if not isinstance(entity, dict) or not (name := _text(entity.get("name"))):
            continue
        kind = _text(entity.get("entity_type")) or "other"
        groups[index] = _group(name, kind, index)
        if kind.casefold() not in _NON_ORG:
            by_org.setdefault(name, []).append(index)
        domains = entity.get("domains")
        if isinstance(domains, list):
            for domain in dict.fromkeys(map(_domain, domains)):
                if domain:
                    by_domain.setdefault(domain, []).append(index)

    show_org, show_domain = "org" in fields, "domain" in fields
    if not groups and (not show_org or not any(_text(asset.get("org")) for asset in assets)):
        return []
    recorded: dict[str, dict] = {}
    special: dict[str, dict] = {}
    for row, asset in enumerate(assets, 1):
        org = _text(asset.get("org")) if show_org else ""
        domain = _domain(asset.get("domain")) if show_domain else ""
        matches = by_org.get(org, [])
        related = by_domain.get(domain, [])
        if not groups and org:
            if org not in recorded:
                recorded[org] = _group(org, "recorded")
            group, basis = recorded[org], "org"
        elif len(matches) == 1 and (not related or matches[0] in related):
            group, basis = groups[matches[0]], "org"
        elif not matches and len(related) == 1:
            group, basis = groups[related[0]], "domain"
        else:
            if matches and related and set(matches).isdisjoint(related):
                basis = "conflict"
            elif matches or related:
                basis = "shared"
            else:
                basis = "unmatched"
            if basis not in special:
                special[basis] = _group("", basis)
            group = special[basis]
        _bucket(group, domain, basis, related)["rows"].append(row)

    # Keep the cited relationship even when no table row can be assigned to this entity.
    for domain, related in by_domain.items():
        for index in related:
            group = groups[index]
            if (domain, "org") not in group["domains"]:
                _bucket(group, domain, "shared" if len(related) > 1 else "domain", related)

    result = [*groups.values(), *recorded.values(), *special.values()]
    for group in result:
        group["domains"] = list(group["domains"].values())
    return result


def assess_groups(groups: list[dict], fields: list[str], org_values: list[object]) -> dict:
    """Explain a finished map without moving rows or exposing the underlying organization values."""
    orgs = [_text(value) for value in org_values] if "org" in fields else []
    by_name: dict[str, set[int]] = {}
    has_domain_reference = any(node["related"] for group in groups if group["name"] for node in group["domains"])
    for group in groups:
        if group["entity"] is not None and group["kind"].casefold() not in _NON_ORG:
            by_name.setdefault(group["name"], set()).add(group["entity"])

    # A pending row can involve both the name and the domain side of a conflict.
    # Count each affected entity once, but keep the row only in its original bucket.
    reviews: Counter[int] = Counter()
    pending_domains = set()
    usable_domain = False
    missing_by_bucket = []
    totals = []
    for group in groups:
        total = 0
        for node in group["domains"]:
            rows = node["rows"]
            total += len(rows)
            if node["name"] and rows:
                usable_domain = True
            if group["name"]:
                continue
            if group["kind"] == "unmatched":
                comparable_domain = node["name"] and has_domain_reference
                missing_by_bucket.append(
                    0 if comparable_domain else sum(not by_name or not orgs or not orgs[row - 1] for row in rows)
                )
                continue
            if node["name"] and rows:
                pending_domains.add(node["name"])
            related = set(node["related"])
            for row in rows:
                names = by_name.get(orgs[row - 1]) if orgs else None
                reviews.update(related | names if names else related)
        totals.append(total)

    usable_org = any(orgs)
    statuses = []
    for group, total in zip(groups, totals, strict=True):
        review_count = reviews[group["entity"]]
        comparable_org = usable_org and group["kind"].casefold() not in _NON_ORG
        comparable_domain = usable_domain and any(node["name"] for node in group["domains"])
        if not group["name"]:
            state = "unassigned"
        elif total:
            state = "linked"
        elif review_count:
            state = "review"
        elif comparable_org or comparable_domain:
            state = "no_match"
        else:
            state = "insufficient"
        statuses.append({"state": state, "review_count": review_count})
        if not group["name"] and group["kind"] == "unmatched":
            statuses[-1]["missing_by_bucket"] = missing_by_bucket
    return {
        "statuses": statuses, "totals": totals, "missing": sum(missing_by_bucket), "pending_domains": pending_domains,
        "usable_org": usable_org, "usable_domain": usable_domain,
    }
