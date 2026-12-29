"""Human-first Rich terminal presentation for FofaMap's classic and wizard modes."""

from __future__ import annotations

import re
from typing import TYPE_CHECKING, Any

from rich import box
from rich.align import Align
from rich.cells import cell_len
from rich.console import Console, Group
from rich.markdown import Heading, Markdown
from rich.panel import Panel
from rich.table import Table
from rich.text import Text

from config import config_write_path
from core.alive_status import ALIVE_TERMINAL_COLORS, alive_status_tone, order_host_ports
from core.evidence import GRADES, UNGRADED, grade_counts
from core.fields import canonical_stats_field
from core.host_profile import host_domains
from core.models import AssetRecord, SearchPage
from core.report_terms import attribution_note, site_confidence, site_evidence_summary
from core.run_review import execution_counts, execution_labels, execution_notice
from core.usage import run_usage_parts
from core.version import BUILD_DATE, STUDIO, STUDIO_URL, VERSION
from utils.helpers import insert_alive_status_field
from utils.i18n import language, t

if TYPE_CHECKING:
    from core.agent import AgentRun, AgentStep
    from core.scanner import NucleiProgressEvent, NucleiScanResult

SEVERITY_LABELS = {
    "critical": "严重",
    "high": "高危",
    "medium": "中危",
    "low": "低危",
    "info": "信息",
    "unknown": "未知",
}

console = Console(highlight=False)

_ACCENT = "#7bd1d5"
_MUTED = "#a4b3c5"
_FRAME = "#4b7b85"
_SUCCESS = "#87cbb8"
_PENDING = "#edc681"
_FAILED = "#ff9898"

# Remote labels and user input are plain text. Remove terminal escape sequences
# and nonprinting controls without interpreting them as styles or hyperlinks.
_CONTROL = re.compile(r"\x1b\[[0-?]*[ -/]*[@-~]|[\x00-\x08\x0b-\x1f\x7f-\x9f\u202a-\u202e\u2066-\u2069\ud800-\udfff]")


def _plain(value: Any) -> str:
    text = "" if value is None else str(value)
    return _CONTROL.sub("", text.replace("\r\n", "\n").replace("\r", "\n").replace("\t", " "))


class _LeftAlignedHeading(Heading):
    LEVEL_ALIGN = {f"h{level}": "left" for level in range(1, 7)}

    def __rich_console__(self, console, options):
        text = self.text.copy()
        text.justify = "left"
        if self.tag == "h2":
            text.stylize("bold cyan")
            yield Text()
        elif self.tag == "h1":
            text.stylize("bold cyan")
        elif self.tag == "h3":
            text.stylize("bold")
        yield text


class LeftAlignedMarkdown(Markdown):
    """Rich Markdown with left-aligned headings and extra space before h2."""

    elements = {**Markdown.elements, "heading_open": _LeftAlignedHeading}


_SECTION_TITLES = {
    "结论": "结论",
    "高置信": "高置信资产",
    "高置信资产": "高置信资产",
    "噪声": "噪声与误报",
    "噪声与误报": "噪声与误报",
    "暴露面": "暴露面",
    "风险与暴露面": "风险与暴露面",
    "证据边界与噪声": "证据边界与噪声",
    "覆盖缺口": "覆盖缺口",
    "处置优先级": "处置优先级",
    "缺口": "下一步",
    "下一步": "下一步",
    "缺口与下一步": "下一步",
}


def normalize_summary_markdown(text: str) -> str:
    """Turn numbered walls of text into scannable `##` sections for the terminal."""
    if not text or not str(text).strip():
        return text
    body = str(text).replace("\r\n", "\n").strip()
    body = re.sub(
        r"^(?:#{1,6}\s*)?(?:\*\*)?(?:[一二三四五1-5][\.、]|[1-5]\.\s*)\s*"
        r"(结论|高置信资产|高置信|噪声与误报|噪声|风险与暴露面|暴露面|证据边界与噪声|"
        r"覆盖缺口|处置优先级|缺口与下一步|下一步|缺口)\s*(?:\*\*)?\s*$",
        lambda match: f"## {_SECTION_TITLES.get(match.group(1), match.group(1))}",
        body,
        flags=re.MULTILINE,
    )
    body = re.sub(r"\n{3,}", "\n\n", body)
    body = re.sub(r"([^\n])\n(## )", r"\1\n\n\2", body)
    return body.strip() + "\n"


def _panel(
    body: Any, *, title: str | Text | None = None, subtitle: str | Text | None = None, **options: Any,
) -> Panel:
    """Use one reading edge. Move long labels inside the frame instead of truncating them."""
    heading = Text.from_markup(title) if isinstance(title, str) else title
    footer = Text.from_markup(subtitle) if isinstance(subtitle, str) else subtitle
    if heading and heading.cell_len > console.width - 6:
        body = Group(heading, body)
        heading = None
    if footer and footer.cell_len > console.width - 6:
        body = Group(body, footer)
        footer = None
    return Panel(body, title=heading, title_align="left", subtitle=footer, subtitle_align="left", **options)


def _task_panel(body: Any, title: str, *, tone: str = _ACCENT, subtitle: str | None = None) -> Panel:
    return _panel(body, title=Text(title, style=f"bold {tone}"), subtitle=subtitle, border_style=_FRAME)


def _summary_panel(markdown: str, *, source: str) -> Panel:
    rendered = LeftAlignedMarkdown(
        normalize_summary_markdown(_plain(markdown)),
        code_theme="monokai",
        inline_code_theme="monokai",
        hyperlinks=False,
    )
    title = {"model": t("AI 总结", "AI summary"), "local": t("本地简报", "Local summary")}.get(source, t("总结", "Summary"))
    return _task_panel(rendered, title)


def print_banner() -> None:
    if console.width < 64 or (console.is_terminal and console.height < 32):
        title = Text("FofaMap", style=f"bold {_ACCENT}")
        title.append(f"  v{VERSION}", style="bold default")
        metadata = f"   {BUILD_DATE}  ·  {STUDIO}"
        if title.cell_len + cell_len(metadata) <= console.width:
            title.append(metadata, style=_MUTED)
        console.print(title)
        return
    lines = [
        "  ______      ____        __  ___",
        " / ____/___  / __/___ _  /  |/  /___ _____",
        '/ /_  / __ \\/ /_/ __ `/ / /|_/ / __ `/ __ \\',
        "/ __/ / /_/ / __/ /_/ / / /  / / /_/ / /_/ /",
        "/_/    \\____/_/  \\__,_/ /_/  /_/\\__,_/ .___/",
        "                                      /_/",
    ]
    logo = Text()
    colors = ("#83d9db", "#7bd1d5", "#72c8ce", "#69bec7", "#60b4bf", "#57aab7")
    for index, (line, color) in enumerate(zip(lines, colors, strict=True)):
        logo.append(line + ("\n" if index < len(lines) - 1 else ""), style=f"bold {color}")
    meta = Text()
    meta.append(f"v{VERSION}", style="bold")
    meta.append(f"  {BUILD_DATE}  ·  {STUDIO}", style=_MUTED)
    meta.append(f"  {STUDIO_URL}", style=f"{_ACCENT} link {STUDIO_URL}")
    console.print(_panel(Group(Align.center(logo), Align.center(meta)), border_style=_FRAME, padding=(0, 2), width=64))


def section(title: str, subtitle: str | None = None) -> None:
    label = Text(f" {_plain(title)} ", style=f"bold #102936 on {_ACCENT}")
    if subtitle:
        label.append(f"   {_plain(subtitle)}", style=f"not bold {_MUTED} on default")
    console.print()
    console.print(label)


def render_account_setup(*, guided: bool, configured: bool, email: str) -> None:
    title = t("设置向导 · 1/2   FOFA 账号", "Setup · 1/2   FOFA account") if guided else t("FOFA 账号", "FOFA account")
    lines = []
    if configured or email:
        lines.append(Text.assemble(
            t("当前邮箱  ", "Email  "), (_plain(email) or t("未填写", "Not set"), _ACCENT),
            "    API Key  ", (t("已配置", "Configured") if configured else t("未配置", "Not set"), _ACCENT),
        ))
    if guided:
        lines.append(Text(t(
            "邮箱可选。保存后会验证 FOFA API Key，AI 模型可以稍后设置。",
            "Email is optional. Your FOFA API key is verified after saving. AI setup can wait.",
        )))
    lines.append(Text.assemble(
        ("Enter", f"bold {_ACCENT}"), t("  继续    ", "  Continue    "), ("Esc", f"bold {_ACCENT}"),
        t("  暂不设置", "  Skip setup") if guided else t("  取消", "  Cancel"),
    ))
    console.print()
    console.print(_task_panel(Group(*lines), title))


def render_account(data: dict[str, Any]) -> None:
    from core.membership import format_quota, membership_from_account, membership_label

    name = data.get("username") or data.get("name") or t("FOFA 用户", "FOFA user")
    membership = membership_from_account(data)
    vip_raw = data.get("vip_level") if data.get("vip_level") is not None else data.get("level") or data.get("vip") or "-"
    if membership:
        tier_label = t(
            f"{membership.name}（vip_level={membership.vip_level}）",
            f"{membership_label(membership)} (vip_level={membership.vip_level})",
        )
        capability = (
            f"{t('主机聚合', 'Host API')} {_yes(membership.host_api)} · "
            f"{t('统计聚合', 'Stats API')} {_yes(membership.stats_api)} · "
            f"{membership.requests_per_second:g} req/s"
        )
    else:
        tier_label = str(vip_raw)
        capability = t("未知（未识别的 vip_level）", "Unknown (unrecognized vip_level)")
    remain = format_quota(data, membership)
    email = str(data.get("email") or "")
    if "@" in email:
        local, domain = email.split("@", 1)
        email = f"{local[:2]}***@{domain}"
        if name == data.get("email"):
            name = email
    grid = Table.grid(padding=(0, 2))
    grid.add_column(style="bold cyan")
    grid.add_column(style="white", overflow="fold")
    grid.add_row(t("账号", "Account"), Text(_plain(name)))
    if email:
        grid.add_row(t("邮箱", "Email"), Text(_plain(email)))
    grid.add_row(t("会员等级", "Membership"), Text(_plain(tier_label)))
    grid.add_row(t("接口权限", "API access"), capability)
    grid.add_row(t("可用额度", "Quota"), Text(_plain(remain)))
    console.print(_panel(grid, title=f"[bold green]✓ {t('FOFA 登录成功', 'FOFA login succeeded')}[/]", border_style="green", expand=False))


def _yes(flag: bool) -> str:
    style = f"bold {_SUCCESS}" if flag else _MUTED
    word = t("是", "Yes") if flag else t("否", "No")
    return f"[{style}]{word}[/]"


def render_field_catalog(catalog: dict[str, Any]) -> None:
    """Keep the interactive reference localized without changing the machine-readable catalog."""
    from core.membership import membership_for, membership_label

    section(t("FOFA 字段目录", "FOFA field guide"), f"{catalog['version']} · {catalog.get('source', '')}")
    tiers = {
        "personal": t("个人版", "Personal"),
        "professional": t("专业版", "Professional"),
        "business": t("商业版", "Business"),
        "enterprise": t("企业版", "Enterprise"),
    }
    console.print(t("基础返回字段", "Base fields"), style="bold cyan")
    console.print(", ".join(catalog["base"]), markup=False)
    for tier, fields in catalog["tiers"].items():
        console.print(t("新增字段 · ", "Additional fields · ") + tiers.get(tier, tier), style="bold green")
        console.print(", ".join(fields), markup=False)
    if catalog.get("compat"):
        console.print(t("兼容字段（官方附录未列出）", "Compatibility fields (outside the official list)"), style="bold yellow")
        console.print(", ".join(catalog["compat"]), markup=False)
    if catalog.get("memberships"):
        section(t("会员等级与 API 权限", "Membership and API access"), catalog.get("membership_source"))
        compact = console.width < 64
        table = Table(
            "vip_level", t("会员等级", "Membership"), t("主机聚合", "Host API"), t("统计聚合", "Stats API"), "req/s",
            box=box.SIMPLE, padding=(0, 1), pad_edge=False, header_style="bold cyan",
        )
        for item in catalog["memberships"]:
            level = item["vip_level"]
            member = membership_for(level)
            name = membership_label(member) if member else item["name"]
            host, stats = _yes(item["host_api"]), _yes(item["stats_api"])
            rate = f"{item['requests_per_second']:g}"
            if compact:
                console.print(f"{level} · {name} · {rate} req/s", style="bold")
                console.print(f"{t('主机', 'Host')} {host} · {t('统计', 'Stats')} {stats}")
            else:
                table.add_row(str(level), name, host, stats, rate)
        if not compact:
            console.print(table)
        console.print(
            t("普通、高级会员权限分别等同于订阅个人版、订阅专业版。",
              "Personal and Professional members have the same access as their respective plans."),
            style="dim",
        )
    console.print(t("语法帮助用 fofamap syntax，规则库用 fofamap rules。",
                    "Run fofamap syntax for syntax help or fofamap rules for the rule catalog."), style="dim")


def _switch_row(label: str, enabled: bool, *, active: str | None = None) -> tuple[Text, Text]:
    """An inactive option is a normal setting, not an error."""
    value = (active or t("开启", "On")) if enabled else t("关闭", "Off")
    return Text(label), Text(value, style=f"bold {_ACCENT}" if enabled else _MUTED)


def _append_run_switches(
    grid: Table,
    *,
    ai: bool,
    check_alive: bool,
    deep_search: bool,
    smart_fields: bool,
    nuclei: bool,
    scan_ai_dedupe: bool = False,
) -> None:
    language_name = "English" if language() == "en" else "中文"
    grid.add_row(t("界面语言", "Language"), language_name)
    grid.add_row(*_switch_row(t("AI 分析", "AI analysis"), ai))
    grid.add_row(*_switch_row(
        t("存活检测", "Liveness checks"), check_alive, active=t("开启 · 主动连接目标", "On · Connects to targets"),
    ))
    grid.add_row(*_switch_row(t("联网搜索", "Web search"), deep_search, active=t("允许", "Allowed")))
    grid.add_row(*_switch_row(t("智能字段", "Smart fields"), smart_fields))
    if nuclei:
        grid.add_row(
            t("漏洞扫描", "Vulnerability scan"),
            Text(t("已请求 · 待方案审批", "Requested · awaiting plan approval"), style=f"bold {_PENDING}"),
        )
    else:
        grid.add_row(*_switch_row(t("漏洞扫描", "Vulnerability scan"), False))
    grid.add_row(*_switch_row(t("AI 扫描筛选", "AI scan selection"), scan_ai_dedupe))


def render_run_switches(
    *,
    ai: bool,
    check_alive: bool,
    deep_search: bool,
    smart_fields: bool,
    nuclei: bool,
    scan_ai_dedupe: bool = False,
) -> None:
    grid = Table.grid(padding=(0, 2))
    grid.add_column(max_width=max(4, (console.width - 6) // 2), overflow="fold")
    grid.add_column(overflow="fold")
    _append_run_switches(
        grid,
        ai=ai,
        check_alive=check_alive,
        deep_search=deep_search,
        smart_fields=smart_fields,
        nuclei=nuclei,
        scan_ai_dedupe=scan_ai_dedupe,
    )
    console.print(_task_panel(grid, t("本次任务设置", "Run settings")))


def render_deep_search(reason: str, *, notes: bool = False, failed: str | None = None) -> None:
    """Box the deep-search decision the same way as the switch and progress panels."""
    if failed:
        body = failed
        border = "yellow"
    else:
        body = reason.strip()
        if notes:
            body += t(
                "\n这些线索只用来写查询，不能当成漏洞已经确认。",
                "\nThese notes only shape the query. They do not confirm a vulnerability.",
            )
        border = "cyan"
    title = t("查询规划 · 深度搜索", "Query planning · Deep search")
    if cell_len(title) > console.width - 6:
        title = t("查询规划", "Query planning")
    console.print(_panel(Text(_plain(body)), title=Text(title, style="bold"), border_style=border))


def render_query_overview(
    query: str,
    fields: list[str],
    pages: int,
    size: int,
    full: bool,
    *,
    ai: bool = False,
    check_alive: bool = False,
    deep_search: bool = False,
    smart_fields: bool = False,
    nuclei: bool = False,
    scan_ai_dedupe: bool = False,
) -> None:
    grid = Table.grid(padding=(0, 2))
    grid.add_column(max_width=max(4, (console.width - 6) // 2), overflow="fold")
    grid.add_column(overflow="fold")
    grid.add_row(f"[bold cyan]{t('查询语句', 'Query')}[/]", Text(_plain(query), style="bright_white"))
    grid.add_row(f"[bold cyan]{t('返回字段', 'Fields')}[/]", Text(_plain(", ".join(fields)), style="bright_white"))
    budget = t(
        f"最多 {pages} 页 × {size} 条",
        f"up to {pages} {'page' if pages == 1 else 'pages'} × {size} {'row' if size == 1 else 'rows'}",
    )
    grid.add_row(f"[bold cyan]{t('查询预算', 'Budget')}[/]", f"[bright_white]{budget}[/]")
    grid.add_row(*_switch_row(t("历史数据", "Historical data"), bool(full)))
    _append_run_switches(
        grid,
        ai=ai,
        check_alive=check_alive,
        deep_search=deep_search,
        smart_fields=smart_fields,
        nuclei=nuclei,
        scan_ai_dedupe=scan_ai_dedupe,
    )
    console.print(_task_panel(grid, t("检索任务", "Search task")))


def _cell(value: Any, limit: int = 72) -> Text:
    text = _plain(value).replace("\n", " ")
    return Text(text if len(text) <= limit else text[: limit - 1] + "…")


_MIN_WIDTHS = {
    "host": 16, "ip": 15, "port": 5, "protocol": 8, "alive_status": 7,
    "evidence": 10, "status_code": 6, "title": 12, "country": 7, "domain": 14,
}

_FIELD_LABELS = {
    "host": ("主机", "Host"),
    "ip": ("IP", "IP"),
    "port": ("端口", "Port"),
    "protocol": ("协议", "Protocol"),
    "base_protocol": ("基础协议", "Transport"),
    "status_code": ("状态码", "Status"),
    "title": ("标题", "Title"),
    "country": ("国家", "Country"),
    "country_name": ("国家名称", "Country name"),
    "city": ("城市", "City"),
    "region": ("地区", "Region"),
    "domain": ("域名", "Domain"),
    "alive_status": ("存活", "Alive"),
    "lastupdatetime": ("更新时间", "Updated"),
    "product": ("产品", "Product"),
    "product.version": ("版本", "Version"),
    "product_category": ("产品分类", "Category"),
    "server": ("服务器", "Server"),
    "org": ("组织", "Organization"),
    "icp": ("备案", "ICP"),
    "asn": ("ASN", "ASN"),
    "os": ("操作系统", "OS"),
    "asset_type": ("资产类型", "Asset type"),
    "fidv2": ("特征 ID v2", "FIDv2"),
    "evidence": ("置信度", "Confidence"),
}


def _field_label(field: str) -> str:
    """Translate display headers only. Exports and the selected field list use API names."""
    return t(*_FIELD_LABELS[field]) if field in _FIELD_LABELS else field


def _asset_widths(page: SearchPage, terminal_width: int) -> dict[str, int]:
    """Budget for the panel, table edges, row number, then each padded cell."""
    available = terminal_width - 8 - len(str(len(page.records)))
    preferred = [field for field in _MIN_WIDTHS if field in page.fields]
    preferred.extend(field for field in page.fields if field not in _MIN_WIDTHS)
    # Reserve room for the evidence grade before optional columns. Keep the
    # usual reading order when all fields fit.
    priority = list(dict.fromkeys(preferred))
    if "evidence" in priority:
        priority.remove("evidence")
        priority.insert(1, "evidence")
    widths: dict[str, int] = {}
    for field in priority:
        minimum = _MIN_WIDTHS.get(field, 10)
        if widths and minimum + 3 > available:
            if field == "evidence":
                break  # Stack the grade under the only visible field.
            continue
        widths[field] = max(1, min(minimum, available - 3))
        available -= widths[field] + 3
    if widths and available > 0:
        flexible = [field for field in widths if field in {"host", "title", "domain"} or field not in _MIN_WIDTHS]
        flexible = flexible or list(widths)
        extra, remainder = divmod(available, len(flexible))
        for index, field in enumerate(flexible):
            widths[field] += extra + (index < remainder)
    return {field: widths[field] for field in preferred if field in widths}


def _print_starred_alive_note(records: list[Any]) -> None:
    """Explain the star used for HTTP responses obtained after relaxing certificate checks."""
    if any(str(getattr(record, "values", {}).get("alive_status", "")).endswith("*") for record in records):
        console.print(
            "[yellow]"
            + t(
                "存活列带 * 的状态：证书校验失败后忽略证书校验重试得到 HTTP 响应；只说明服务有响应，不代表证书有效。",
                "A liveness value ending in * is an HTTP response obtained after retrying without certificate verification; "
                "it means the service responded, not that its certificate is valid.",
            )
            + "[/]"
        )


def build_asset_table(
    page: SearchPage, display_rows: int | None = None, terminal_width: int | None = None, *, start: int = 0,
) -> Table:
    widths = _asset_widths(page, terminal_width or console.width)
    stacked = "evidence" in page.fields and "evidence" not in widths
    table = Table(
        box=box.SIMPLE_HEAVY,
        header_style=f"bold {_ACCENT}",
        row_styles=[] if "evidence" in page.fields else ["", "dim"],
        show_lines=False,
        expand=True,
    )
    table.add_column("#", justify="right", style="dim", no_wrap=True, width=len(str(len(page.records))))
    evidence_header = t("归属置信度", "Asset link") if page.metadata.get("website_association") else _field_label("evidence")
    for field, width in widths.items():
        justify = "right" if field in {"port", "status_code"} else "left"
        header = _cell(evidence_header if field == "evidence" else _field_label(field))
        if stacked:
            header.append("\n" + evidence_header)
        table.add_column(
            header,
            justify=justify,
            overflow="fold" if stacked else "ellipsis",
            no_wrap=not stacked,
            width=width,
            min_width=10 if field == "evidence" else None,
        )
    end = None if display_rows is None else start + max(display_rows, 0)
    tones = {label: grade.terminal for grade in GRADES.values() for label in (grade.zh, grade.en)}
    alive_column = next((position for position, field in enumerate(widths) if field == "alive_status"), None)
    for index, record in enumerate(page.records[start:end], start=start + 1):
        grade = _plain(record.values.get("evidence")) if "evidence" in page.fields else ""
        tone = tones.get(grade)
        cells = [_cell(record.values.get(field)) for field in widths]
        if tone:
            for field, cell in zip(widths, cells, strict=True):
                if field == "evidence":
                    cell.stylize(f"bold {tone}")
        if alive_column is not None:
            alive_value = record.values.get("alive_status")
            if alive_value not in (None, ""):
                alive_tone = alive_status_tone(alive_value)
                cells[alive_column].stylize(f"bold {ALIVE_TERMINAL_COLORS[alive_tone]}")
        if stacked:
            cells[0].append("\n" + (grade or "—"), style=f"bold {tone or _MUTED}")
        table.add_row(str(index), *cells, style=tone)
    return table


_ROWS_PER_TABLE = 1000


def _print_asset_tables(page: SearchPage, shown: int, title: str) -> None:
    """Bound Rich's render buffer without dropping rows or restarting numbering."""
    if "evidence" in page.fields:
        legend = Text(t("置信度", "Confidence"))
        for grade in GRADES.values():
            legend.append(f"  {grade.label(language())}", style=grade.terminal)
        console.print(legend)
        console.print(t(
            "置信度表示资产归属的证据强度。待验证指归属尚未确认。存活响应不证明归属或漏洞。",
            "Unverified refers to asset attribution. A response proves neither ownership nor vulnerability.",
        ), style=_MUTED)
    for start in range(0, max(shown, 1), _ROWS_PER_TABLE):
        count = min(shown - start, _ROWS_PER_TABLE)
        table = build_asset_table(page, count, start=start)
        subtitle = f"{start + 1:,}–{start + count:,} / {shown:,}" if shown > _ROWS_PER_TABLE else None
        console.print(_task_panel(table, title, subtitle=subtitle))
    widths = _asset_widths(page, console.width)
    if "alive_status" in widths:
        _print_starred_alive_note(page.records[:shown])
    hidden = [field for field in page.fields if field not in widths and field != "evidence"]
    if hidden:
        note = t("仅在终端中隐藏的字段：", "Fields hidden in the terminal only: ")
        console.print(Text(note + _plain(", ".join(hidden)), style="dim"))


def render_search_page(page: SearchPage, page_number: int, display_rows: int | None = None) -> None:
    count = len(page.records)
    shown = count if display_rows is None else min(count, max(0, display_rows))
    title = t(f"第 {page_number} 页 · {count} 条", f"Page {page_number} · {count} {'row' if count == 1 else 'rows'}")
    if page.total is not None:
        title += t(f" · FOFA 总量 {page.total:,}", f" · FOFA total {page.total:,}")
    _print_asset_tables(page, shown, title)
    if count > shown:
        console.print(
            "[dim]"
            + t(
                f"本页仅展示前 {shown} 条，另有 {count - shown} 条未显示。此限制仅影响终端预览。",
                f"Showing the first {shown} rows on this page. The display limit hides {count - shown} rows in the terminal only.",
            )
            + "[/]"
        )


def render_search_summary(*, records: int, pages: int, artifact: str | None, elapsed: float) -> None:
    parts = [
        f"[bold green]✓ {t('检索完成', 'Search finished')}[/]",
        t(f"共 [bold]{records:,}[/] 条", f"[bold]{records:,}[/] {'row' if records == 1 else 'rows'}"),
        t(f"{pages} 页", f"{pages} {'page' if pages == 1 else 'pages'}"),
        t(f"耗时 {elapsed:.2f}s", f"{elapsed:.2f}s"),
    ]
    body = Text.from_markup("  ·  ".join(parts))
    if artifact:
        body.append(t("  ·  已保存至 ", "  ·  saved to ")).append(_plain(artifact), style="cyan")
    console.print(_panel(body, border_style="green"))


def _liveness_line(probe: dict[str, Any]) -> str:
    return t(
        f"存活检测 · 已测 {probe.get('checked', 0)} · 有响应 {probe.get('responsive', 0)} · 未响应 {probe.get('unresponsive', 0)} · "
        f"未确定 {probe.get('inconclusive', 0)} · 本地拦截 {probe.get('blocked', 0)} · 429 限流 {probe.get('rate_limited', 0)} · "
        f"暂停未测 {probe.get('deferred', 0)} · 复用 {probe.get('reused_records', 0)} 条 · 不适用 {probe.get('skipped_records', 0)} 条",
        f"Checks · {probe.get('checked', 0)} attempted · {probe.get('responsive', 0)} responded · "
        f"{probe.get('unresponsive', 0)} no response · {probe.get('inconclusive', 0)} inconclusive · "
        f"{probe.get('blocked', 0)} blocked · {probe.get('rate_limited', 0)} rate limited · "
        f"{probe.get('deferred', 0)} deferred · {probe.get('reused_records', 0)} reused rows · "
        f"{probe.get('skipped_records', 0)} skipped rows",
    )


def render_host(data: dict[str, Any], *, liveness: dict[str, Any] | None = None) -> None:
    grid = Table.grid(padding=(0, 2))
    grid.add_column(style="bold cyan")
    grid.add_column()
    for label, key in (
        (t("主机", "Host"), "host"),
        ("IP", "ip"),
        (t("国家/地区", "Country"), "country_name"),
        (t("组织", "Organization"), "org"),
        ("ASN", "asn"),
        (t("更新时间", "Updated"), "update_time"),
    ):
        grid.add_row(label, _cell(data.get(key, "-")))
    domains = host_domains(data)
    if domains:
        shown_domains = t("、", ", ").join(domains[:8])
        if len(domains) > 8:
            shown_domains += t(f" 等共 {len(domains)} 个", f" ({len(domains)} total)")
        grid.add_row(t("关联域名", "Domains"), _cell(shown_domains))
    items: list[Any] = [_panel(grid, title=f"[bold]{t('主机资产画像', 'Host profile')}[/]", border_style="cyan")]
    ports = order_host_ports(data.get("ports") or [])
    probe = liveness if isinstance(liveness, dict) else data.get("liveness")
    if ports:
        show_alive = any(str(port.get("alive_status") or "").strip() for port in ports)
        table = Table(box=box.SIMPLE_HEAVY, header_style="bold cyan", expand=True)
        table.add_column(t("端口", "Port"), justify="right")
        table.add_column(t("协议", "Protocol"))
        if show_alive:
            table.add_column(_field_label("alive_status"), no_wrap=True)
        table.add_column(t("产品", "Product"))
        table.add_column(t("更新时间", "Updated"))
        for port in ports:
            products = ", ".join(str(product.get("product") or product.get("name") or "") for product in (port.get("products") or []))
            row: list[Any] = [_cell(port.get("port")), _cell(port.get("protocol"))]
            if show_alive:
                alive = _cell(port.get("alive_status"))
                if str(port.get("alive_status") or "").strip():
                    alive.stylize(f"bold {ALIVE_TERMINAL_COLORS[alive_status_tone(port.get('alive_status'))]}")
                row.append(alive)
            row.extend([_cell(products), _cell(port.get("update_time"))])
            table.add_row(*row)
        items.append(
            _panel(
                table,
                title=f"[bold green]{t(f'开放端口 · {len(ports)}', f'Open ports · {len(ports)}')}[/]",
                border_style="green",
            )
        )
    else:
        lines: list[Text] = []
        for label, key in (
            (t("端口", "Port"), "port"),
            (t("协议", "Protocol"), "protocol"),
            (t("产品", "Product"), "product"),
            (t("分类", "Category"), "category"),
            (t("域名", "Domain"), "domain"),
        ):
            value = data.get(key)
            if isinstance(value, list) and value:
                shown = ", ".join(_cell(item, 40).plain for item in value[:12])
                extra = t(f" 等 {len(value)} 项", f" and {len(value) - 12} more") if len(value) > 12 else ""
                lines.append(Text.assemble((label, "bold cyan"), f"  {shown}{extra}"))
        if lines:
            items.append(_panel(Text("\n").join(lines), title=f"[bold green]{t('聚合概览', 'Aggregates')}[/]", border_style="green"))
    console.print(Group(*items))
    if isinstance(probe, dict) and probe.get("enabled"):
        console.print(Text(_liveness_line(probe), style="cyan"))

def render_stats(data: dict[str, Any], query: str) -> None:
    console.print(
        _panel(
            Text.assemble(
                (t("查询：", "Query: "), "bold"), _plain(query), "\n",
                (t("统计总量：", "Total: "), "bold"), f"{data.get('size', 0):,}",
            ),
            border_style="cyan",
        )
    )
    for field, rows in (data.get("aggs") or {}).items():
        label = _plain(_field_label(canonical_stats_field(field)))
        table = Table(box=box.SIMPLE_HEAVY, header_style="bold cyan", expand=False)
        table.add_column("#", justify="right", style="dim")
        table.add_column(Text(label), min_width=min(24, max(2, console.width - 24)), overflow="fold")
        table.add_column(t("数量", "Count"), justify="right")
        for index, item in enumerate((rows or [])[:20], start=1):
            table.add_row(str(index), _cell(item.get("name")), f"{item.get('count', 0):,}")
        count = min(len(rows or []), 20)
        title = t(f"{label} · 前 {count} 项", f"{label} · Top {count}") if count else label
        console.print(_panel(table, title=Text(title, style="bold green"), border_style="green"))


def _agent_state_label(value: str) -> str:
    labels = {
        "intent_parsing": t("需求解析", "Intent"),
        "research": t("背景资料检索", "Background research"),
        "query_validation": t("语法校验", "Syntax"),
        "execute": t("资产查询", "Search"),
        "evaluate": t("结果评估", "Review"),
        "reflect": t("动态反思", "Reflect"),
        "query_repair": t("查询修复", "Repair"),
        "summarize": t("生成总结", "Summary"),
        "completed": t("完成", "Completed"),
        "failed": t("失败", "Failed"),
    }
    return labels.get(value, value)


def _agent_asset_page(run: AgentRun, *, tail: int | None = None) -> SearchPage:
    start = max(0, len(run.assets) - tail) if tail else 0
    assets = run.assets[start:]
    fields = run.fields or list(dict.fromkeys(key for asset in assets for key in asset))
    records = []
    lang = language()
    for offset, asset in enumerate(assets):
        values = dict(asset)
        confidence_index = start + offset
        if run.asset_confidence:
            rank = run.asset_confidence[confidence_index] if confidence_index < len(run.asset_confidence) else ""
            values["evidence"] = GRADES.get(rank, UNGRADED).label(lang)
        records.append(AssetRecord(values=values))
    if any("alive_status" in asset for asset in assets):
        fields = insert_alive_status_field(fields)
    if run.asset_confidence and "evidence" not in fields:
        fields = [*fields, "evidence"]
    return SearchPage(
        query=run.query or "",
        fields=fields,
        records=records,
        metadata={"website_association": True} if run.website_candidates else {},
    )


def _query_source_label(source: str) -> str:
    reflection = re.fullmatch(r"reflection_(\d+)", source)
    if reflection:
        return t("动态反思", "Reflection") + f" R{reflection[1]}"
    return {
        "cli": t("命令行", "CLI"),
        "planner": t("首轮规划", "Initial plan"),
        "entity_resolution": t("官网线索", "Site lead"),
        "entity_public_evidence": t("官网公开证据", "Public site evidence"),
        "research": t("公开检索线索", "Public research"),
        "library": t("本地规则库", "Local rule library"),
        "threat-rule": t("本地规则库", "Local rule library"),
        "php2shell": t("本地暴露面规则", "Local exposure rule"),
        "host": t("宿主规划", "Host plan"),
        "membership": t("账号权限调整", "Membership adjustment"),
        "fallback": t("回退方案", "Fallback"),
    }.get(source, t("其他来源", "Other source"))


def _agent_query_table(run: AgentRun, *, compact: bool = False) -> Table:
    stacked = console.width < (76 if compact else 112)
    totals = (t("FOFA 总量", "FOFA total"), t("取样", "Sample"), t("新增", "New"))
    if stacked:
        table = Table.grid(expand=True, padding=(0, 1))
        table.add_column(overflow="fold")
    else:
        table = Table(box=box.SIMPLE_HEAVY, header_style=f"bold {_ACCENT}", expand=True)
        table.add_column("#", justify="right", style=_MUTED, no_wrap=True)
        table.add_column(t("来源", "Source"), overflow="fold")
        table.add_column(t("策略", "Strategy"), no_wrap=True)
        table.add_column(t("查询目的", "Purpose"), max_width=30)
        table.add_column(t("FOFA 语句", "FOFA query"), ratio=3, overflow="fold")
        if not compact:
            for header in totals:
                table.add_column(header, justify="right", no_wrap=True)
    for index, item in enumerate(run.queries, start=1):
        source = _query_source_label(item.source)
        strategy = {
            "precision": t("精准", "Precision"),
            "balanced": t("均衡", "Balanced"),
            "hypothesis": t("待验证", "Hypothesis"),
            "recall": t("召回", "Recall"),
            "correction": t("修正", "Correction"),
        }.get(item.strategy, item.strategy)
        purpose, query = _cell(item.purpose, 30), _cell(item.query, 140)
        counts = []
        if not compact:
            available = str(item.available_count) if item.available_count is not None else "-"
            counts = [available, str(item.result_count), str(item.new_assets)]
        if stacked:
            row = Text(f"{index}. {source} · {_plain(strategy)}", style=f"bold {_ACCENT}")
            if purpose.plain:
                row.append("\n" + purpose.plain, style="not bold default")
            row.append("\n" + query.plain, style="not bold default")
            if counts:
                summary = " · ".join(f"{key} {value}" for key, value in zip(totals, counts, strict=True))
                row.append("\n" + summary, style=f"not bold {_MUTED}")
            table.add_row(row)
        else:
            table.add_row(str(index), source, Text(_plain(strategy)), purpose, query, *counts)
    return table


def _website_candidate_table(run: AgentRun) -> Table:
    table = Table(box=box.SIMPLE_HEAVY, header_style="bold cyan", expand=True)
    table.add_column(t("状态", "Status"), no_wrap=True)
    table.add_column(t("域名", "Domain"), no_wrap=True)
    table.add_column(t("网站关联", "Site association"), no_wrap=True)
    table.add_column(t("首选 URL", "Preferred URL"), ratio=2)
    table.add_column(t("证据", "Evidence"), ratio=3, overflow="fold")
    status_labels = {
        "corroborated": t("交叉印证", "Corroborated"),
        "observed": t("FOFA 已观测", "Observed"),
        "candidate": t("待验证", "Candidate"),
    }
    for item in run.website_candidates:
        table.add_row(
            status_labels.get(item.status, item.status),
            item.domain,
            site_confidence(item.confidence, language()),
            _cell(item.url, 80),
            Text(_plain(site_evidence_summary(run.organization_context, item, language()))),
        )
    return table


def _step_clock(step: Any) -> str:
    started = getattr(step, "started_at", None)
    if started is None:
        return "-"
    return started.strftime("%H:%M:%S")


def render_run_usage(run: AgentRun) -> None:
    """Keep the terminal receipt and report totals on the same clock."""
    if run.finished_at is None:
        return
    usage = run_usage_parts(run, language(), label_tokens=True)
    body = Text(t("耗时 ", "Elapsed ") + usage["elapsed"] + " · " + usage["tokens"])
    console.print(_task_panel(body, t("任务用量", "Run usage")))


def _selection_panel(selection: dict[str, Any]) -> Panel:
    """Make the actual per-run fields and page/record limits visible to the user."""
    is_ai = selection.get("source") == "ai"
    origin = (
        t("AI 选择（已通过字段与页数校验）", "AI selection (fields and page limits validated)")
        if is_ai
        else t("本地规则回退（AI 选择未通过校验）", "Local fallback (AI selection did not pass validation)")
    )
    compact = console.width < 48
    if compact:
        origin = t("AI 选择", "AI") if is_ai else t("本地回退", "Fallback")
    fields = [str(item) for item in (selection.get("fields") or [])]
    count_en = f"{len(fields)} {'field' if len(fields) == 1 else 'fields'}"
    field_text = _plain(", ".join(fields)) or "-"
    if compact:
        field_label = t(f"{len(fields)} 个字段", count_en)
    else:
        field_label = t("实际返回字段", "Returned fields")
        field_text += t(f"  （共 {len(fields)} 个）", f"  ({count_en})")
    grid = Table.grid(padding=(0, 1 if compact else 2))
    grid.add_column(style=f"bold {_ACCENT}", max_width=max(4, (console.width - 6) // 2), overflow="fold")
    grid.add_column(ratio=1, overflow="fold")
    grid.add_row(t("来源" if compact else "选择来源", "Source"), origin)
    grid.add_row(field_label, Text(field_text))
    grid.add_row(t("最多页数", "Max pages"), Text(_plain(selection.get("max_pages", "-"))))
    grid.add_row(t("每页条数", "Rows/page" if compact else "Rows per page"), Text(_plain(selection.get("size", "-"))))
    limit_label = t("条数上限", "Max rows") if compact else t("本次记录上限", "Max records")
    grid.add_row(limit_label, Text(_plain(selection.get("max_records", "-"))))
    if selection.get("attempts"):
        attempts_label = t("校验轮次", "Attempts") if compact else t("选择校验轮次", "Selection attempts")
        grid.add_row(attempts_label, Text(_plain(selection["attempts"])))
    source_short = t("AI 选择", "AI selection") if is_ai else t("本地回退", "Local fallback")
    title = f"{t('本次字段与页数', 'Fields and pages for this run')} · {source_short}"
    if cell_len(title) > console.width - 6:
        title = t("字段与页数", "Fields and pages")
    return _task_panel(grid, title)


def render_selection_plan(selection: dict[str, Any]) -> None:
    """Print the visible contract of AI-selected columns and limits."""
    if selection:
        console.print(_selection_panel(selection))


def _progress_table(steps: list[tuple[str, str, str]], *, live: bool, stage_header: str) -> Table:
    """Use the same wide and compact layouts for agent steps and public lookups."""
    if console.width < 52:
        grid = Table.grid(expand=True)
        grid.add_column(overflow="fold")
        for index, (clock, stage, detail) in enumerate(steps, start=1):
            number = "" if live else f"{index}. "
            marker = ("› " if index == 1 else "  ") if live else ""
            label = f"{marker}{number}{_plain(clock)}  {_plain(stage)}"
            grid.add_row(Text.assemble((label, f"bold {_ACCENT}"), "\n", _plain(detail)))
        return grid
    grid = Table(box=box.SIMPLE, header_style=f"bold {_ACCENT}", expand=True)
    grid.add_column(t("时间", "Time"), style=_MUTED, no_wrap=True)
    if not live:
        grid.add_column(t("步骤", "Step"), no_wrap=True)
    grid.add_column(stage_header, max_width=console.width // 4, overflow="fold")
    grid.add_column(t("实时进度", "Progress") if live else t("说明", "Detail"), ratio=3, overflow="fold")
    for index, (clock, stage, detail) in enumerate(steps, start=1):
        current = live and index == 1
        marker = ("› " if current else "  ") if live else ""
        prefix = [Text(marker + _plain(clock))]
        if not live:
            prefix.append(Text(str(index)))
        grid.add_row(*prefix, Text(_plain(stage), style=f"bold {_ACCENT}" if current else "bold"), Text(_plain(detail)))
    return grid


def _step_row(step: AgentStep, review: dict[str, Any], *, live: bool) -> tuple[str, str, str]:
    """Localize application events without modifying the underlying record or external text."""
    stage = _agent_state_label(step.state.value)
    detail = step.detail
    data = step.data
    if step.state.value == "intent_parsing" and "action" in data:
        action = str(data["action"])
        label = {
            "fofa_search": t("资产搜索", "Asset search"),
            "host_query": t("主机详情", "Host details"),
            "stat_query": t("分布统计", "Statistics"),
            "icon_query": t("网站图标反查", "Favicon search"),
        }.get(action)
        if label and detail in {f"已选择动作 {action}", f"Selected action {action}"}:
            detail = t(f"已选择任务 · {label}", f"Task selected · {label}")
    elif step.state.value == "query_validation" and (
        {"attempt", "feedback"} <= data.keys() or {"source", "fields", "max_pages", "max_records"} <= data.keys()
    ):
        stage = t("字段与页数", "Fields and pages")
    elif step.state.value == "research":
        stage = data.get("stage", stage)
        if data.get("public_references") and review:
            from core.advisories import review_view

            view = review_view(review, language())
            lines = [view["status"]]
            if live and view["sources"]:
                count = len(view["sources"])
                lines.append(t(f"保留 {count} 条来源", f"Kept {count} references"))
            if not live:
                if view["checked_at"]:
                    lines.append(t("检索时间 ", "Checked ") + view["checked_at"])
                for source in view["sources"]:
                    published = source["published"] or t("未知", "Unknown")
                    date_label = t("发布日期", "Published")
                    lines.extend([f"{source['title']} · {source['kind']} · {date_label} {published}", source["url"]])
                lines.append(view["note"])
            detail = "\n".join(lines)
    return _step_clock(step), stage, detail


def _step_table(run: AgentRun, *, live: bool) -> Table:
    # Rich Live crops at the bottom. Anchor the newest event above the fold
    # while keeping the permanent log in chronological order.
    steps = reversed(run.steps[-8:]) if live else run.steps
    rows = [_step_row(step, run.advisory_review, live=live) for step in steps]
    return _progress_table(rows, live=live, stage_header=t("阶段", "Stage"))


def build_agent_progress(run: AgentRun, latest_page: SearchPage | None = None) -> Group:
    """Build the transient live view shown while the Agent is still running."""
    grid = _step_table(run, live=True)
    if run.error or run.state.value == "failed":
        title, tone = t("智能体已停止", "Agent stopped"), _FAILED
    elif run.state.value == "completed":
        title, tone = t("智能体已完成", "Agent completed"), _SUCCESS
    else:
        title, tone = t("智能体实时执行中", "Agent running"), _ACCENT
    if len(run.steps) > 1:
        title += t(f" · 最近 {min(8, len(run.steps))} 步，最新在前", " · Newest first")
    items: list[Any] = [_task_panel(grid, title, tone=tone)]
    if run.selection:
        items.append(_selection_panel(run.selection))
    if run.queries:
        items.append(
            _task_panel(
                _agent_query_table(run, compact=True),
                title=(
                    f"{t('查询策略', 'Queries')} · {len(run.queries)} · "
                    f"{t(f'当前去重资产 {run.result_count:,} 条', f'Unique assets · {run.result_count:,}')}"
                ),
            )
        )
    elif run.query:
        items.append(
            _panel(
                Text.assemble(
                    (t("FOFA 语句", "FOFA query"), "bold"), "  ", _plain(run.query), "\n",
                    (t("当前已接收", "Received"), "bold"), f"  {run.result_count:,}",
                ),
                border_style=_FRAME,
            )
        )
    if latest_page and latest_page.records:
        page = latest_page.model_copy(update={"records": latest_page.records[-8:]})
        items.append(
            _task_panel(
                build_asset_table(page, display_rows=8),
                title=t(f"本页最新资产 · 累计 {run.result_count:,} 条", f"Latest rows · {run.result_count:,} total"),
            )
        )
    elif run.assets:
        page = _agent_asset_page(run, tail=8)
        items.append(
            _task_panel(
                build_asset_table(page, display_rows=8),
                title=t(f"最新资产 · 累计 {run.result_count:,} 条", f"Latest assets · {run.result_count:,} total"),
            )
        )
    return Group(*items)


def _render_execution_review(run: AgentRun) -> None:
    """Keep actual usage separate from the original plan, rows shown and billing."""
    counts = execution_counts(run.query_execution)
    labels = execution_labels(counts, language())
    notice = execution_notice(counts, language())
    if not labels and not notice:
        return
    lines = []
    if labels:
        width = max(cell_len(label) for label, _ in labels)
        stacked = width + 2 + max(cell_len(value) for _, value in labels) > console.width - 4
        for label, value in labels:
            gap = "\n" if stacked else " " * (width + 2 - cell_len(label))
            lines.append(Text.assemble((label, _MUTED), gap, (value, "bold")))
    if notice:
        lines.append(Text(notice, style=_PENDING))
    console.print(_task_panel(Group(*lines), t("执行与上限", "Usage and limits")))


def render_agent(run: AgentRun) -> None:
    failed = run.error is not None or run.state.value == "failed"
    state_style = _FAILED if failed else _SUCCESS if run.state.value == "completed" else _ACCENT
    grid = _step_table(run, live=False)
    state = _agent_state_label("failed" if failed else run.state.value)
    if not failed and execution_counts(run.query_execution).get("skipped"):
        state, state_style = t("策略执行不完整", "Gaps in execution"), _PENDING
    console.print(_task_panel(grid, f"{t('智能体', 'Agent')} · {state}", tone=state_style))
    if run.selection:
        render_selection_plan(run.selection)
    if run.action.value == "host_query" and run.result_data:
        render_host(run.result_data, liveness=run.liveness)
    elif run.action.value == "stat_query" and run.result_data:
        render_stats(run.result_data, run.query or "")
    if run.queries and run.action.value != "stat_query":
        preflight = (
            (run.error or {}).get("stage") == "constraint_validation"
            and not run.result_count and not any(q.pages or q.available_count is not None for q in run.queries)
        )
        if preflight:
            title = t(f"已规划 {len(run.queries)} 条 · 未执行资产查询",
                      f"{len(run.queries)} planned · No asset queries executed")
        else:
            title = (
                f"{t('FOFA 多维查询策略', 'FOFA queries')} · {len(run.queries)} · "
                f"{t(f'去重结果 {run.result_count:,} 条', f'{run.result_count:,} unique')}"
            )
        console.print(_task_panel(_agent_query_table(run, compact=preflight), title=title))
    elif run.query:
        console.print(
            _panel(
                Text.assemble(
                    (t("FOFA 语句", "FOFA query"), "bold"), "\n", _plain(run.query), "\n\n",
                    (t("结果数", "Results"), "bold"), f"  {run.result_count:,}",
                ),
                border_style=_FRAME,
            )
        )
    if run.website_candidates:
        console.print(
            _panel(
                _website_candidate_table(run),
                title=(
                    "[bold magenta]"
                    + t(
                        f"网站候选清单 · {len(run.website_candidates)} 个",
                        f"Website candidates · {len(run.website_candidates)}",
                    )
                    + "[/]"
                ),
                subtitle=t(
                    "网站关联强度与单项服务归属分开评估",
                    "Site association and service ownership are assessed separately",
                ),
                border_style="magenta",
            )
        )
        if note := attribution_note(run, language()):
            console.print(Text(note, style=_MUTED))
    if run.assets:
        page = _agent_asset_page(run)
        shown = len(run.assets)
        title = t(
            f"查询到的资产候选 · 展示 {shown:,} / {run.result_count:,} 条",
            f"Assets · showing {shown:,} / {run.result_count:,}",
        )
        _print_asset_tables(page, shown, title)
        counts = grade_counts(run)
        review = [
            f"{grade.label(language())} {counts[key]:,}"
            for key, grade in GRADES.items()
            if key in {"hypothesis", "recall"} and counts.get(key)
        ]
        if review:
            console.print(" · ".join([*review, t("归属线索仍需核对", "Check the ownership evidence")]), style=_PENDING)
        if run.assets_truncated:
            console.print(
                "[dim]"
                + t(
                    f"终端结果为前 {shown:,} 条预览；本次查询实际返回 {run.result_count:,} 条。",
                    f"The terminal shows the first {shown:,} rows. This query returned {run.result_count:,}.",
                )
                + "[/]"
            )
    _render_execution_review(run)
    if run.summary:
        console.print(_summary_panel(run.summary, source="model" if run.uses_model_summary() else run.summary_source))
    if run.error:
        render_error(
            run.error.get("code", "agent_error"),
            run.error.get("message", t("智能体执行失败", "The agent run failed.")),
            hint=run.error.get("hint"),
        )
        return
    if not run.shows_scan_decision():
        return
    decision = Table.grid(padding=(0, 2))
    decision.add_column(style="bold cyan")
    decision.add_column()
    decision.add_row(t("用户要求扫描", "User requested a scan"), t("是", "Yes") if run.scan_requested_by_user else t("否", "No"))
    decision.add_row(t("AI 建议扫描（参考）", "AI scan advice (advisory)"), t("是", "Yes") if run.scan_recommended else t("否", "No"))
    if run.scan_requested_by_user:
        decision_en = (
            "User instruction takes priority; prepare plan approval" if run.scan_targets
            else "User requested a scan; no valid targets are available"
        )
        decision.add_row(t("最终决策", "Final decision"), t(
            "用户指令优先，进入方案确认" if run.scan_targets else "用户要求扫描，当前没有有效候选目标",
            decision_en,
        ))
    if getattr(run, "scan_scope_note", ""):
        decision.add_row(t("扫描范围", "Scan scope"), run.scan_scope_note)
    decision.add_row(t("判断理由", "Reason"), run.scan_reason or "-")
    decision.add_row(t("候选目标", "Candidate targets"), f"{len(run.scan_targets):,}")
    decision.add_row(
        t(f"模板 ID（{len(run.scan_template_ids)}）", f"Template IDs ({len(run.scan_template_ids)})"),
        ", ".join(run.scan_template_ids) or "-",
    )
    decision.add_row(t("严重级别", "Severities"), ", ".join(run.scan_severities))
    console.print(_panel(decision, title=f"[bold]{t('扫描决策（尚未执行）', 'Scan decision (not run yet)')}[/]", border_style="yellow"))


def render_scan_approval(
    *,
    targets: list[str],
    template_ids: list[str],
    severities: list[str],
    reason: str,
    all_templates: bool = False,
    all_severities: bool = False,
) -> None:
    preview = "\n".join(f"  • {_cell(target, 100)}" for target in targets[:8])
    if len(targets) > 8:
        preview += f"\n  … 以及另外 {len(targets) - 8:,} 个目标"
    template_scope = "ALL（全部已安装模板）" if all_templates else ", ".join(template_ids)
    severity_scope = "ALL（全部严重级别）" if all_severities else ", ".join(severities)
    scope_warning = (
        "\n[bold red]范围警告：ALL 会运行当前 Nuclei 安装可加载的完整模板集合；耗时、请求量和潜在影响都会显著增加。[/]\n"
        if all_templates
        else ""
    )
    body = (
        f"[bold]AI 判断：[/]{reason or '-'}\n"
        f"[bold]目标数量：[/]{len(targets):,}\n"
        f"[bold]模板范围：[/]{template_scope}\n"
        f"[bold]严重级别：[/]{severity_scope}\n"
        f"{scope_warning}\n"
        f"[bold]目标预览[/]\n{preview}"
    )
    console.print(
        _panel(
            body,
            title="[bold yellow]⚠ Nuclei 执行审批[/]",
            subtitle="确认令牌仅绑定以上目标、模板范围、级别范围与有效期",
            border_style="yellow",
        )
    )


_SEVERITY_STYLE = {
    "critical": "bold red",
    "high": "red",
    "medium": "yellow",
    "low": "cyan",
    "info": "dim",
    "unknown": "white",
}


def _severity_label(name: str) -> str:
    labels = {
        "critical": t("严重", "Critical"),
        "high": t("高危", "High"),
        "medium": t("中危", "Medium"),
        "low": t("低危", "Low"),
        "info": t("信息", "Info"),
        "unknown": t("未知", "Unknown"),
    }
    return labels.get(name, name)


def build_nuclei_progress(
    event: NucleiProgressEvent | None,
    *,
    target_count: int,
    template_ids: list[str] | None = None,
) -> Panel:
    grid = Table.grid(padding=(0, 2))
    grid.add_column(style="bold cyan", no_wrap=True)
    grid.add_column()
    loaded = event.loaded_targets if event and event.loaded_targets is not None else target_count
    grid.add_row("扫描目标", f"{loaded:,} 个")
    if event and event.loaded_templates is not None:
        grid.add_row("已加载模板", f"{event.loaded_templates:,} 个")
    elif template_ids:
        grid.add_row("模板 ID", ", ".join(template_ids))
    grid.add_row("已发现命中", f"{event.findings if event else 0:,} 条")
    grid.add_row("已运行", f"{event.elapsed_seconds if event else 0:.0f} 秒")
    percent = event.percent if event else None
    grid.add_row("请求进度", f"{percent:.1f}%" if percent is not None else "等待引擎统计（不估算百分比）")
    requests = event.requests if event else None
    total = event.total_requests if event else None
    grid.add_row("已发请求", f"{requests:,} / {total:,}" if requests is not None and total is not None else str(requests or 0))
    grid.add_row("速率 / 错误", f"{event.rps or 0:g} req/s · {event.errors or 0} 错误" if event else "等待统计")
    grid.add_row("最新日志", _cell(event.line if event else "正在启动 Nuclei…", 100))
    return _panel(grid, title="[bold yellow]Nuclei 扫描进行中[/]", subtitle="Esc / Ctrl+C 停止扫描并返回", border_style="yellow")


def render_scan_selection(audit: dict) -> None:
    table = Table("目标", "决定", "理由", expand=True, header_style="bold cyan")
    labels = {"keep": ("保留", "green"), "exclude": ("排除", "yellow"), "duplicate": ("重复", "dim")}
    for row in audit.get("decisions", []):
        label, style = labels[row["action"]]
        table.add_row(Text(row["target"]), Text(label, style=style), Text(row["reason"]))
    console.print(_panel(table, title=f"AI 扫描筛选 · {audit['input_count']} → {audit['selected_count']} 个目标", border_style="cyan"))


def render_nuclei_results(result: NucleiScanResult, *, preview: int = 20) -> None:
    for warning in result.warnings:
        console.print(Text(warning, style="yellow"))
    summary = Table.grid(padding=(0, 2))
    summary.add_column(style="bold cyan", no_wrap=True)
    summary.add_column()
    summary.add_row("扫描目标", f"{(result.loaded_targets or result.target_count):,} 个")
    summary.add_row("命中条数", f"{len(result.findings):,} 条")
    summary.add_row("涉及站点", f"{result.host_count:,} 个")
    summary.add_row("耗时", f"{result.duration_seconds:.1f}s")
    if result.severity_counts:
        summary.add_row(
            "严重级别",
            "  ".join(
                f"[{_SEVERITY_STYLE.get(name, 'white')}]{_severity_label(name)} {count:,}[/]"
                for name, count in result.severity_counts.items()
            ),
        )
    title = "[bold green]✓ Nuclei 扫描完成[/]" if result.findings else "[bold green]✓ Nuclei 扫描完成 · 未发现命中[/]"
    console.print(_panel(summary, title=title, subtitle=result.headline(), border_style="green"))

    grouped = result.grouped()
    if grouped:
        table = Table(
            box=box.SIMPLE_HEAVY,
            header_style="bold cyan",
            row_styles=["", "dim"],
            expand=True,
            show_lines=False,
        )
        table.add_column("级别", no_wrap=True)
        table.add_column("站点", overflow="fold", min_width=24)
        table.add_column("检测项", overflow="fold")
        table.add_column("命中详情", overflow="fold", ratio=2)
        for hit in grouped[:preview]:
            style = _SEVERITY_STYLE.get(hit.severity, "white")
            details = ", ".join(hit.details) if hit.details else f"{hit.count} 条命中"
            table.add_row(
                f"[{style}]{_severity_label(hit.severity)}[/]",
                hit.target,
                hit.name or hit.template_id,
                _cell(details, 80),
            )
        extra = f" · 仅展示前 {preview:,} 个站点" if len(grouped) > preview else ""
        console.print(_panel(table, title=f"[bold]命中站点汇总 · {len(grouped):,} 个{extra}[/]", border_style="cyan"))
    if result.summary_path:
        console.print(f"[bold green]✓ 可读摘要：[/][cyan]{result.summary_path}[/]")
    console.print(f"[dim]原始 JSONL：{result.artifact}[/]")


def render_error(
    code: str,
    message: str,
    alternatives: list[str] | None = None,
    *,
    hint: str | None = None,
) -> None:
    config_path = config_write_path()
    hints = {
        "auth_failed": t(
            "FOFA 拒绝了当前密钥。程序优先使用环境变量 FOFA_API_KEY / FOFA_KEY，"
            "它会覆盖 config/settings.yaml。请对照 fofa.info 个人中心的 API Key，更新 shell 配置后重新打开终端。",
            "FOFA rejected the key. FOFA_API_KEY / FOFA_KEY override config/settings.yaml. "
            "Copy the key from the fofa.info account page, update the shell, and open a new terminal.",
        ),
        "quota_exhausted": t(
            "FOFA 查询额度不足，请检查账号用量或降低查询预算。",
            "The FOFA query quota is used up. Check the account or lower the query budget.",
        ),
        "permission_denied": t(
            "当前账号无权使用请求字段。FofaMap 不会静默降级，请确认替代字段后重试。",
            "This account cannot use the requested fields. FofaMap will not drop them silently.",
        ),
        "rate_limited": t(
            "触发 FOFA 限速；客户端已完成安全重试，请稍后再试或降低速率。",
            "FOFA rate-limited the request. Safe retries are finished; wait or lower the rate.",
        ),
        "invalid_query": t("请检查 FOFA 查询语法、引号与括号。", "Check the FOFA query syntax, quotes, and parentheses."),
        "transport_error": t(
            "网络或 FOFA 服务暂时不可用，请检查连接后重试。",
            "The network or FOFA is temporarily unavailable. Check the connection and retry.",
        ),
        "model_provider_not_configured": t(
            f"运行 `fofamap init`（也兼容 `python fofamap.py -init`）配置 AI 提供商。配置文件位置：{config_path}",
            f"Run `fofamap init` to configure an AI provider. Config file: {config_path}",
        ),
        "model_auth_failed": t(
            f"AI API 密钥无效、过期或未配置。运行 `fofamap init` 重新填写，或检查环境变量/系统钥匙串。配置文件：{config_path}",
            f"The AI API key is missing, expired, or rejected. Run `fofamap init` again. Config file: {config_path}",
        ),
        "model_not_found": t(
            "检查模型 ID、接口地址和协议；Ollama/LM Studio 还需确认服务已启动且模型已安装。",
            "Check the model ID, API address, and protocol. For Ollama or LM Studio, confirm the service and model are installed.",
        ),
        "model_transport_error": t(
            "检查网络、代理和接口地址；使用 Ollama/LM Studio 时确认本地服务端口可访问。",
            "Check the network, proxy, and API address. For Ollama or LM Studio, confirm the local port is reachable.",
        ),
        "model_rate_limited": t(
            "模型额度或速率已用尽，请检查供应商账户或 Token Plan 配额后重试。",
            "The model quota or rate is exhausted. Check the provider account and retry.",
        ),
        "model_request_error": t(
            "检查模型能力、上下文限制、接口协议与请求参数。",
            "Check the model capabilities, context limit, protocol, and request parameters.",
        ),
        "model_response_error": t(
            "模型未返回有效结构化结果，请更换支持结构化输出的模型或检查接口协议。",
            "The model did not return valid structured output. Use a model that supports it, or check the protocol.",
        ),
        "model_structured_output_error": t(
            "模型未返回有效结构化结果，请更换支持结构化输出的模型或检查接口协议。",
            "The model did not return valid structured output. Use a model that supports it, or check the protocol.",
        ),
        "model_credential_not_allowed": t(
            "服务端智能体使用标准 API 密钥；订阅模型应由官方宿主通过 MCP 调用。",
            "The server agent uses a standard API key. Subscription models should be called by the official host through MCP.",
        ),
    }
    body = Text()
    body.append(_plain(message), style="bold red")
    default_hint = hints.get(code)
    selected_hint = " ".join(dict.fromkeys(part for part in (hint, default_hint) if part)) or None
    if selected_hint:
        body.append("\n" + t("如何修复：", "How to fix: "), style="yellow").append(_plain(selected_hint))
    if alternatives:
        body.append("\n" + t("可用替代字段：", "Alternative fields: "), style="yellow").append(_plain(", ".join(alternatives)))
    title = Text(f"{t('错误', 'Error')} · {_plain(code)}", style="bold red")
    console.print(_panel(body, title=title, border_style="red"))
