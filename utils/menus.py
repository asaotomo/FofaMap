"""Interactive navigation. Only the current session remembers the page and focus."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import TYPE_CHECKING

from prompt_toolkit.utils import get_cwidth
from questionary import Choice, Separator

from utils import prompts
from utils.i18n import t

if TYPE_CHECKING:
    from config import Config

# Each entry consists of a stable action, a short label and an optional detail.
Row = tuple[str, str, str]
Page = tuple[str, list[Row]]
PARENT = {"more": "home", "reference": "home", "settings": "home", "preferences": "settings", "maintenance": "settings"}
READ_ONLY = {"account", "models", "fields"}


def _pages(config: Config) -> dict[str, Page]:
    """Translate on each visit so changes to language or defaults take effect immediately."""
    language = "English" if config.system.language == "en" else "中文"
    fields = t("智能选择", "Smart") if config.search.smart_fields else t("固定字段", "Fixed")
    alive = t("开启", "On") if config.fast_check.check_alive else t("关闭", "Off")
    pages = config.search.end_page
    size = config.search.size
    return {
        "home": (
            t("主菜单", "Main menu"),
            [
                ("", t("查询与分析", "Search & analysis"), ""),
                ("agent", t("AI 任务助手", "AI assistant"), t("描述任务，生成报告", "Task analysis and reports")),
                ("search", t("资产搜索", "Asset search"), t("FOFA 语句或自然语言", "FOFA or natural language")),
                ("host", t("主机详情", "Host details"), t("IP 或域名", "IP address or domain")),
                ("stats", t("分布统计", "Statistics"), t("按端口、地区等汇总", "Group by port or region")),
                ("more", t("更多查询方式", "More searches"), t("批量查询、图标反查", "Batch and favicon")),
                ("", t("管理与帮助", "Manage & help"), ""),
                ("schedule", t("计划任务", "Schedules"), t("任务、执行记录与报告", "Tasks, history and reports")),
                ("reference", t("查询参考", "Reference"), t("应用指纹、字段说明", "App rules and field guide")),
                ("settings", t("设置与维护", "Settings"), t("账号、模型与偏好", "Account, models and defaults")),
            ],
        ),
        "more": (
            t("更多查询方式", "More searches"),
            [
                ("batch", t("批量查询", "Batch queries"), t("从 TXT 文件读取", "Read a TXT file")),
                ("icon", t("网站图标反查", "Favicon search"), t("输入网站地址", "Website URL")),
            ],
        ),
        "reference": (
            t("查询参考", "Reference"),
            [
                ("rules", t("应用指纹规则库", "App fingerprints"), t("查看并选取规则", "Browse app rules")),
                ("fields", t("返回字段说明", "Field guide"), t("字段含义与会员权限", "Fields and membership limits")),
            ],
        ),
        "settings": (
            t("设置与维护", "Settings"),
            [
                ("", t("FOFA 账号", "FOFA account"), ""),
                ("account", t("账号状态", "Account status"), t("查看会员、权限与额度", "Membership and quota")),
                ("credentials", t("修改账号与密钥", "Edit account"), t("邮箱与 API Key", "Email and API key")),
                ("", t("AI 模型", "AI models"), ""),
                ("models", t("模型状态", "Model status"), t("查看接口与模型列表", "Endpoints and model catalog")),
                ("provider", t("AI 模型配置", "Model setup"), t("选择服务商与模型", "Provider and model")),
                ("", t("偏好与维护", "Preferences and maintenance"), ""),
                ("language", t("界面语言 / Language", "Interface language / 语言"), language),
                ("field_preferences", t("默认返回字段", "Returned fields"), fields),
                ("preferences", t("使用偏好", "Preferences"), t("查询、导出与检测", "Search, export and checks")),
                ("maintenance", t("配置向导与更新", "Setup and updates"), t("重新配置、程序与组件", "Setup, app and components")),
            ],
        ),
        "preferences": (
            t("使用偏好", "Preferences"),
            [
                (
                    "query_defaults",
                    t("查询默认值", "Query defaults"),
                    t(f"最多 {pages} 页，每页 {size} 条", f"Max pages: {pages} · Rows per page: {size}"),
                ),
                (
                    "export_defaults",
                    t("导出设置", "Export settings"),
                    f"{config.system.export_format.upper()} · " + t("目录与合并", "Folder and merge"),
                ),
                ("check_defaults", t("检测偏好", "Check settings"), t(f"主动连接目标 · {alive}", f"Connect to targets · {alive}")),
            ],
        ),
        "maintenance": (
            t("配置向导与更新", "Setup and updates"),
            [
                ("", t("配置向导", "Setup"), ""),
                ("setup", t("账号与模型向导", "Guided setup"), t("重新配置登录信息与模型", "Account and AI model")),
                ("init", t("完整初始化", "Advanced setup"), t("语言、账号与全部默认值", "Language, account and defaults")),
                ("", t("程序与组件", "Application and components"), ""),
                ("update_app", t("检查 FofaMap 更新", "FofaMap updates"), t("检查正式版本", "Check stable releases")),
                ("update_nuclei", t("Nuclei 组件", "Nuclei component"), t("引擎与模板", "Engine and templates")),
            ],
        ),
    }


def _choices(rows: list[Row], back: str, width: int, *, home: bool) -> list[Choice]:
    # Questionary reserves three cells for the pointer and three for the shortcut.
    room = max(1, width - 7)
    labels = []
    for key, label, _ in rows:
        if key == "language" and get_cwidth(label) > room:
            label = t("语言 / Language", "Language / 语言")
        if key == "maintenance" and get_cwidth(label) + 2 > room:
            label = t("向导与更新", "Setup & updates")
        labels.append(label + (" ›" if key in PARENT or key == "schedule" else ""))
    column = max(get_cwidth(label) for label, (key, _, _) in zip(labels, rows, strict=True) if key) + 3
    full_width = column + max(get_cwidth(detail) for _, _, detail in rows)
    show_details = full_width <= room
    # Align each group's rule with the shortcut and the end of the longest row.
    rule_width = min(room + 3, full_width + 3 if show_details else column + 8)
    choices = []
    number = 1
    for label, (key, _, detail) in zip(labels, rows, strict=True):
        if not key:
            if get_cwidth(label) <= room:
                choices.append(Separator(label + " " + "─" * max(2, rule_width - get_cwidth(label) - 1)))
            continue
        if detail and (show_details or key in {"language", "field_preferences"}) and column + get_cwidth(detail) <= room:
            label += " " * (column - get_cwidth(label)) + detail
        shortcut = "d" if key == "delete" else str(number)
        choices.append(Choice(label, key, shortcut_key=shortcut))
        number += 1
    choices.append(Choice(back, "exit" if home else "back", shortcut_key="0"))
    return choices


def choose_menu(title: str, rows: list[Row], width: int, *, parent_title: str | None, default: str | None) -> str | None:
    """Show a single numbered menu. Shortcuts move the cursor, Enter confirms."""
    if parent_title:
        back = t(f"返回{parent_title}", f"Back to {parent_title}")
        if get_cwidth(back) > width - 7:
            back = t("返回上一级", "Back")
        trail = f"{parent_title} › {title}"
        if get_cwidth(trail) + 20 < width:
            title = trail
        hint = t("↑↓ 或数字定位 · 回车确认 · Esc 返回", "↑↓ or number · Enter to confirm · Esc back")
    else:
        back = t("退出", "Exit")
        hint = t("↑↓ 或数字定位 · 回车确认 · Esc 退出", "↑↓ or number · Enter to confirm · Esc exit")
    if get_cwidth(title + hint) + 5 >= width:
        hint = t("↑↓ 数字 ↵", "↑↓ # ↵")
    if get_cwidth(title + hint) + 4 > width:
        hint = "↵"
    return prompts.select(
        title,
        choices=_choices(rows, back, width, home=not parent_title),
        default=default,
        instruction=hint,
        qmark="›",
        pointer="❯",
        use_shortcuts=True,
        show_back=False,
        erase_when_done=True,
    ).ask()


@dataclass
class Navigation:
    page: str = "home"
    focus: dict[str, str] = field(default_factory=dict)

    def choose(self, config: Config, width: int) -> str | None:
        pages = _pages(config)
        while True:
            title, rows = pages[self.page]
            parent = PARENT.get(self.page)
            choice = choose_menu(title, rows, width, parent_title=pages[parent][0] if parent else None, default=self.focus.get(self.page))
            if choice in (None, "back"):
                if not parent:
                    return None
                self.page = parent
                continue
            if choice == "exit":
                return None
            self.focus[self.page] = choice
            if choice not in PARENT:
                return choice
            self.page = choice
