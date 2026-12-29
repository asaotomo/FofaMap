"""Render the inventory already present in an HTML report. No lookups or inferred ownership."""

from __future__ import annotations

import html
import json
from collections import Counter
from pathlib import Path
from typing import TYPE_CHECKING

from core.report_graph_data import assess_groups, build_groups
from core.report_labels import english_count

if TYPE_CHECKING:
    from core.agent import AgentRun

_ASSETS = Path(__file__).with_name("assets")
_STATES = {
    "linked": ("已关联", "Linked"),
    "insufficient": ("关联依据不足", "Insufficient evidence"),
    "no_match": ("未匹配记录", "No match"),
    "review": ("待人工复核", "Review needed"),
}
_LABELS = {
    "primary": ("查询主体", "Primary"),
    "organization": ("组织", "Organization"),
    "subsidiary": ("子公司", "Subsidiary"),
    "branch": ("分支机构", "Branch"),
    "affiliate": ("关联机构", "Affiliate"),
    "product": ("产品", "Product"),
    "service": ("服务", "Service"),
    "website": ("网站", "Website"),
    "other": ("其他实体", "Other entity"),
    "recorded": ("表内组织", "Recorded organization"),
    "shared": ("共享线索", "Shared evidence"),
    "conflict": ("字段冲突", "Conflicting fields"),
    "unmatched": ("未匹配", "Unmatched"),
}


def entity_label(kind: str, lang: str) -> str:
    return _LABELS.get(kind, _LABELS["other"])[lang == "en"]


def _merge_domains(buckets: list[dict]) -> list[dict]:
    """One domain node per group, retaining both organization and domain match counts."""
    nodes = {}
    for item in buckets:
        key = item["name"]
        node = nodes.setdefault(key, {"name": key, "related": item["related"], "rows": [], "counts": {}})
        node["counts"][item["basis"]] = len(item["rows"])
        node["rows"].extend(item["rows"])
    for node in nodes.values():
        node["rows"].sort()
    return sorted(nodes.values(), key=lambda item: -len(item["rows"]))


def graph_section(run: AgentRun, fields: list[str], lang: str) -> str:
    entities = (run.public_research.get("entities") or [])[:80]
    groups = build_groups(entities, run.assets, fields)
    if not groups:
        return ""
    for group in groups:
        group["domains"] = _merge_domains(group["domains"])
        group["label"] = entity_label(group["kind"], lang)
    org_values = [row.get("org") for row in run.assets] if "org" in fields else []
    # The network organization column is a grouping field, never the query subject.
    names = {name.strip() for name in run.organization_names if name.strip()}
    if not names:
        names = {g["name"] for g in groups if g["kind"] == "primary" and g["name"]}
    subject = next(iter(names)) if len(names) == 1 else ""
    return render_group_map(groups, fields, org_values, lang, subject=subject)


def render_group_map(groups: list[dict], fields: list[str], org_values: list[object], lang: str, *, subject: str = "") -> str:
    """Render already grouped rows. Organization values are used only for the status explanation."""
    en = lang == "en"
    facts = assess_groups(groups, fields, org_values)
    statuses = facts["statuses"]
    labels = {key: pair[en] for key, pair in _STATES.items()}
    state_counts = Counter(item["state"] for item in statuses)
    pending = Counter()
    reasons = []
    if not facts["usable_org"]:
        if "org" not in fields:
            reasons.append("The table has no organization column." if en else "本表没有组织名列。")
        else:
            reasons.append("The organization column has no usable values." if en else "组织名列没有可用值。")
    if not facts["usable_domain"]:
        if "domain" not in fields:
            reasons.append("The table has no domain column." if en else "本表没有域名列。")
        else:
            reasons.append("The domain column has no usable values." if en else "域名列没有可用值。")
    row_count = sum(facts["totals"])
    if not row_count:
        reasons = ["The report contains no asset rows to compare." if en else "本报告没有可供比较的资产记录。"]
    field_note = (" " if en else "").join(reasons)
    heading = "Organization &amp; asset map" if en else "组织与资产关系图谱"
    no_domain = "No domain" if en else "无域名"
    summary = []
    entity_count = 0
    domains = set()
    for group, status, total in zip(groups, statuses, facts["totals"], strict=True):
        state = status["state"]
        if group["name"]:
            entity_count += 1
        else:
            pending[group["kind"]] += total
        name = html.escape(group["name"] or group["label"])
        if not group["name"] and group["kind"] == "unmatched" and facts["missing"]:
            name = "Unassigned" if en else "未归入主体"
        domains.update(d["name"] for d in group["domains"] if d["name"])
        value = f"{total:,}" if total else labels[state]
        if state == "linked":
            value += " · " + labels[state]
        if status["review_count"]:
            prefix = " · " + labels["review"] if state == "linked" else ""
            value += f'{prefix} ({status["review_count"]:,})'
        entries = []
        for node in group["domains"]:
            if node["rows"]:
                detail = f'{len(node["rows"]):,}'
            elif node["name"] in facts["pending_domains"]:
                detail = labels["review"]
            else:
                detail = labels["no_match" if facts["usable_domain"] else "insufficient"]
            entries.append(f'{html.escape(node["name"] or no_domain)} ({detail})')
        summary.append(f'<li><strong>{name} · {value}</strong> <span>{" · ".join(entries)}</span></li>')
    review_count = sum(pending.values())
    breakdown = {
        "linked": row_count - review_count,
        "insufficient": facts["missing"],
        "no_match": pending["unmatched"] - facts["missing"],
        "review": pending["shared"] + pending["conflict"],
    }
    state_line = "".join(f'<span>{label} <b>{state_counts[key]:,}</b></span>'
                         for key, label in labels.items() if state_counts[key])
    row_line = " · ".join(f"{labels[key]} {value:,}" for key, value in breakdown.items() if value)
    row_note = (
        "A row can involve several entities. Only the row totals count each record once."
        if en else "一条待复核记录可能涉及多个主体。下方记录统计中，每条只计一次。"
    )
    if not breakdown["review"]:
        row_note = ""
    totals = (
        f"{english_count(entity_count, 'entity', 'entities')} · {english_count(len(domains), 'domain')} · "
        f"{english_count(row_count, 'table row')}"
        if en else f"{entity_count:,} 个实体 · {len(domains):,} 个域名 · {row_count:,} 条表内记录"
    )
    # Keep user-supplied strings out of inline code and HTML raw-text delimiters.
    payload = {
        "subject": subject, "groups": groups, "fields": fields, "statuses": statuses, "labels": labels,
        "usableDomain": facts["usable_domain"], "fieldNote": field_note, "breakdown": breakdown,
    }
    data = json.dumps(payload, ensure_ascii=False, separators=(",", ":"))
    data = data.replace("&", r"\u0026").replace("<", r"\u003c").replace(">", r"\u003e")
    note = (
        "Rows are grouped once by exact organization or domain. Dashed lines group entities in this report. "
        "Neither a link nor a field match proves direct control or ownership."
        if en else "按组织名或域名精确匹配，每行只计一次。虚线连接同一报告的主体，连线与字段匹配均不代表直接控股或资产所有权。"
    )
    search = "Find an entity or domain" if en else "搜索主体或域名"
    fullscreen = "Full screen" if en else "全屏"
    collapse = "Hide details" if en else "收起详情"
    review = "Needs review" if en else "待归类"
    style = (_ASSETS / "report_graph.css").read_text(encoding="utf-8")
    style += (_ASSETS / "report_orbit.css").read_text(encoding="utf-8")
    orbit = (_ASSETS / "report_orbit.js").read_text(encoding="utf-8")
    overview = (_ASSETS / "report_overview.js").read_text(encoding="utf-8")
    script = (_ASSETS / "report_graph.js").read_text(encoding="utf-8")
    return f"""
<section id="relationships">
  <style>{style}</style>
  <div class="section-head"><h2>{heading}</h2><p>{totals}</p></div>
  <details class="map-audit">
    <summary><strong>{"Entities" if en else "主体分组"}</strong>{state_line}<span>{"How it works" if en else "分组说明"}</span></summary>
    <div>
      <p>{field_note} {"These states describe this report only. They do not establish whether an entity has assets."
                        if en else "状态仅说明本次报告的分组情况，无法据此判断主体是否拥有资产。"}</p>
      {f"<p>{row_note}</p>" if row_note else ""}
      {f'<p><strong>{"Table rows" if en else "表内记录"}</strong>　{row_line}</p>' if row_line else ""}
    </div>
  </details>
  <div id="map-shell" role="region" aria-label="{heading}" hidden>
    <div class="map-toolbar">
      <div class="map-tabs">
        <button type="button" id="map-home">{"Overview" if en else "组织全景"}</button>
        <button type="button" id="map-orbit" aria-pressed="false" aria-controls="map-atlas"{"" if row_count else " hidden"}>{"Asset graph" if en else "资产关系图谱"}</button>
        <button type="button" id="map-review"{"" if review_count else " hidden"}>{review} · {review_count:,}</button>
      </div>
      <div class="map-search">
        <input type="search" id="map-search" aria-label="{search}" placeholder="{search}" autocomplete="off">
        <div id="map-results" hidden></div>
      </div>
      <button type="button" class="map-action" id="map-panel" aria-controls="map-detail" aria-expanded="true"
              title="{collapse}" aria-label="{collapse}">
        <svg viewBox="0 0 24 24" aria-hidden="true">
          <rect x="3" y="4" width="18" height="16" rx="2"/><path d="M15 4v16"/>
        </svg><span>{collapse}</span>
      </button>
      <button type="button" class="map-action" id="map-fullscreen" aria-controls="map-shell" aria-pressed="false"
              title="{fullscreen}" aria-label="{fullscreen}">
        <svg viewBox="0 0 24 24" aria-hidden="true">
          <path class="map-expand" d="M4 9V4h5m6 0h5v5m0 6v5h-5M9 20H4v-5"/>
          <path class="map-shrink" d="M9 4v5H4m16 0h-5V4m0 16v-5h5M4 15h5v5"/>
        </svg><span>{fullscreen}</span>
      </button>
    </div>
    <div id="map-atlas" hidden></div>
    <div class="map-body">
      <div class="map-left">
        <div id="map-path"></div>
        <div id="map-stage" role="group" aria-label="{heading}"><div id="map-world"></div></div>
        <div class="map-tools">
          <div class="map-zoom">
            <button type="button" id="map-minus" aria-label="{"Zoom out" if en else "缩小"}">−</button>
            <button type="button" id="map-fit" title="{"Reset zoom and position" if en else "还原大小和位置"}">100%</button>
            <button type="button" id="map-plus" aria-label="{"Zoom in" if en else "放大"}">+</button>
          </div>
          <button type="button" class="map-action" id="map-refit">
            <svg viewBox="0 0 24 24" aria-hidden="true">
              <path d="M4 9V5h4m8 0h4v4m0 6v4h-4m-8 0H4v-4"/><circle cx="12" cy="12" r="3"/>
            </svg>{"Fit all" if en else "适应全图"}
          </button>
          <span class="map-gestures">{"Scroll or pinch to zoom · Drag to pan" if en else "滚轮或双指缩放 · 拖动平移"}</span>
          <div id="map-pages">
            <button type="button" id="map-prev" aria-label="{"Previous" if en else "上一页"}">‹</button>
            <span id="map-page"></span>
            <button type="button" id="map-next" aria-label="{"Next" if en else "下一页"}">›</button>
          </div>
        </div>
      </div>
      <div id="map-detail" aria-live="polite"></div>
    </div>
  </div>
  <ul class="map-summary">{"".join(summary)}</ul>
  <p class="fine">{note}</p>
  <script type="application/json" id="map-data">{data}</script>
  <script>(() => {{
{overview}
{orbit}
{script}
}})();</script>
</section>"""
