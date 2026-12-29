"""FofaMap 命令行：完整保留 2.0 交互模型，面向人工操作。"""

from __future__ import annotations

import asyncio
import inspect
import ipaddress
import json
import os
import re
import secrets
import subprocess
import sys
import tempfile
import time
from collections.abc import AsyncIterator
from contextlib import aclosing, nullcontext
from datetime import datetime
from pathlib import Path
from typing import Any

import rich_click as click
import yaml
from rich.live import Live
from rich.text import Text

from config import load_config, settings
from core.advisories import advisory_only_request
from core.client import FofaClient
from core.evidence import GRADES, UNGRADED
from core.exporter import StreamingXlsxWorkbook, export_pages, records_to_pages
from core.field_selection import AISelection, SelectionPolicy
from core.fields import field_catalog, with_index_status
from core.liveness import LivenessRun, liveness_intent
from core.models import AssetRecord, FofaError, SearchPage, SearchRequest
from core.public_data import public_account, public_agent_run
from core.showcase import SHOWCASE_PROMPTS, SHOWCASE_PROMPTS_EN
from core.version import VERSION
from utils.cli_ui import (
    build_agent_progress,
    build_nuclei_progress,
    console,
    print_banner,
    render_account,
    render_account_setup,
    render_agent,
    render_error,
    render_field_catalog,
    render_host,
    render_nuclei_results,
    render_query_overview,
    render_run_switches,
    render_run_usage,
    render_scan_approval,
    render_search_page,
    render_search_summary,
    render_selection_plan,
    render_stats,
    section,
)
from utils.helpers import IconHashCalculator, insert_alive_status_field
from utils.i18n import language, set_language, t
from utils.logger import logger
from utils.menus import READ_ONLY, Navigation
from utils.stdio import configure_windows_stdio

configure_windows_stdio()
set_language(settings.system.language)

click.rich_click.TEXT_MARKUP = "rich"
click.rich_click.OPTIONS_PANEL_TITLE = t("选项", "Options")
click.rich_click.ARGUMENTS_PANEL_TITLE = t("参数", "Arguments")
click.rich_click.COMMANDS_PANEL_TITLE = t("命令", "Commands")
click.rich_click.ERRORS_PANEL_TITLE = t("错误", "Error")
click.rich_click.ABORTED_TEXT = t("已中止。", "Aborted.")
click.rich_click.DEFAULT_STRING = t(r"\[默认值：{}]", r"\[default: {}]")
_OPTION_GROUPS = [
    {
        "name": t("🤖 智能体集成", "🤖 Agent integrations"),
        "options": [
            "--agent",
            "--scope",
            "--export-skill",
            "--import-skill",
            "--check-stale",
            "--list",
            "--uninstall",
            "--dry-run",
            "--server-command",
            "--project-root",
            "--force",
        ],
    },
    {
        "name": t("🔮 查询与分析", "🔮 Search and analysis"),
        "options": [
            "--ai-query",
            "--query",
            "--host-query",
            "--count-query",
            "--icon-query",
            "--icon-file",
            "--bat-query",
            "--rule",
        ],
    },
    {
        "name": t("⚙️ 范围、字段与过滤", "⚙️ Scope, fields and filters"),
        "options": [
            "--query-fields",
            "--smart-fields",
            "--ai-fields",
            "--field-intent",
            "--pages",
            "--size",
            "--max-records",
            "--batch-group-size",
            "--full",
            "--dedupe-by",
            "--key-word",
            "--include",
            "--check-alive",
        ],
    },
    {
        "name": t("💾 显示与导出", "💾 Display and export"),
        "options": [
            "--outfile",
            "--outdir",
            "--export-format",
            "--save",
            "--display-rows",
            "--output-format",
            "--json",
        ],
    },
    {
        "name": t("🛡️ 扫描、报告与兼容", "🛡️ Scans, reports and compatibility"),
        "options": [
            "--nuclei",
            "--nuclei-id",
            "--severity",
            "--scan-max-targets",
            "--report",
            "--report-file",
            "--report-lang",
            "--batch",
            "--update",
            "--update-nuclei",
            "--help",
        ],
    },
]
click.rich_click.OPTION_GROUPS = {"fofamap.py": _OPTION_GROUPS, "fofamap": _OPTION_GROUPS}


_SUPPORT_LABELS = {
    "native": ("原生", "Native"),
    "compatibility": ("兼容层", "Compatibility layer"),
    "tools-only": ("仅工具", "Tools only"),
    "tools-resources": ("工具与资源", "Tools and resources"),
    "compatible-bundle": ("兼容包", "Compatible bundle"),
    "claude-compatible-plugin": ("Claude 兼容插件", "Claude-compatible plugin"),
    "native-plugin": ("原生插件", "Native plugin"),
    "extension-required": ("需桥接扩展", "Bridge extension required"),
    "manual-import": ("手动导入", "Manual import"),
    "portable": ("便携 Skill", "Portable Skill"),
}


def _support_label(value: str) -> str:
    return t(*_SUPPORT_LABELS[value]) if value in _SUPPORT_LABELS else value


def _integration_change(value: str) -> str:
    """Translate only the managed action verb. Keep commands, paths and identifiers intact."""
    action, separator, detail = value.partition(" ")
    if not separator or language() == "en":
        return value
    labels = {
        "backup": "备份", "unchanged": "无变化", "write": "写入", "absent": "不存在",
        "remove": "移除", "replace": "替换", "install": "安装", "run": "运行",
    }
    return labels.get(action, action) + separator + detail


def _fields(value: str | None) -> list[str]:
    return [item.strip() for item in (value or settings.search.fields).split(",") if item.strip()]


def _deepseek_planner_profile():
    """Return the planner profile only when it uses the official DeepSeek API."""
    planner = settings.routing.planner or settings.routing.default
    profile = settings.providers.get(planner) if planner else None
    if profile is None:
        return None
    from utils.model_setup import deepseek_search_supported

    return profile if deepseek_search_supported(planner, str(profile.base_url or "")) else None


def _deep_search_enabled(options: dict[str, Any]) -> bool:
    profile = _deepseek_planner_profile() if options.get("ai_query") else None
    if profile is None:
        return False
    override = options.get("deepseek_search")
    return bool(profile.search_enabled if override is None else override)


def _run_switch_flags(options: dict[str, Any]) -> dict[str, bool]:
    from core.agent import user_authorized_scan

    requested = user_authorized_scan(str(options.get("ai_query") or ""))
    return {
        "ai": bool(options.get("ai_query")) and not options.get("_planning_only", False),
        "check_alive": bool(options.get("check_alive")),
        "deep_search": _deep_search_enabled(options),
        "smart_fields": _use_smart_fields(options),
        "nuclei": bool(options.get("nuclei")) or requested,
        "scan_ai_dedupe": (bool(options.get("nuclei")) or requested) and (
            settings.system.scan_ai_dedupe if options.get("scan_ai_dedupe") is None else bool(options["scan_ai_dedupe"])
        ),
    }


def _use_smart_fields(options: dict[str, Any]) -> bool:
    if options.get("ai_fields") or options.get("smart_fields") is True:
        return True
    if options.get("smart_fields") is False:
        return False
    if options.get("query_fields"):
        return False
    return bool(options.get("ai_query")) or settings.search.smart_fields


def _has_task(options: dict[str, Any]) -> bool:
    return bool(
        options.get("cmd")
        or options.get("query")
        or options.get("host_query")
        or options.get("count_query")
        or options.get("ai_query")
        or options.get("icon_query")
        or options.get("icon_file")
        or options.get("bat_query")
        or options.get("init_mode")
        or options.get("update")
        or options.get("update_nuclei")
        or options.get("setup_if_needed")
        or options.get("setup")
    )


def _query_uses_ai_planning(options: dict[str, Any]) -> bool:
    """Only explicit AI flags send -q through model tool planning; plain -q stays manual."""
    return bool(options.get("ai_fields") or options.get("ai_query"))


AGENT_PROMPT_EXAMPLES: tuple[str, ...] = SHOWCASE_PROMPTS
AGENT_PROMPT_EXAMPLES_EN: tuple[str, ...] = SHOWCASE_PROMPTS_EN
_PROMPT_DECKS: dict[tuple[str, tuple[str, ...]], dict[str, object]] = {}


def _random_prompt_example(examples: tuple[str, ...] | None = None) -> str:
    """Show a random official example, covering the whole pool before repeating.

    Successive prompts in one session never show the same text twice in a row.
    The deck is reshuffled after every full cycle, so repeated visits to the
    request form keep rotating across the verified capability scenarios.
    """
    import random

    if language() == "en":
        pool, prefix, language_code = AGENT_PROMPT_EXAMPLES_EN, "For example: ", "en"
    else:
        pool, prefix, language_code = (AGENT_PROMPT_EXAMPLES if examples is None else examples), "例如：", "zh"
    options = tuple(dict.fromkeys(pool))
    if not options:
        return ""
    key = (language_code, options)
    state = _PROMPT_DECKS.get(key)
    remaining = list(state.get("remaining", [])) if state else []
    last = state.get("last") if state else None
    if not remaining:
        remaining = list(options)
        random.shuffle(remaining)
        if len(remaining) > 1 and remaining[0] == last:
            remaining[0], remaining[-1] = remaining[-1], remaining[0]
        state = {"remaining": remaining, "last": last}
        _PROMPT_DECKS[key] = state
    choice = remaining.pop(0)
    state["remaining"] = remaining
    state["last"] = choice
    return f"{prefix}{choice}"


def _wizard(options: dict[str, Any], navigation: Navigation | None = None) -> dict[str, Any] | None:
    """Collect a task without carrying draft answers into a later visit."""
    from questionary import Choice, Style

    from utils import prompts as questionary

    hint_style = Style([("instruction", "fg:#8b93a7 italic nobold")])
    mode = (navigation or Navigation()).choose(settings, console.width)
    if mode is None:
        console.print(f"[dim]{t('已退出。', 'Exited.')}[/]")
        return None
    if mode == "schedule":
        options.update(cmd="schedule", schedule_action="menu")
        return options
    if mode in READ_ONLY or mode in _SETTINGS_ACTIONS:
        options["cmd"] = mode
        return options
    options["_wizard_choice_made"] = True
    if mode == "rules":
        from core.rules import search_rules

        keyword = questionary.text(
            t(
                "搜索规则库（应用 / OA / 中间件，回车列出常用）：",
                "Search the rule library (app, OA, middleware; Enter lists common rules):",
            ),
            default="",
        ).ask()
        if keyword is None:
            return None
        matches = search_rules(keyword or "", limit=80)
        if not matches:
            console.print(
                f"[yellow]{t('没有匹配的内置规则。完整规则列表：', 'No bundled rule matched. Full list: ')}https://fofa.info/library[/]"
            )
            return None
        picked = questionary.select(
            t("选择一条官方 app= 规则：", "Choose an official app= rule:"),
            choices=[Choice(f"{rule.category} · {rule.name}    {rule.query}", rule.query) for rule in matches],
            qmark="›",
            pointer="❯",
        ).ask()
        if not picked:
            return None
        options["query"] = picked
        mode = "search"
    else:
        prompts = {
            "agent": (
                "ai_query",
                t("请描述需求：", "Describe your request:"),
                _random_prompt_example(),
            ),
            "search": (
                "query",
                t("请输入 FOFA 查询语句：", "Enter a FOFA query:"),
                t('例如：app="nginx" && country="CN"；需要 AI 理解自然语言时请使用 AI 任务助手或选择 AI 选列',
                  'For example: app="nginx" && country="CN"; use the AI assistant or choose AI selection for natural language'),
            ),
            "host": ("host_query", t("请输入 IP 或域名：", "IP or domain:"), t("例如：8.8.8.8", "For example: 8.8.8.8")),
            "stats": ("count_query", t("请输入统计查询语法：", "Statistics query:"), t('例如：app="redis"', 'For example: app="redis"')),
            "icon": (
                "icon_query",
                t("请输入网站 URL：", "Website URL:"),
                t("例如：https://example.com", "For example: https://example.com"),
            ),
            "batch": (
                "bat_query",
                t("请输入批量查询 TXT 文件路径：", "Path to a batch query TXT file:"),
                t("每行一条 FOFA 查询语句", "One FOFA query per line"),
            ),
        }
        key, message, instruction = prompts[mode]
        if key == "ai_query":
            instruction = instruction.strip()
        value = questionary.text(message, instruction=instruction, style=hint_style, validate=lambda text: bool(text.strip())).ask()
        if not value:
            return None
        options[key] = value.strip()
    if mode in {"search", "agent", "icon", "batch"}:
        planner = settings.routing.planner or settings.routing.default
        has_model = bool(planner and planner in settings.providers)
        choices = [
            Choice(t("智能选择（按账号等级和任务自动挑选，无需模型）", "Smart selection (membership + task, no model needed)"), "smart")
        ]
        if has_model:
            choices.append(Choice(
                t("AI 选择（按需求和账号等级选择字段与页数）", "AI selection (fields and pages by request and membership)"), "ai"
            ))
        choices.extend([
            Choice(t("使用默认固定字段", "Use configured fixed fields"), "default"),
            Choice(t("手动指定本次字段", "Choose fields for this query"), "manual"),
        ])
        field_mode = questionary.select(
            t("本次返回字段：", "Fields for this query:"),
            choices=choices,
            default="smart" if _use_smart_fields(options) else "default",
            qmark="›", pointer="❯",
        ).ask()
        if field_mode is None:
            return None
        options["smart_fields"] = field_mode in {"smart", "ai"}
        options["ai_fields"] = field_mode == "ai"
        if field_mode == "ai" and mode != "agent":
            description = questionary.text(
                t("对字段和页数有什么要求？", "What columns and how many rows do you need?"),
                instruction=t("例如：按城市整理前 150 条（可留空，将发给模型）",
                              "For example: first 150 rows by city (optional, sent to the model)"),
                style=hint_style,
            ).ask()
            if description is None:
                return None
            options["field_intent"] = description.strip()
        if field_mode == "manual":
            fields_value = questionary.text(t("返回字段：", "Returned fields:"), default=settings.search.fields).ask()
            if not fields_value:
                return None
            options["query_fields"] = fields_value
        advanced = questionary.confirm(
            t(
                "是否调整本次页数、历史数据和导出选项？",
                "Adjust this run's page limit, historical data and export options?",
            ),
            default=False,
        ).ask()
        if advanced is None:
            return None
        if advanced:
            pages_text = questionary.text(
                t(
                    "本次最多查询页数（AI 也只在该上限内选页）：",
                    "Maximum pages for this run (also caps AI selection):",
                ),
                default=str(settings.search.end_page),
                validate=lambda text: text.isdecimal() and len(text) <= 5 and 1 <= int(text) <= 10_000,
            ).ask()
            if not pages_text:
                return None
            options["pages"] = int(pages_text)
            full_value = questionary.confirm(t("查询 FOFA 历史数据？", "Include FOFA historical data?"), default=settings.search.full).ask()
            if full_value is None:
                return None
            options["full"] = full_value
            save_value = questionary.confirm(t("自动保存完整结果？", "Save the full result automatically?"), default=True).ask()
            if save_value is None:
                return None
            options["save"] = save_value
            if options["save"]:
                export_format = questionary.select(
                    t("导出格式：", "Export format:"), choices=["xlsx", "csv", "jsonl"], default=settings.system.export_format
                ).ask()
                if not export_format:
                    return None
                options["export_format"] = export_format
        deepseek_profile = _deepseek_planner_profile() if mode == "agent" and has_model else None
        if deepseek_profile is not None:
            search_default = bool(deepseek_profile.search_enabled)
            search_choice = questionary.confirm(
                t(
                    "本次允许 DeepSeek 联网搜索？（公告检索可能额外计费）",
                    "Allow DeepSeek Search? Advisory lookups may cost extra.",
                ),
                default=search_default,
            ).ask()
            if search_choice is None:
                return None
            options["deepseek_search"] = bool(search_choice)
    if mode == "stats":
        stats_fields = questionary.text(t("统计维度：", "Statistic dimensions:"), default="country,port,org").ask()
        if not stats_fields:
            return None
        options["query_fields"] = stats_fields
    if mode in {"agent", "search", "host", "icon", "batch"} and options.get("check_alive") and not options.get("_explicit_check_alive"):
        # A saved preference can otherwise cause unexpected network traffic on a later task.
        if mode == "agent" and liveness_intent(options["ai_query"]) is False:
            options["check_alive"] = False
        else:
            alive = questionary.confirm(
                t("偏好已开启存活检测。本次也允许通过 HTTP/TCP 主动连接目标吗？",
                  "Liveness checks are on in preferences. Allow direct HTTP/TCP connections to targets this time?"),
                default=True,
            ).ask()
            if alive is None:
                return None
            options["check_alive"] = alive
    if mode in {"search", "icon", "batch"}:
        nuclei = questionary.confirm(t("是否同步开启 Nuclei 漏洞扫描？", "Also prepare a Nuclei scan?"), default=False).ask()
        if nuclei is None:
            return None
        if nuclei:
            options["nuclei"] = True
    if mode == "agent" and options.get("smart_fields") is None:
        options["smart_fields"] = True
    return options


def _local_yaml_security_notice() -> str:
    if os.name == "nt":
        return t("Windows 依赖当前用户目录 ACL，无法用 POSIX 0600 表示；建议优先使用系统钥匙串或环境变量",
                 "Windows uses your account directory permissions; prefer the system keychain or environment variables")
    return t("文件将设置为仅当前用户可读写（0600）", "Only the current user may read/write this file (0600)")


_SECRET_FIELD_NAMES = {"api_key", "key", "token", "secret", "password"}
_SETTINGS_ACTIONS = {
    "init", "credentials", "provider", "query_defaults", "export_defaults", "check_defaults",
    "setup", "language", "field_preferences", "update_app", "update_nuclei",
}


def _contains_secret(value: Any) -> bool:
    if isinstance(value, dict):
        return any(str(name).lower() in _SECRET_FIELD_NAMES or _contains_secret(item) for name, item in value.items())
    if isinstance(value, list):
        return any(_contains_secret(item) for item in value)
    return False


def _save_setup_config(path: Path, data: dict[str, Any], *, allow_secrets: bool = False) -> None:
    """Persist setup data, requiring explicit opt-in before writing credentials."""
    if _contains_secret(data) and not allow_secrets:
        raise ValueError(t("配置文件不得包含密钥。请使用环境变量、系统钥匙串或容器密钥。",
                           "Do not store keys in this file. Use environment variables, the system keychain or container secrets."))
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=".fofamap-settings-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            yaml.safe_dump(data, stream, allow_unicode=True, sort_keys=False)
        # Validate the prospective document before changing a working configuration.
        try:
            load_config(temporary)
        except (ValueError, TypeError, AttributeError, yaml.YAMLError):
            raise click.ClickException(t("配置校验失败，未替换原文件。", "Invalid configuration. Original file kept.")) from None
        os.replace(temporary, path)
    finally:
        Path(temporary).unlink(missing_ok=True)


def _store_keyring(service: str, username: str, secret: str) -> bool:
    if not secret:
        return True
    try:
        import keyring

        keyring.set_password(service, username, secret)
        return True
    except Exception:
        return False


def _keyring_unavailable_reason() -> str:
    try:
        import keyring
    except ModuleNotFoundError:
        return t(
            f"当前 Python 未安装 keyring。可运行 `{sys.executable} -m pip install keyring`，或使用项目虚拟环境。",
            f"Keyring is missing. Run `{sys.executable} -m pip install keyring` or use the project's virtual environment.",
        )
    except Exception as exc:
        return t("无法加载系统钥匙串", "Cannot load the system keychain") + f" ({type(exc).__name__})"
    try:
        backend = keyring.get_keyring()
        backend_name = f"{backend.__class__.__module__}.{backend.__class__.__name__}"
        return t(f"钥匙串后端 {backend_name} 未能保存密钥。请检查系统钥匙串权限或解锁状态。",
                 f"{backend_name} could not save the key. Check permissions and make sure the keychain is unlocked.")
    except Exception as exc:
        return t("无法初始化钥匙串后端", "Cannot initialize the keychain backend") + f" ({type(exc).__name__})"


def _ask_interface_language(questionary: Any) -> str | None:
    """Ask before the rest of setup so later prompts follow the choice. Default is Chinese."""
    from questionary import Choice

    selected = questionary.select(
        "界面语言 / Interface language:",
        choices=[Choice("中文", "zh"), Choice("English", "en")],
        default=settings.system.language if settings.system.language in {"zh", "en"} else "zh",
    ).ask()
    if selected is None:
        return None
    return selected


def _interactive_init() -> int:
    """Preview the selected language inside setup only until the form is saved."""
    try:
        return _initialization_form()
    finally:
        set_language(settings.system.language)


def _initialization_form() -> int:
    from questionary import Choice

    from utils import prompts as questionary

    interface_language = _ask_interface_language(questionary)
    if interface_language is None:
        return 130
    set_language(interface_language)
    section(
        t("FofaMap 安全初始化向导", "FofaMap setup"),
        t("优先系统钥匙串，可确认写入本地 YAML", "Prefer the system keychain; write local YAML only after confirmation"),
    )
    email = questionary.text(
        t("FOFA 邮箱（当前接口可选）：", "FOFA email (optional for the current API):"),
        default=settings.fofa.email,
    ).ask()
    if email is None:
        return 130
    key = questionary.password(
        t("FOFA API 密钥（留空沿用现有凭据）：", "FOFA API key (blank keeps existing credentials):")
    ).ask()
    if key is None:
        return 130
    target, previous = _editable_document()
    provider_name = questionary.select(
        t("选择 AI 提供商", "AI provider"),
        choices=[*_provider_choices(), Choice(t("跳过，保留已有 AI 设置", "Skip and preserve AI settings"), "")],
    ).ask()
    if provider_name is None:
        return 130
    providers = previous.setdefault("providers", {})
    provider_key = ""
    provider_key_env = ""
    if provider_name:
        if os.getenv("FOFAMAP_PROVIDERS_JSON"):
            console.print(t("FOFAMAP_PROVIDERS_JSON 正在覆盖模型配置。", "FOFAMAP_PROVIDERS_JSON overrides saved models."))
            return 130
        from utils.model_setup import configure_model

        draft = configure_model(questionary, provider_name, providers.get(provider_name))
        if draft is None:
            return 130
        profile, provider_key = draft
        providers[provider_name] = profile
        provider_key_env = profile.get("api_key_env", "")
        _activate_provider(previous, provider_name)
    routing = previous.get("routing", {})
    fields = questionary.text(t("默认返回字段：", "Default returned fields:"), default=settings.search.fields).ask()
    if fields is None:
        return 130
    size_text = questionary.text(
        t("每页结果数：", "Rows per page:"),
        default=str(settings.search.size),
        validate=_int_between(1, 10_000),
    ).ask()
    if size_text is None:
        return 130
    pages_text = questionary.text(
        t("默认最多查询页数（任务中可临时调整）：", "Default page limit (adjustable per task):"),
        default=str(settings.search.end_page),
        validate=_int_between(1, 10_000),
    ).ask()
    if pages_text is None:
        return 130
    export_format = questionary.select(
        t("默认导出格式：", "Default export format:"),
        choices=["xlsx", "csv", "jsonl"],
        default=settings.system.export_format,
    ).ask()
    if export_format is None:
        return 130
    full = questionary.confirm(
        t("是否默认搜索全部历史数据？", "Search all historical data by default?"),
        default=settings.search.full,
    ).ask()
    if full is None:
        return 130
    check_alive = questionary.confirm(
        t("默认开启存活检测并主动连接目标（HTTP/TCP）？", "Enable direct HTTP/TCP liveness checks by default?"),
        default=settings.fast_check.check_alive,
    ).ask()
    if check_alive is None:
        return 130
    timeout_text = str(settings.fast_check.timeout)
    if check_alive:
        timeout_text = questionary.text(
            t("存活检测超时（秒）：", "Alive-check timeout (seconds):"),
            default=str(settings.fast_check.timeout),
            validate=_int_between(1, 60),
        ).ask()
        if timeout_text is None:
            return 130
    concurrency_text = questionary.text(
        t("异步并发数：", "Async concurrency:"),
        default=str(settings.system.concurrency),
        validate=_int_between(1, 100),
    ).ask()
    if concurrency_text is None:
        return 130
    sheet_merge = questionary.confirm(
        t("批量查询是否合并到同一个 Excel？", "Merge a batch query into one Excel file?"),
        default=settings.system.sheet_merge,
    ).ask()
    if sheet_merge is None:
        return 130
    output_dir = questionary.text(t("默认导出目录：", "Default export directory:"), default=settings.system.output_dir).ask()
    if output_dir is None:
        return 130
    config_data = {
        "fofa": {"base_url": settings.fofa.base_url, "email": email or ""},
        "search": {
            "fields": fields or settings.search.fields,
            "size": int(size_text),
            "full": bool(full),
            "start_page": 1,
            "end_page": int(pages_text),
            "max_pages": max(int(pages_text), settings.search.max_pages),
            "max_records": settings.search.max_records,
        },
        "fast_check": {
            "check_alive": bool(check_alive),
            "timeout": int(timeout_text),
        },
        "system": {
            "language": interface_language,
            "logger": settings.system.logger,
            "sheet_merge": bool(sheet_merge),
            "concurrency": int(concurrency_text),
            "requests_per_second": settings.system.requests_per_second,
            "export_format": export_format,
            "output_dir": output_dir or settings.system.output_dir,
            "artifact_retention_days": settings.system.artifact_retention_days,
            "allow_private_network": settings.system.allow_private_network,
            "scan_ai_dedupe": settings.system.scan_ai_dedupe,
        },
        "providers": providers,
        "routing": routing,
    }
    for section_name in ("fofa", "search", "fast_check", "system"):
        config_data[section_name] = {**previous.get(section_name, {}), **config_data[section_name]}
    config_data = {**previous, **config_data}
    fofa_key_saved = _store_keyring("fofamap", email or "default", key or "")
    provider_key_saved = not provider_key or bool(provider_key_env and _store_keyring("fofamap-provider", provider_key_env, provider_key))
    if key:
        for field in ("api_key", "key"):
            config_data["fofa"].pop(field, None)
    if provider_key:
        for field in ("api_key", "key"):
            providers[provider_name].pop(field, None)
    failed_fofa_key = bool(key and not fofa_key_saved)
    failed_provider_key = bool(provider_key and not provider_key_saved)
    secrets_in_yaml = False
    if failed_fofa_key or failed_provider_key:
        labels = []
        if failed_fofa_key:
            labels.append("FOFA_API_KEY")
        if failed_provider_key:
            labels.append(provider_key_env)
        secrets_in_yaml = questionary.confirm(
            t(f"系统钥匙串不可用。是否把 {', '.join(labels)} 明文保存到 {target}？",
              f"Keychain unavailable. Save {', '.join(labels)} as plain text in {target}?"),
            default=False,
        ).ask()
        if not secrets_in_yaml:
            console.print(t("未写入配置文件。", "Configuration file was not saved."))
            return 130
        config_data.setdefault("security", {})["local_yaml_secrets_confirmed"] = True
        if failed_fofa_key:
            config_data["fofa"]["api_key"] = key
        if failed_provider_key and provider_name:
            config_data["providers"][provider_name]["api_key"] = provider_key
    _apply_document(target, config_data)
    if secrets_in_yaml:
        console.print(t("配置文件含明文密钥，请勿提交或分享。", "Settings contain plain-text credentials. Keep the file private."),
                      style="bold yellow")
    return 0


def _int_between(low: int, high: int):
    def validate(value: str) -> bool:
        return value.isdecimal() and len(value) <= len(str(high)) and low <= int(value) <= high

    return validate


def _editable_document() -> tuple[Path, dict[str, Any]]:
    """Read the active settings. Examples are documentation, not user choices."""
    import config

    source, path = config.config_paths()
    if source != path:
        from utils import prompts

        console.print(str(source), "→", str(path), markup=False)
        if not prompts.confirm(
            t("将旧配置（可能含明文密钥）迁移至用户目录？", "Migrate legacy settings, including any keys, to your user folder?"),
            default=False,
        ).ask():
            raise click.Abort()
    if source.is_file():
        try:
            load_config(source, environ={})
            loaded = yaml.safe_load(source.read_text(encoding="utf-8")) or {}
            return path, loaded if isinstance(loaded, dict) else {}
        except (ValueError, TypeError, AttributeError, yaml.YAMLError):
            import shutil

            backup = source.with_name(f"{source.name}.broken-{datetime.now():%Y%m%d%H%M%S}-{secrets.token_hex(3)}")
            shutil.copy2(source, backup)
            if os.name != "nt":
                backup.chmod(0o600)
            console.print(t("损坏的配置已备份：", "Damaged configuration backed up: "), str(backup), markup=False)
            return path, {}
    return path, {}


def _apply_document(path: Path, data: dict[str, Any]) -> None:
    data.setdefault("system", {}).setdefault("language", settings.system.language)
    _save_setup_config(path, data, allow_secrets=_contains_secret(data))
    fresh = load_config(path)
    import config

    config.configuration_problem = None
    for name in type(settings).model_fields:
        setattr(settings, name, getattr(fresh, name))
    set_language(settings.system.language)
    marker = Path(__file__).resolve().parent / ".fofamap-language"
    if marker.is_file() and not marker.is_symlink():
        try:
            marker.write_text(settings.system.language + "\n", encoding="ascii")
        except OSError:
            console.print(t("[dim]界面语言已保存；安装器语言记录暂时无法更新。[/]",
                            "[dim]Interface language saved; the installer language record could not be updated.[/]"))
    console.print(t("✓ 配置已保存并生效", "✓ Settings saved and applied"), str(path), style="green", markup=False)


def _edit_credentials(*, guided: bool = False) -> int:
    """Change the FOFA email and API key without repeating the full setup wizard."""
    from utils import prompts as questionary

    env_had_key = bool(os.environ.get("FOFA_API_KEY") or os.environ.get("FOFA_KEY"))
    current_email = settings.fofa.email or ""
    configured = bool(settings.fofa.api_key)
    render_account_setup(guided=guided, configured=configured, email=current_email)
    email = questionary.text(
        t("FOFA 邮箱（可选）", "FOFA email (optional)"),
        default=current_email,
        erase_when_done=True,
    ).ask()
    if email is None:
        return 130
    key = questionary.password(
        t("FOFA API Key（留空保留原值）", "FOFA API key (leave blank to keep it)") if configured
        else t("FOFA API Key（输入时隐藏）", "FOFA API key (hidden)"),
        erase_when_done=True,
    ).ask()
    if key is None or (guided and not configured and not key.strip()):
        return 130
    email = email.strip()
    key = key.strip()
    import config
    if email == current_email and not key and not config.configuration_problem and config.config_write_path().is_file():
        console.print(f"[dim]{t('账号没有变化。', 'The account is unchanged.')}[/]")
        return 0
    path, data = _editable_document()
    fofa = data.setdefault("fofa", {})
    if not isinstance(fofa, dict):
        fofa = {}
        data["fofa"] = fofa
    fofa["email"] = email
    fofa.setdefault("base_url", settings.fofa.base_url)
    if key:
        saved = _store_keyring("fofamap", email or "default", key)
        if saved:
            fofa.pop("api_key", None)
            fofa.pop("key", None)
        else:
            write_yaml = questionary.confirm(
                f"{t('系统钥匙串不可用：', 'The system keychain is unavailable: ')}{_keyring_unavailable_reason()}\n"
                + t(f"是否把 FOFA API 密钥明文写入 {path}？", f"Save the FOFA API key as plain text in {path}?")
                + "\n"
                + _local_yaml_security_notice(),
                default=True,
            ).ask()
            if write_yaml is None:
                console.print(f"[dim]{t('已取消，返回向导。', 'Cancelled. Back to the wizard.')}[/]")
                return 130
            if not write_yaml:
                console.print(f"[yellow]{t('密钥未保存。', 'The key was not saved.')}[/]")
                return 0
            data["security"] = {"local_yaml_secrets_confirmed": True}
            fofa["api_key"] = key
        os.environ["FOFA_API_KEY"] = key
        if env_had_key:
            notice = t(
                "本次运行已改用新密钥。若启动脚本里也写了 FOFA_API_KEY，下次启动请一起改，否则旧环境变量会盖过这里。",
                "This run is using the new key. If a startup script also sets FOFA_API_KEY, "
                "update it too or the old value wins on the next launch.",
            )
            console.print(f"[yellow]{notice}[/]")
    if email:
        os.environ["FOFA_EMAIL"] = email
    elif "FOFA_EMAIL" in os.environ:
        os.environ.pop("FOFA_EMAIL", None)
    _apply_document(path, data)
    return 0


def _provider_choices() -> list[Any]:
    from questionary import Choice

    return [
        Choice(t("DeepSeek（推荐）", "DeepSeek (Recommended)"), "deepseek"),
        Choice("ChatGPT / OpenAI", "openai"),
        Choice("Claude / Anthropic", "anthropic"),
        Choice("Grok / xAI", "xai"),
        Choice("Gemini", "gemini"),
        Choice("Kimi / Moonshot", "kimi"),
        Choice("MiniMax", "minimax"),
        Choice(t("小米 MiMo", "Xiaomi MiMo"), "mimo"),
        Choice(t("硅基流动 SiliconFlow", "SiliconFlow"), "siliconflow"),
        Choice(t("GLM / 智谱", "GLM / Zhipu"), "zhipu"),
        Choice(t("Ollama 本地模型", "Ollama local model"), "ollama"),
        Choice(t("LM Studio 本地模型", "LM Studio local model"), "lmstudio"),
        Choice(t("自定义 OpenAI 兼容接口", "Custom OpenAI-compatible API"), "custom"),
    ]


def _store_provider_key(questionary: Any, path: Path, raw: dict[str, Any], provider_name: str, provider_key: str) -> bool | None:
    """Save a provider key. None means the user cancelled."""
    key_env = str(raw.get("api_key_env") or "")
    if not provider_key:
        return True
    saved = _store_keyring("fofamap-provider", key_env, provider_key) if key_env else False
    if saved:
        raw.pop("api_key", None)
        raw.pop("key", None)
        if key_env:
            os.environ[key_env] = provider_key
        return True
    write_yaml = questionary.confirm(
        f"{t('系统钥匙串不可用：', 'The system keychain is unavailable: ')}{_keyring_unavailable_reason()}\n"
        + t(f"是否把模型密钥明文写入 {path}？", f"Save the model key as plain text in {path}?")
        + "\n"
        + _local_yaml_security_notice(),
        default=False,
    ).ask()
    if write_yaml is None:
        return None
    if not write_yaml:
        console.print(f"[yellow]{t('模型密钥未保存。', 'The model key was not saved.')} {provider_name}[/]")
        return False
    raw.pop("key", None)
    raw["api_key"] = provider_key
    if key_env:
        os.environ[key_env] = provider_key
    return True


def _activate_provider(data: dict[str, Any], provider_name: str) -> None:
    """Update roles following the default without erasing explicit overrides or fallback policy."""
    routing = data.setdefault("routing", {})
    old_default = routing.get("default")
    for role in ("planner", "query_repair", "reflector", "summarizer"):
        if routing.get(role) == old_default or (not old_default and not routing.get(role)):
            routing[role] = provider_name
    routing["default"] = provider_name


def _edit_provider() -> int:
    from questionary import Choice

    from utils import prompts as questionary
    from utils.model_setup import configure_model

    section(t("AI 模型配置", "AI model setup"), t("选择服务后自动读取目录和参数", "Select a provider to load models and settings"))
    if os.getenv("FOFAMAP_PROVIDERS_JSON"):
        console.print(t("FOFAMAP_PROVIDERS_JSON 正在覆盖文件中的模型配置，请先取消该覆盖。",
                        "FOFAMAP_PROVIDERS_JSON overrides saved models. Remove the override to edit them."), style="yellow")
        return 130
    path, data = _editable_document()
    providers = data.setdefault("providers", {})
    active = (data.get("routing") or {}).get("default")
    choices = {option.value: option.title for option in _provider_choices()}
    for name in providers:
        choices.setdefault(name, name)
    labels = []
    for name, label in choices.items():
        current = providers.get(name, {})
        model = current.get("model")
        suffix = f" · {model}" if model else ""
        if name == active:
            suffix += t(" · 当前默认", " · Default")
        labels.append(Choice(label + suffix, name))
    picked = questionary.select(
        t("选择提供商（保存后设为默认）", "Choose a provider to set as default"),
        choices=labels, default=active if active in choices else "deepseek",
    ).ask()
    if not picked:
        return 130
    draft = configure_model(questionary, picked, providers.get(picked))
    if draft is None:
        return 130
    raw, key = draft
    key_env = raw.get("api_key_env")
    overridden = bool(key_env and os.getenv(key_env))
    if not _store_provider_key(questionary, path, raw, picked, key):
        return 130
    if key and raw.get("api_key"):
        data.setdefault("security", {})["local_yaml_secrets_confirmed"] = True
    providers[picked] = raw
    _activate_provider(data, picked)
    _apply_document(path, data)
    console.print(t("默认模型 ", "Default model ") + f"{picked} · {raw['model']}", markup=False)
    if key and overridden:
        console.print(t(f"下次启动时环境变量 {key_env} 仍优先，请同步更新。",
                        f"{key_env} takes priority on restart. Update it too."), markup=False, style="yellow")
    return 0


def _edit_language() -> int:
    from utils import prompts

    selected = _ask_interface_language(prompts)
    if selected is None:
        return 130
    path, data = _editable_document()
    data.setdefault("system", {})["language"] = selected
    if os.environ.get("FOFAMAP_LANGUAGE") in {"zh", "en"}:
        os.environ["FOFAMAP_LANGUAGE"] = selected
    _apply_document(path, data)
    return 0


def _edit_field_preferences() -> int:
    from questionary import Choice

    from utils import prompts

    selected = prompts.select(
        t("默认返回字段：", "Default returned fields:"),
        choices=[
            Choice(t("智能选择（无需模型）", "Smart selection (no model required)"), "smart"),
            Choice(t("固定字段（手动指定）", "Fixed fields (specify columns)"), "fixed"),
        ],
        default="smart" if settings.search.smart_fields else "fixed",
    ).ask()
    if selected is None:
        return 130
    path, data = _editable_document()
    search = data.setdefault("search", {})
    search["smart_fields"] = selected == "smart"
    if selected == "fixed":
        fields = prompts.text(t("返回字段：", "Returned fields:"), default=settings.search.fields).ask()
        if not fields:
            return 130
        search["fields"] = fields.strip()
    _apply_document(path, data)
    return 0


def _edit_query_defaults() -> int:
    from utils import prompts

    pages = prompts.text(
        t("默认最多查询页数：", "Default page limit:"), default=str(settings.search.end_page), validate=_int_between(1, 10_000)
    ).ask()
    if pages is None:
        return 130
    size = prompts.text(
        t("每页结果数：", "Rows per page:"), default=str(settings.search.size), validate=_int_between(1, 10_000)
    ).ask()
    if size is None:
        return 130
    full = prompts.confirm(
        t("默认查询 FOFA 历史数据？", "Include FOFA historical data by default?"), default=settings.search.full
    ).ask()
    if full is None:
        return 130
    path, data = _editable_document()
    search = data.setdefault("search", {})
    search.update(end_page=int(pages), size=int(size), full=full, max_pages=max(int(pages), settings.search.max_pages))
    _apply_document(path, data)
    return 0


def _edit_export_defaults() -> int:
    from utils import prompts

    fmt = prompts.select(
        t("默认导出格式：", "Default export format:"), choices=["xlsx", "csv", "jsonl"], default=settings.system.export_format
    ).ask()
    if fmt is None:
        return 130
    folder = prompts.text(t("默认导出目录：", "Default export folder:"), default=settings.system.output_dir).ask()
    if folder is None:
        return 130
    merge = settings.system.sheet_merge
    if fmt == "xlsx":
        merge = prompts.confirm(
            t("批量导出时合并到一个 Excel 文件？", "Merge batch exports into one workbook?"), default=merge
        ).ask()
        if merge is None:
            return 130
    path, data = _editable_document()
    system = data.setdefault("system", {})
    system.update(export_format=fmt, output_dir=folder.strip() or settings.system.output_dir)
    if fmt == "xlsx":
        system["sheet_merge"] = merge
    _apply_document(path, data)
    return 0


def _edit_check_defaults() -> int:
    from utils import prompts

    alive = prompts.confirm(
        t("默认开启存活检测并主动连接目标（HTTP/TCP）？", "Enable direct HTTP/TCP liveness checks by default?"),
        default=settings.fast_check.check_alive,
    ).ask()
    if alive is None:
        return 130
    timeout = None
    if alive:
        timeout = prompts.text(
            t("存活检测超时（秒）：", "Liveness timeout (seconds):"),
            default=str(settings.fast_check.timeout),
            validate=_int_between(1, 60),
        ).ask()
        if timeout is None:
            return 130
    dedupe = prompts.confirm(
        t("默认开启 AI 扫描目标筛选与去重？", "Enable AI scan target selection by default?"),
        default=settings.system.scan_ai_dedupe,
    ).ask()
    if dedupe is None:
        return 130
    path, data = _editable_document()
    check = data.setdefault("fast_check", {})
    check["check_alive"] = alive
    if timeout is not None:
        check["timeout"] = int(timeout)
    data.setdefault("system", {})["scan_ai_dedupe"] = dedupe
    _apply_document(path, data)
    return 0


def _machine_output(options: dict[str, Any]) -> bool:
    return options.get("output_format") in {"json", "jsonl"}


def _emit_json(value: Any, mode: str) -> None:
    payload = value.model_dump(mode="json") if hasattr(value, "model_dump") else value
    if mode == "jsonl" and isinstance(payload, dict) and isinstance(payload.get("records"), list):
        for record in payload["records"]:
            click.echo(json.dumps(record, ensure_ascii=False))
    else:
        click.echo(json.dumps(payload, ensure_ascii=False, indent=2 if mode == "json" else None))


def _run_slug(query: str) -> str:
    return re.sub(r"[^\w-]+", "_", query, flags=re.UNICODE).strip("_")[:36] or "fofa_result"


def _new_run_dir(query: str, outdir: str | None = None, stamp: str | None = None) -> tuple[Path, str]:
    stamp = stamp or datetime.now().strftime("%Y%m%d_%H%M%S")
    root = Path(outdir or settings.system.output_dir).expanduser()
    run_dir = root / f"{_run_slug(query)}_{stamp}"
    run_dir.mkdir(parents=True, exist_ok=True)
    return run_dir, stamp


def _ensure_run_dir(options: dict[str, Any], query: str) -> Path:
    existing = options.get("_run_dir")
    if existing:
        path = Path(existing)
        path.mkdir(parents=True, exist_ok=True)
        return path
    if options.get("outfile"):
        parent = Path(options["outfile"]).expanduser().parent
        run_dir = parent if str(parent) != "." else Path(options.get("outdir") or settings.system.output_dir).expanduser()
        run_dir.mkdir(parents=True, exist_ok=True)
        options["_run_dir"] = str(run_dir)
        options["_run_stamp"] = options.get("_run_stamp") or datetime.now().strftime("%Y%m%d_%H%M%S")
        return run_dir
    label = "batch" if (options.get("bat_query") or options.get("_batch")) else query
    run_dir, stamp = _new_run_dir(label, options.get("outdir"), options.get("_run_stamp"))
    options["_run_dir"] = str(run_dir)
    options["_run_stamp"] = stamp
    return run_dir


def _default_export_path(query: str, format_name: str, outdir: str | None = None) -> Path:
    run_dir, stamp = _new_run_dir(query, outdir)
    return run_dir / f"{_run_slug(query)}_{stamp}.{format_name}"


def _query_export_path(options: dict[str, Any], query: str, index: int, total: int) -> tuple[Path, str]:
    requested = options.get("outfile")
    format_name = options.get("export_format") or settings.system.export_format
    if requested:
        path = Path(requested).expanduser()
        format_name = options.get("export_format") or path.suffix.lstrip(".") or format_name
        if total > 1 and not options.get("_merge_xlsx"):
            path = path.with_name(f"{path.stem}_{index}{path.suffix or f'.{format_name}'}")
        elif not path.suffix:
            path = path.with_suffix(f".{format_name}")
        return path, format_name
    run_dir = _ensure_run_dir(options, query)
    stamp = options.get("_run_stamp") or datetime.now().strftime("%Y%m%d_%H%M%S")
    slug = _run_slug(query)
    if total > 1:
        return run_dir / f"{slug}_{index}_{stamp}.{format_name}", format_name
    return run_dir / f"{slug}_{stamp}.{format_name}", format_name


def _search_window(options: dict[str, Any]) -> tuple[int, int]:
    """Return (start_page, max_pages). `-p` is a page count; config end_page is the last page."""
    start = settings.search.start_page
    if options.get("pages"):
        return start, int(options["pages"])
    return start, max(1, settings.search.end_page - start + 1)


def _record_url(values: dict[str, Any]) -> str | None:
    from core.nuclei_protocols import asset_scan_target

    return asset_scan_target(values)


def _needs_alive_probe(asset: dict[str, Any]) -> bool:
    """Empty FOFA placeholders must not count as a completed HTTP probe."""
    if "alive_status" not in asset:
        return True
    value = asset.get("alive_status")
    return value is None or str(value).strip() == ""


def _needs_index_status(options: dict[str, Any]) -> bool:
    return bool(options.get("include")) and not options.get("check_alive")


def _print_report_path(label: str, path: Path) -> None:
    line = Text(f"✓ {label}  ", style="bold green")
    line.append(str(path), style="cyan")
    console.print(line)


def _classic_aggregate_reports(
    action: str, data: dict[str, Any], options: dict[str, Any], *,
    query: str | None = None, target: str | None = None,
    fields: list[str] | None = None, liveness: dict[str, Any] | None = None,
) -> dict[str, Path]:
    """Write Markdown/HTML/Excel reports for non-AI statistics and host-profile runs."""
    if not options.get("report", True):
        return {}
    if not options.get("save", True) and not options.get("report_file"):
        return {}
    from core.agent import AgentQuery, AgentRun, _local_generic_summary
    from core.aggregate_excel import write_aggregate_excel
    from core.report import write_agent_report

    language = options.get("report_lang") or "zh"
    if language not in {"zh", "en", "both"}:
        language = "zh"
    now = datetime.now()
    if action == "stat_query" and query is not None:
        size = int(data.get("size") or 0)
        purpose = "命令行统计聚合" if language != "en" else "CLI statistical aggregation"
        run = AgentRun(
            intent=(f'统计聚合：{query}' if language != "en" else f'Statistical aggregation: {query}'),
            action="stat_query", state="completed", query=query, result_count=size, result_data=data,
            stats_fields=list(fields or []),
            queries=[AgentQuery(query=query, purpose=purpose, source="cli", strategy="balanced", available_count=size)],
            started_at=now, finished_at=now, summary_source="local",
        )
    elif action == "host_query" and target:
        run = AgentRun(
            intent=(f'主机资产画像：{target}' if language != "en" else f'Host asset profile: {target}'),
            action="host_query", state="completed", target=target, result_count=1, result_data=data,
            liveness=dict(liveness or {}), started_at=now, finished_at=now, summary_source="local",
        )
    else:
        return {}
    run.summary = _local_generic_summary(run, language="en" if language == "en" else "zh")

    report_path = options.get("report_file")
    if report_path:
        destination = Path(report_path).expanduser()
    else:
        label = f"host_{target}" if action == "host_query" else (query or "statistics")
        run_dir = _ensure_run_dir(options, label)
        stamp = options.get("_run_stamp") or datetime.now().strftime("%Y%m%d_%H%M%S")
        destination = run_dir / f"report_{stamp}.md"
    artifact = write_agent_report(run, destination, language=language)
    suffix = destination.suffix if destination.suffix.lower() in {".html", ".htm"} else ".html"
    html_path = artifact.with_suffix(suffix)
    excel_path = write_aggregate_excel(run, artifact.with_suffix(".xlsx"), language="en" if language == "en" else "zh")
    if not _machine_output(options):
        _print_report_path(t("Markdown（README）报告已生成", "Markdown (README) report written"), artifact)
        _print_report_path(t("HTML 报告已生成", "HTML report written"), html_path)
        _print_report_path(t("Excel 报告已生成", "Excel report written"), excel_path)
        if language == "both":
            en_html = artifact.with_name(f"{artifact.stem}.en{suffix}")
            if en_html.is_file():
                _print_report_path(t("英文 HTML 报告已生成", "English HTML report written"), en_html)
    return {"markdown": artifact, "html": html_path, "excel": excel_path}


async def _probe_host_ports(data: dict[str, Any], target: str) -> dict[str, Any]:
    """Run enabled local HTTP/TCP liveness checks for the ports in a host profile."""
    from core.liveness import probe_host_ports

    summary = await probe_host_ports(data, target=target)
    data["liveness"] = summary
    return summary


def _liveness_summary(options: dict[str, Any], *, snapshot: dict | None = None) -> dict[str, Any]:
    observations = options.get("_liveness")
    if not observations:
        return {}
    data = snapshot or observations.summary("cli")
    if not _machine_output(options):
        console.print(t(
            f"存活检测 · 已测 {data['checked']} · 有响应 {data['responsive']} · 未响应 {data['unresponsive']} · "
            f"未确定 {data['inconclusive']} · 本地拦截 {data['blocked']} · 429 限流 {data['rate_limited']} · "
            f"暂停未测 {data['deferred']} · 复用 {data['reused_records']} 条 · 不适用 {data['skipped_records']} 条",
            f"Checks · {data['checked']} attempted · {data['responsive']} responded · {data['unresponsive']} no response · "
            f"{data['inconclusive']} inconclusive · {data['blocked']} blocked · {data['rate_limited']} rate limited · "
            f"{data['deferred']} deferred · {data['reused_records']} reused rows · {data['skipped_records']} skipped rows",
        ), style="cyan")
    return data


async def _maybe_await(value: Any) -> Any:
    if inspect.isawaitable(value):
        return await value
    return value


async def _apply_alive_and_local_filters(
    assets: list[dict[str, Any]],
    *,
    fields: list[str],
    options: dict[str, Any],
) -> tuple[list[dict[str, Any]], list[str]]:
    """Apply include, optional HTTP alive checks, then keyword search. Same order as classic mode."""
    include = {item.strip() for item in (options.get("include") or "").split(",") if item.strip()}
    check_alive = bool(options.get("check_alive"))
    needles = [item.strip().lower() for item in (options.get("key_word") or "").split(",") if item.strip()]
    if not assets:
        # Local columns belong to the stream schema, including empty pages.
        return assets, insert_alive_status_field(fields) if check_alive else fields
    if not include and not check_alive and not needles:
        return assets, fields
    use_index = not check_alive or "status_code" in fields
    if include and use_index:
        assets = [asset for asset in assets if str(asset.get("status_code")) in include]
    if check_alive:
        pending = [asset for asset in assets if _needs_alive_probe(asset)]
        if pending:
            if "_liveness" not in options:
                options["_liveness"] = LivenessRun(settings.fast_check.timeout)
            await options["_liveness"].observe(pending)
        fields = insert_alive_status_field(fields)
        if include and not use_index:
            assets = [asset for asset in assets if str(asset.get("alive_status")) in include]
    if needles:
        assets = [asset for asset in assets if any(needle in str(asset).lower() for needle in needles)]
    return assets, fields


async def _apply_agent_result_filters(run: Any, options: dict[str, Any], *, machine: bool) -> None:
    """Honor --check-alive / -i / -k on AI reconnaissance results before export and scan."""
    if run.error or not run.assets or options.get("_page_filters_applied"):
        return
    if not options.get("check_alive") and not options.get("include") and not options.get("key_word"):
        return
    if not any(_needs_alive_probe(asset) for asset in run.assets) and not options.get("key_word"):
        return
    before = len(run.assets)
    confidence = list(run.asset_confidence)
    if len(confidence) != before:
        confidence = (confidence + [""] * before)[:before]
    identity = [id(asset) for asset in run.assets]
    status = None
    if not machine and (options.get("check_alive") or options.get("include")):
        status = console.status(f"[cyan]正在对 {before} 条 AI 资产做存活检测与过滤…[/]", spinner="dots")
        status.start()
    try:
        filtered, fields = await _apply_alive_and_local_filters(
            run.assets,
            fields=list(run.fields),
            options=options,
        )
    finally:
        if status:
            status.stop()
    kept_ids = {id(asset) for asset in filtered}
    run.assets = filtered
    run.fields = fields
    run.asset_confidence = [value for asset_id, value in zip(identity, confidence, strict=True) if asset_id in kept_ids]
    run.result_count = len(run.assets)
    run.evidence_counts = {
        strategy: sum(1 for value in run.asset_confidence if value == strategy)
        for strategy in ("precision", "balanced", "hypothesis", "recall")
        if any(value == strategy for value in run.asset_confidence)
    }
    from core.agent import order_assets_by_confidence

    order_assets_by_confidence(run)
    if options.get("include") or options.get("key_word"):
        run.scan_targets = []
        for asset in run.assets:
            target = _record_url(asset)
            if target and target not in run.scan_targets:
                run.scan_targets.append(target)
    from core.agent import AgentState, AgentStep

    run.steps.append(
        AgentStep(
            state=AgentState.EVALUATE,
            detail=f"存活检测与本地过滤完成：{before} 条 → {len(run.assets)} 条",
        )
    )


async def _decorate_pages(
    pages: AsyncIterator[SearchPage],
    *,
    options: dict[str, Any],
    counters: dict[str, Any],
) -> AsyncIterator[SearchPage]:
    machine = _machine_output(options)
    async for page in pages:
        counters["pages"] += 1
        counters["raw_records"] = counters.get("raw_records", 0) + len(page.records)
        values = [record.values for record in page.records]
        values, page.fields = await _apply_alive_and_local_filters(values, fields=page.fields, options=options)
        page.records = [AssetRecord(values=item) for item in values]
        for record in page.records:
            target = _record_url(record.values)
            if target and target not in counters["targets"]:
                counters["targets"].append(target)
                if options.get("nuclei") and len(counters.setdefault("scan_assets", [])) < (options.get("scan_max_targets") or 200):
                    counters["scan_assets"].append({key: value for key, value in record.values.items() if key in {
                        "host", "ip", "port", "protocol", "title", "domain", "product", "server", "alive", "status_code", "evidence"
                    }})
        counters["records"] += len(page.records)
        if machine:
            _emit_json(page, options["output_format"])
        else:
            render_search_page(page, counters["pages"], options.get("display_rows") or len(page.records))
        yield page


def _note_credential_fallback(client: FofaClient, machine: bool) -> None:
    if machine or not client.used_fallback_key:
        return
    console.print(t(
        "环境变量中的 FOFA_API_KEY 已被 FOFA 拒绝，本次已改用配置文件里的密钥。"
        "请把 shell 中的 FOFA_API_KEY 更新为同一把 Key，并重新打开终端。",
        "FOFA rejected FOFA_API_KEY from the environment. This session is using the saved key. "
        "Update FOFA_API_KEY in your shell and reopen the terminal.",
    ), style="yellow")


async def _account(client: FofaClient, machine: bool) -> dict[str, Any]:
    if machine:
        return public_account(await client.account())
    with console.status(t("正在读取 FOFA 账号状态…", "Checking FOFA account status…"), spinner="dots"):
        data = public_account(await client.account())
    render_account(data)
    _note_credential_fallback(client, machine)
    return data


async def _run_searches(client: FofaClient, queries: list[str], options: dict[str, Any]) -> None:
    tier = None
    if _use_smart_fields(options):
        from core.fields import account_tier, merge_return_fields

        user_info = getattr(client, "user_info", None) or {}
        tier = account_tier(user_info.get("vip_level", user_info.get("level")))
        intent = str(options.get("field_intent") or options.get("ai_query") or options.get("icon_query") or "")
        fields = merge_return_fields([], account_tier_name=tier, intent=f"{intent} {' '.join(queries)}")
        if options.get("ai_fields"):
            from providers.registry import ProviderRegistry, ProviderRouter

            policy = SelectionPolicy(
                intent=options.get("field_intent") or "", tier=tier, hints=tuple(fields), size=options.get("size") or settings.search.size,
                max_records=options.get("max_records") or settings.search.max_records, max_pages=_search_window(options)[1],
                require_status_code=_needs_index_status(options),
            )

            def notify(detail: str, _data: dict) -> None:
                if _machine_output(options):
                    return
                if "source" in _data:
                    # Initial choice and any automatic re-selection both go through here.
                    render_selection_plan(_data)
                else:
                    console.print(detail, style="cyan", markup=False)

            async with aclosing(ProviderRegistry(settings, execution_mode="interactive")) as registry:
                selection = AISelection(policy, ProviderRouter(registry), notify)
                await selection.choose()
                await _run_search_batch(client, queries, options, fields, selection)
            return
    else:
        fields = _fields(options.get("query_fields"))
    if _needs_index_status(options):
        fields = with_index_status(fields, smart=_use_smart_fields(options), tier=tier)
    await _run_search_batch(client, queries, options, fields)


async def _run_search_batch(
    client: FofaClient, queries: list[str], options: dict[str, Any], fields: list[str], selection: AISelection | None = None,
) -> None:
    from core.scans import default_nuclei_template_ids

    start_page, pages = _search_window(options)
    size = options.get("size") or settings.search.size
    max_records = options.get("max_records") or settings.search.max_records
    save = options.get("save", True)
    format_name = options.get("export_format") or settings.system.export_format
    merge_xlsx = bool(save and settings.system.sheet_merge and format_name == "xlsx" and len(queries) > 1)
    options["_merge_xlsx"] = merge_xlsx
    if save and not options.get("outfile"):
        options["_batch"] = len(queries) > 1
        _ensure_run_dir(options, "batch" if len(queries) > 1 else queries[0])
    workbook: StreamingXlsxWorkbook | None = None
    if merge_xlsx:
        if options.get("outfile"):
            merge_path, _ = _query_export_path({**options, "_merge_xlsx": True}, queries[0], 1, 1)
        else:
            run_dir = _ensure_run_dir(options, "batch")
            stamp = options.get("_run_stamp") or datetime.now().strftime("%Y%m%d_%H%M%S")
            merge_path = run_dir / f"batch_merge_{stamp}.xlsx"
        workbook = StreamingXlsxWorkbook(merge_path)
    all_targets: list[str] = []
    try:
        for index, query in enumerate(queries, start=1):
            if selection:
                plan = selection.plan
                fields, pages, size, max_records = plan["fields"], plan["max_pages"], plan["size"], plan["max_records"]
            shared = options.get("_tool_search_budget")
            if shared is not None:
                records_left = shared["max_records"] - shared["records"]
                pages_left = shared["max_pages"] - shared["pages"]
                if records_left <= 0 or pages_left <= 0:
                    if not _machine_output(options):
                        console.print(t("已达到本次共享记录或页数上限，其余查询未执行。",
                                        "The shared record/page cap was reached; remaining queries were not executed."), style="yellow")
                    break
                max_records, pages = min(max_records, records_left), min(pages, pages_left)
            if not _machine_output(options):
                section(t("FOFA 资产检索", "FOFA asset search"), t("任务", "Task") + f" {index}/{len(queries)}")
                render_query_overview(query, fields, pages, size, bool(options.get("full")), **_run_switch_flags(options))
            request = SearchRequest(
                query=query,
                fields=fields,
                size=size,
                full=options.get("full", False),
                page=start_page,
                max_pages=pages,
                max_records=max_records,
                dedupe_by=_fields(options.get("dedupe_by")) if options.get("dedupe_by") else [],
            )
            counters: dict[str, Any] = {"pages": 0, "records": 0, "targets": []}
            started = time.monotonic()
            stream = selection.stream(client, request) if selection else client.iter_search(request)
            decorated = _decorate_pages(stream, options=options, counters=counters)
            artifact: Path | None = None
            status = None if _machine_output(options) else console.status("[cyan]正在请求 FOFA 连续分页…[/]", spinner="dots")
            if status:
                status.start()
            try:
                if workbook is not None:
                    workbook.start_sheet(_run_slug(query) if len(queries) > 1 else "FOFA assets")
                    async for page in decorated:
                        workbook.write_page(page)
                    artifact = workbook.destination
                elif save:
                    artifact, _ = await export_pages(
                        decorated,
                        *_query_export_path(options, query, index, len(queries)),
                    )
                else:
                    async for _ in decorated:
                        pass
            finally:
                if status:
                    status.stop()
                if shared is not None:
                    shared["records"] += counters.get("raw_records", 0)
                    shared["pages"] += counters["pages"]
            all_targets.extend(url for url in counters["targets"] if url not in all_targets)
            if not _machine_output(options):
                render_search_summary(
                    records=counters["records"],
                    pages=counters["pages"],
                    artifact=str(artifact) if artifact else None,
                    elapsed=time.monotonic() - started,
                )
            if options.get("nuclei"):
                scan_dir = Path(options.get("_run_dir") or options.get("outdir") or settings.system.output_dir)
                scan_status, _, _ = await _approve_and_execute_scan(
                    targets=counters["targets"][: options.get("scan_max_targets") or 200],
                    template_ids=list(options.get("nuclei_ids") or default_nuclei_template_ids()),
                    severities=[item.strip() for item in (options.get("severity") or "medium,high,critical").split(",") if item.strip()],
                    reason="用户通过经典模式 -n/--nuclei 明确请求对本次 FOFA 结果执行扫描。",
                    options=options,
                    machine=_machine_output(options),
                    directory_name=str((scan_dir / f"nuclei_{index}_{datetime.now().strftime('%Y%m%d_%H%M%S')}").resolve()),
                    selection_context={"intent": options.get("ai_query") or query, "assets": counters.get("scan_assets", [])},
                )
                if scan_status in {"declined", "cancelled"}:
                    options["_scan_cancelled"] = True
                    return
    except BaseException as exc:
        if workbook is not None:
            workbook.close(discard=True)
            workbook = None
        if isinstance(exc, ValueError) and str(exc) == "FOFA fields changed during export":
            from core.models import FofaErrorCode

            raise FofaError(FofaErrorCode.INVALID_RESPONSE, t(
                "分页返回字段发生变化，导出已停止；已有文件保持不变。请核对返回字段后重试。",
                "Return fields changed between pages. Export stopped and existing files were preserved. Check the field selection.",
            )) from exc
        raise
    finally:
        if workbook is not None:
            workbook.close()
    _liveness_summary(options)
    run_dir_value = options.get("_run_dir")
    if save and run_dir_value and all_targets:
        targets_path = Path(run_dir_value) / "targets.txt"
        targets_path.write_text("\n".join(all_targets) + "\n", encoding="utf-8")


def _normalize_batch_query(value: str) -> str:
    candidate = value.strip()
    try:
        ipaddress.ip_address(candidate)
        return f'ip="{candidate}"'
    except ValueError:
        pass
    if re.fullmatch(r"(?=.{1,253}$)(?:[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?\.)+[A-Za-z]{2,63}", candidate):
        return f'domain="{candidate.lower()}"'
    return candidate


def _load_batch(path_value: str) -> list[str]:
    path = Path(path_value).expanduser()
    if not path.is_file():
        raise click.ClickException(f"批量查询文件不存在：{path}")
    return [
        _normalize_batch_query(line)
        for line in path.read_text(encoding="utf-8-sig").splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    ]


def _combine_batch_queries(queries: list[str], group_size: int = 100, max_query_length: int = 4096) -> list[str]:
    """Combine homogeneous IP/domain clues into bounded OR expressions."""
    if group_size <= 1:
        return list(dict.fromkeys(queries))
    homogeneous: dict[str, list[str]] = {"ip": [], "domain": []}
    custom: list[str] = []
    pattern = re.compile(r'^(ip|domain)="([^"\\]+)"$')
    for query in dict.fromkeys(queries):
        match = pattern.fullmatch(query)
        if match:
            homogeneous[match.group(1)].append(query)
        else:
            custom.append(query)

    combined: list[str] = []
    for field in ("ip", "domain"):
        chunk: list[str] = []
        for query in homogeneous[field]:
            candidate = f"({' || '.join([*chunk, query])})"
            if chunk and (len(chunk) >= group_size or len(candidate) > max_query_length):
                combined.append(chunk[0] if len(chunk) == 1 else f"({' || '.join(chunk)})")
                chunk = []
            chunk.append(query)
        if chunk:
            combined.append(chunk[0] if len(chunk) == 1 else f"({' || '.join(chunk)})")
    return [*combined, *custom]


def _prompt_scan_action() -> Any:
    from questionary import Choice

    from utils import prompts as questionary

    return questionary.select(
        "请选择下一步：",
        choices=[
            Choice("🚀 执行扫描", "execute"),
            Choice("✏️ 修改模板 / 严重级别", "modify"),
            Choice(t("⌨ 自定义扫描参数", "Customize scan parameters"), "custom"),
            Choice(t("🎯 切换 AI 目标筛选与去重", "Toggle AI target selection"), "selection"),
            Choice("📄 仅生成报告，不扫描", "report"),
        ],
        qmark="›",
        pointer="❯",
    ).ask_async()


async def _prompt_scan_modify(
    template_ids: list[str],
    severities: list[str],
    *,
    all_templates: bool = False,
    all_severities: bool = False,
) -> tuple[list[str], list[str], bool, bool] | None:
    from core.scans import ALLOWED_SEVERITIES, nuclei_id_allowlist
    from utils import prompts as questionary

    allowed_ids = sorted(nuclei_id_allowlist())
    ids_text = await questionary.text(
        "模板 ID（逗号分隔；all = 全部模板）：",
        default="all" if all_templates else ",".join(template_ids or allowed_ids[:1]),
        instruction=f" 允许：all, {', '.join(allowed_ids)}",
    ).ask_async()
    if ids_text is None:
        return None
    parsed_ids = [item.strip() for item in ids_text.split(",") if item.strip()]
    selected_all_templates = any(item.lower() == "all" for item in parsed_ids)
    if selected_all_templates:
        parsed_ids = []
    elif not parsed_ids or any(item not in nuclei_id_allowlist() for item in parsed_ids):
        console.print("[yellow]模板 ID 不在允许列表中，已保持原方案。[/]")
        return template_ids, severities, all_templates, all_severities
    sev_text = await questionary.text(
        "严重级别（逗号分隔；all = 全部级别）：",
        default="all" if all_severities else ",".join(severities or ["medium", "high", "critical"]),
        instruction=f" 允许：all, {', '.join(sorted(ALLOWED_SEVERITIES))}",
    ).ask_async()
    if sev_text is None:
        return None
    parsed_severities = [item.strip().lower() for item in sev_text.split(",") if item.strip()]
    selected_all_severities = "all" in parsed_severities
    if selected_all_severities:
        parsed_severities = []
    elif not parsed_severities or any(item not in ALLOWED_SEVERITIES for item in parsed_severities):
        console.print("[yellow]严重级别无效，已保持原方案。[/]")
        return parsed_ids, severities, selected_all_templates, all_severities
    return parsed_ids, parsed_severities, selected_all_templates, selected_all_severities


async def _approve_and_execute_scan(
    *,
    targets: list[str],
    template_ids: list[str],
    severities: list[str],
    reason: str,
    options: dict[str, Any],
    machine: bool,
    directory_name: str,
    selection_context: dict | None = None,
    router: Any | None = None,
) -> tuple[str, str | None, str | None]:
    """Execute an exact typed plan only after an interactive, one-time approval."""
    from utils.scan_runtime import ScanCancelled
    if not targets:
        return "no_targets", None, None
    if machine:
        return "approval_required_interactive_cli", None, None
    if os.getenv("FOFAMAP_ENABLE_SCANNING", "").lower() == "false":
        console.print("[yellow]扫描计划已生成，但管理员通过 FOFAMAP_ENABLE_SCANNING=false 禁止了主动扫描。[/]")
        return "disabled_by_administrator", None, None
    from core.scans import align_scan_severities

    current_all_templates = any(item.strip().lower() == "all" for item in template_ids)
    current_all_severities = any(item.strip().lower() == "all" for item in severities)
    current_ids = [] if current_all_templates else list(template_ids)
    current_severities = [] if current_all_severities else align_scan_severities(current_ids, severities)
    original_targets = list(targets)
    selection_enabled = options.get("scan_ai_dedupe")
    if selection_enabled is None:
        selection_enabled = settings.system.scan_ai_dedupe
    selection_done = False
    context = selection_context if selection_context is not None else {}
    context["targets"] = targets
    while True:
        if selection_enabled and not selection_done:
            from core.scan_selection import select_with_model
            from utils.scan_runtime import ScanCancelled, cancellable_scan

            owned_registry = None
            try:
                selection_router = router
                if selection_router is None:
                    from providers.registry import ProviderRegistry, ProviderRouter

                    owned_registry = ProviderRegistry(settings, execution_mode="interactive")
                    selection_router = ProviderRouter(owned_registry)
                console.print("[cyan]AI 正在按任务筛选扫描目标 · Esc / Ctrl+C 取消[/]")
                audit = await cancellable_scan(select_with_model(
                    str(context.get("intent") or options.get("ai_query") or options.get("query") or reason),
                    original_targets, context.get("assets", []), selection_router,
                ))
                context["selection"] = audit
                targets = audit["targets"]
                context["targets"] = targets
                folder = Path(directory_name)
                if not folder.is_absolute():
                    folder = Path(options.get("_run_dir") or options.get("outdir") or settings.system.output_dir) / folder
                folder.mkdir(parents=True, exist_ok=True)
                (folder / "scan-selection.json").write_text(json.dumps(audit, ensure_ascii=False, indent=2), encoding="utf-8")
                from utils.cli_ui import render_scan_selection

                render_scan_selection(audit)
                selection_done = True
                if not targets:
                    console.print(t(
                        "AI 筛选排除了全部目标。用户扫描指令优先，恢复原始候选，请重新确认精确范围。",
                        "AI selection excluded every target. Your request takes priority; "
                        "restoring the original candidates for approval.",
                    ))
                    targets = original_targets
                    context["targets"] = targets
                    context["selection"]["user_request_overrode_empty_selection"] = True
                    context["selection"]["targets"] = targets
                    selection_enabled = False
                    continue
            except (ScanCancelled, asyncio.CancelledError):
                return "declined", None, None
            except Exception as exc:
                console.print(Text(f"AI 筛选未完成：{exc}。请重试或关闭筛选后重新确认方案。", style="yellow"))
                selection_done = True
                context["selection_error"] = str(exc)
                targets = original_targets
                # No execution from the failed selection. The next menu action must be explicit.
            finally:
                if owned_registry is not None:
                    await owned_registry.aclose()
        console.print(t("AI 扫描目标筛选与去重：", "AI target selection: ") + ("[green]开启[/]" if selection_enabled else "[dim]关闭[/]"))
        advanced = ("nuclei_headless", "nuclei_code", "nuclei_file", "nuclei_oast")
        if options.get("nuclei_protocols") or any(options.get(name) for name in advanced):
            console.print(
                f"Nuclei protocols: {', '.join(options.get('nuclei_protocols') or []) or 'template-defined'} · "
                f"headless={bool(options.get('nuclei_headless'))} · code={bool(options.get('nuclei_code'))} · "
                f"file={bool(options.get('nuclei_file'))} · OAST={bool(options.get('nuclei_oast'))}"
            )
        from core.scanner import build_nuclei_command
        from core.scans import ScanPlanRequest

        try:
            preview_plan = ScanPlanRequest(
                targets=targets,
                template_ids=current_ids,
                severities=current_severities,
                templates=options.get("_custom_scan_templates", []),
                all_templates=current_all_templates,
                all_severities=current_all_severities,
                protocols=list(options.get("nuclei_protocols") or []),
                enable_headless=bool(options.get("nuclei_headless")),
                enable_code=bool(options.get("nuclei_code")),
                enable_file=bool(options.get("nuclei_file")),
                allow_oast=bool(options.get("nuclei_oast")),
                **options.get("_custom_scan_limits", {}),
            )
            import shlex

            console.print(
                t("推荐/最终命令：", "Recommended/final command: ")
                + shlex.join(build_nuclei_command("nuclei", preview_plan, Path("APPROVED_TARGETS.txt"), Path("nuclei.jsonl")))
            )
        except ValueError as exc:
            return "failed", None, str(exc)
        render_scan_approval(
            targets=targets,
            template_ids=current_ids,
            severities=current_severities,
            reason=reason,
            all_templates=current_all_templates,
            all_severities=current_all_severities,
        )
        action = await _maybe_await(_prompt_scan_action()) or "cancel"
        if action == "selection":
            selection_enabled = not selection_enabled
            options["scan_ai_dedupe"] = selection_enabled
            selection_done = False
            context.pop("selection_error", None)
            targets = original_targets
            if not selection_enabled:
                context["selection"] = {"enabled": False, "targets": targets}
                context["targets"] = targets
            continue
        if action == "custom":
            from core.nuclei_guide import customize_plan
            from core.scans import ScanPlanRequest
            from utils import prompts as questionary

            parameters = await questionary.text(
                t("输入 Nuclei 参数：", "Nuclei parameters:"),
                instruction="-rl 5 -c 2 -timeout 10 -retries 0 -pt tcp -id redis-detect",
            ).ask_async()
            if parameters is not None:
                try:
                    base = ScanPlanRequest(
                        targets=targets,
                        template_ids=current_ids,
                        severities=current_severities,
                        templates=options.get("_custom_scan_templates", []),
                        protocols=list(options.get("nuclei_protocols") or []),
                        all_templates=current_all_templates,
                        all_severities=current_all_severities,
                        **options.get("_custom_scan_limits", {}),
                    )
                    custom = customize_plan(base, parameters)
                    current_ids, current_severities = custom.template_ids, custom.severities
                    options["_custom_scan_templates"] = custom.templates
                    current_all_templates, current_all_severities = custom.all_templates, custom.all_severities
                    options["nuclei_protocols"] = custom.protocols
                    for option, value in (
                        ("nuclei_headless", custom.enable_headless),
                        ("nuclei_code", custom.enable_code),
                        ("nuclei_file", custom.enable_file),
                        ("nuclei_oast", custom.allow_oast),
                    ):
                        options[option] = value
                    options["_custom_scan_limits"] = {
                        key: getattr(custom, key) for key in ("rate_limit", "concurrency", "request_timeout", "retries", "max_duration")
                    }
                except ValueError as exc:
                    console.print(f"[yellow]{exc}[/]")
            continue
        if action == "modify":
            modified = await _maybe_await(
                _prompt_scan_modify(
                    current_ids,
                    current_severities,
                    all_templates=current_all_templates,
                    all_severities=current_all_severities,
                )
            )
            if modified is None:
                continue
            current_ids, current_severities, current_all_templates, current_all_severities = modified
            if not current_all_severities:
                current_severities = align_scan_severities(current_ids, current_severities)
            continue
        if action == "report":
            return "report_only", None, None
        if action != "execute":
            return "declined", None, None
        if selection_enabled and context.get("selection_error"):
            console.print("[yellow]AI 筛选失败，尚不能执行。请切换关闭筛选或重新开启重试，再确认范围。[/]")
            continue
        break
    from core.scanner import NucleiScanner
    from core.scans import ScanApproval, ScanPlanRequest
    from service.store import JobStore

    store = approved = scan_root = None
    try:
        if not await _ensure_scan_component(machine=machine):
            return "component_install_declined", None, None
        from service.paths import database_url

        store = JobStore(database_url())
        approval = ScanApproval(
            store,
            secret=os.getenv("FOFAMAP_SCAN_APPROVAL_SECRET") or secrets.token_urlsafe(32),
            allow_private=settings.system.allow_private_network,
        )
        request = ScanPlanRequest(
            targets=targets,
            template_ids=current_ids,
            templates=options.get("_custom_scan_templates", []),
            severities=current_severities,
            all_templates=current_all_templates,
            all_severities=current_all_severities,
            protocols=list(options.get("nuclei_protocols") or []),
            **options.get("_custom_scan_limits", {}),
            enable_headless=bool(options.get("nuclei_headless")),
            enable_code=bool(options.get("nuclei_code")),
            enable_file=bool(options.get("nuclei_file")),
            allow_oast=bool(options.get("nuclei_oast")),
        )
        context["approved_plan"] = request.model_dump(mode="json")
        job, token = approval.create(request)
        approved = approval.consume(job["id"], token)
        store.update(approved["id"], status="running")
        output = Path(directory_name)
        scan_root = (
            output
            if output.is_absolute()
            else Path(options.get("_run_dir") or options.get("outdir") or settings.system.output_dir) / directory_name
        )

        last_print = 0.0

        def on_progress(event) -> None:
            nonlocal last_print
            if console.is_terminal:
                live.update(build_nuclei_progress(
                    event,
                    target_count=len(request.targets),
                    template_ids=["ALL（全部已安装模板）"] if current_all_templates else current_ids,
                ), refresh=True)
            elif time.monotonic() - last_print >= 5:
                console.print(f"Nuclei: {event.elapsed_seconds:.0f}s · requests={event.requests or 0} · matches={event.findings}")
                last_print = time.monotonic()

        with Live(
            build_nuclei_progress(
                None,
                target_count=len(request.targets),
                template_ids=["ALL（全部已安装模板）"] if current_all_templates else current_ids,
            ),
            console=console,
            auto_refresh=False,
            screen=True,
            transient=True,
        ) if console.is_terminal else nullcontext() as live:
            from utils.scan_runtime import cancellable_scan

            result = await cancellable_scan(NucleiScanner().run_plan(request, scan_root, on_progress=on_progress))
        artifact = str(result.artifact.resolve())
        store.update(approved["id"], status="completed", artifact_path=artifact)
        render_nuclei_results(result)
        return "completed", artifact, None
    except (ScanCancelled, asyncio.CancelledError):
        partial = scan_root / "nuclei.jsonl" if scan_root else None
        artifact = str(partial.resolve()) if partial and partial.is_file() else None
        if store is not None and approved is not None:
            store.update(approved["id"], status="cancelled", artifact_path=artifact,
                         error={"code": "cancelled", "message": "User cancelled; partial findings are not a completed scan"})
        console.print("[yellow]扫描已停止，子进程已回收；已生成的部分结果保留。[/]")
        return "cancelled", artifact, None
    except Exception as exc:
        from core.tool_errors import error_payload

        payload = error_payload(exc, tool="interactive_nuclei")
        error = payload["message"]
        partial = scan_root / "nuclei.jsonl" if scan_root else None
        artifact = str(partial.resolve()) if partial and partial.is_file() else None
        if store is not None and approved is not None:
            store.update(approved["id"], status="failed", error=payload, artifact_path=artifact)
        console.print(f"[bold red]Nuclei 扫描未完成：[/]{error}")
        return "failed", artifact, error


async def _ensure_scan_component(*, machine: bool = False) -> str | None:
    from core.nuclei_install import ensure_installed, needs_setup
    from core.scanner import resolve_nuclei_executable
    from utils import prompts as questionary
    from utils.onboarding import can_prompt

    executable = resolve_nuclei_executable()
    if not needs_setup(executable):
        return executable
    manual = t(
        "可从 https://github.com/projectdiscovery/nuclei/releases 下载对应平台程序，放入 PATH 或用 FOFAMAP_NUCLEI 指定路径。",
        "Download your platform binary from https://github.com/projectdiscovery/nuclei/releases, add it to PATH or set FOFAMAP_NUCLEI.",
    )
    if machine or not can_prompt():
        console.print(
            t(
                "Nuclei 尚未就绪，需要先取得安装同意，或手动安装。",
                "Nuclei needs setup; obtain installation consent or install it manually.",
            )
        )
        console.print(manual)
        return None
    accepted = await questionary.confirm(
        t(
            "Nuclei 或官方模板尚未安装完整。是否自动下载安装？Y=官方下载并继续，N=自行安装：",
            "Nuclei or its official templates need setup. Download automatically? Y=official download and continue; N=install manually:",
        ),
        default=False,
    ).ask_async()
    if accepted is not True:
        console.print(
            t(
                "已跳过安装，本次不执行扫描；查询结果与报告会保留。",
                "Installation skipped. This scan will not run; query results and reports are retained.",
            )
        )
        console.print(manual)
        return None
    return await ensure_installed(consent=True, progress=lambda message: console.print(message, markup=False))


def _print_run_usage(run: Any, router: Any) -> None:
    """Close the AI task with elapsed time and the tokens recorded on this router."""
    events = getattr(router, "events", None)
    if events is not None:
        run.route_events = [event.model_dump(mode="json") for event in events]
    if run.finished_at is None:
        run.finished_at = datetime.now(tz=run.started_at.tzinfo)
    render_run_usage(run)


async def _export_agent_assets(run: Any, options: dict[str, Any]) -> Path | None:
    if not options.get("save", True) or not run.assets:
        return None
    from core.agent import order_assets_by_confidence

    order_assets_by_confidence(run)
    base_fields = list(run.fields or [])
    if not base_fields:
        base_fields = list(dict.fromkeys(key for asset in run.assets for key in asset))
    english = options.get("report_lang") == "en"
    evidence_field = "Confidence" if english else "置信度"
    include_evidence = bool(run.asset_confidence) and evidence_field not in base_fields
    fields = [*base_fields, evidence_field] if include_evidence else base_fields
    records: list[AssetRecord] = []
    for index, asset in enumerate(run.assets):
        values = {field: asset.get(field) for field in base_fields}
        if include_evidence and index < len(run.asset_confidence):
            values[evidence_field] = GRADES.get(run.asset_confidence[index], UNGRADED).label("en" if english else "zh")
        records.append(AssetRecord(values=values))
    query = run.query or run.intent or "agent"
    path, format_name = _query_export_path(options, query, 1, 1)
    artifact, _ = await export_pages(records_to_pages(records, fields, query), path, format_name)
    if not _machine_output(options):
        extra = (
            t("（预览截断，完整计数见报告）", " (preview truncated; the report has the full count)")
            if getattr(run, "assets_truncated", False)
            else ""
        )
        console.print(f"[bold green]✓ {t('资产结果已导出：', 'Assets exported:')}[/][cyan]{artifact}[/]{extra}")
    return artifact


async def _agent_scan_and_report(run: Any, options: dict[str, Any], machine: bool, router: Any | None = None) -> tuple[str, str | None]:
    """Apply deterministic authorization, one-time approval and reporting around an AI scan recommendation."""
    from core.report import write_agent_report
    from core.scans import default_nuclei_template_ids

    if options.get("save", True) and not options.get("outfile"):
        _ensure_run_dir(options, run.query or run.intent or "agent")
    await _export_agent_assets(run, options)

    scan_status = "not_requested"
    scan_error: str | None = None
    if options.get("nuclei"):
        run.scan_requested_by_user = True
    override_ids = list(options.get("nuclei_ids") or [])
    if override_ids:
        run.scan_template_ids = list(dict.fromkeys(override_ids))
    override_severities = [item.strip().lower() for item in (options.get("severity") or "").split(",") if item.strip()]
    if override_severities:
        run.scan_severities = list(dict.fromkeys(override_severities))

    if run.error:
        scan_status = "blocked_by_agent_error"
    elif run.scan_requested_by_user and run.scan_targets:
        reason = run.scan_reason
        if not run.scan_recommended:
            scan_status = "user_requested_agent_not_recommended"
            reason = "用户明确要求扫描，但 AI 未推荐该范围。仍可执行、修改或仅生成报告。" + (
                f" AI 判断：{run.scan_reason}" if run.scan_reason else ""
            )
        template_ids = list(run.scan_template_ids or default_nuclei_template_ids())
        scan_root = Path(options.get("_run_dir") or options.get("outdir") or settings.system.output_dir)
        selection_context = {"intent": run.intent, "assets": [
            {**row, **({"confidence": run.asset_confidence[index]} if index < len(run.asset_confidence) else {})}
            for index, row in enumerate(run.assets)
        ]}
        scan_status, run.scan_artifact, scan_error = await _approve_and_execute_scan(
            targets=run.scan_targets[: options.get("scan_max_targets") or 200],
            template_ids=template_ids,
            severities=run.scan_severities,
            reason=reason,
            options=options,
            machine=machine,
            directory_name=str((scan_root / "nuclei").resolve()),
            selection_context=selection_context,
            router=router,
        )
        run.scan_selection = selection_context.get("selection", {})
        if "targets" in selection_context:
            run.scan_targets = selection_context["targets"]
        approved_plan = selection_context.get("approved_plan")
        if approved_plan:
            run.scan_template_ids = approved_plan["template_ids"] or (["all"] if approved_plan["all_templates"] else [])
            run.scan_severities = approved_plan["severities"] or (["all"] if approved_plan["all_severities"] else [])
            run.scan_protocols = approved_plan["protocols"]
            run.scan_limits = {
                key: approved_plan[key] for key in ("rate_limit", "concurrency", "request_timeout", "retries", "max_duration")
            }
    elif run.scan_recommended and not run.scan_requested_by_user:
        scan_status = "recommendation_only_no_user_authorization"
    elif run.scan_requested_by_user and not run.scan_targets:
        scan_status = "no_scan_targets"
    elif run.scan_requested_by_user and not run.scan_ready:
        scan_status = "incomplete_or_empty_scan_plan"

    if router is not None and scan_status == "completed" and run.scan_artifact:
        from core.agent import generate_scan_advice
        from providers.base import ProviderError

        try:
            await generate_scan_advice(
                run,
                router,
                language="en" if options.get("report_lang") == "en" else "zh",
            )
        except ProviderError as exc:
            if not machine:
                console.print(f"[yellow]模型未写出修复建议：{exc}[/]")

    if options.get("report", True):
        report_path = options.get("report_file")
        if report_path:
            destination = Path(report_path).expanduser()
        else:
            stamp = options.get("_run_stamp") or datetime.now().strftime("%Y%m%d_%H%M%S")
            destination = Path(options.get("_run_dir") or options.get("outdir") or settings.system.output_dir) / f"report_{stamp}.md"
        if router is not None:
            events = getattr(router, "events", None)
            if events is not None:
                run.route_events = [event.model_dump(mode="json") for event in events]
        run.finished_at = datetime.now()
        artifact = write_agent_report(
            run,
            destination,
            scan_status=scan_status,
            scan_error=scan_error,
            language=options.get("report_lang") or "zh",
        )
        run.report_artifact = str(artifact)
        if not machine:
            def show_report(label: str, path: Path) -> None:
                line = Text(f"✓ {label}  ", style="bold green")
                line.append(str(path), style="cyan")
                console.print(line)

            show_report(t("Markdown 报告已生成", "Markdown report written"), artifact)
            suffix = destination.suffix if destination.suffix.lower() in {".htm", ".html"} else ".html"
            html_artifact = artifact.with_suffix(suffix)
            if html_artifact.is_file():
                show_report(t("HTML 安全报告已生成", "HTML security report written"), html_artifact)
            english_html = artifact.with_name(f"{artifact.stem}.en{suffix}")
            if options.get("report_lang") == "both" and english_html.is_file():
                show_report(t("英文 HTML 报告已生成", "English HTML report written"), english_html)
        if run.action.value in {"host_query", "stat_query"}:
            from core.aggregate_excel import write_aggregate_excel

            excel_path = write_aggregate_excel(
                run, artifact.with_suffix(".xlsx"),
                language="en" if options.get("report_lang") == "en" else "zh",
            )
            if not machine:
                show_report(t("Excel 报告已生成", "Excel report written"), excel_path)
    return scan_status, scan_error


async def _route_query_request(client: FofaClient, options: dict[str, Any]) -> bool:
    """AI tool planning for -q only when --ai-fields is explicit, independent of final analysis."""
    from core.query_constraints import apply_query_constraints
    from core.tool_routing import ToolRoutingError, is_explicit_expression, plan_query_tools
    from providers.registry import ProviderRegistry, ProviderRouter

    original = str(options["query"])
    machine = _machine_output(options)
    if not machine:
        console.print(t("AI 正在理解需求并选择查询工具…", "AI is interpreting the request and selecting query tools…"), style="cyan")
    registry = ProviderRegistry(settings, execution_mode="interactive")
    router = ProviderRouter(registry)
    plan: dict[str, Any] = {}
    plan_artifact: Path | None = None
    try:
        def source_progress(stage: str, detail: str) -> None:
            if not machine:
                console.print(f"{stage} · {detail}", markup=False)

        plan = await plan_query_tools(router, original, getattr(client, "user_info", None) or {},
                                      web_search=options.get("deepseek_search"), progress=source_progress, caps={
            "max_records": options.get("max_records") or settings.search.max_records,
            "max_pages": _search_window(options)[1], "size": options.get("size") or settings.search.size,
            "analysis": bool(options.get("analysis")), "active_scan_requested": bool(options.get("nuclei")),
        })
        prepared = plan["steps"]
        for step in prepared:
            if step["tool"] == "batch_query" and step["target"]:
                from core.query_validation import validate_query

                queries = _combine_batch_queries(_load_batch(step["target"]), options.get("batch_group_size") or 100)
                if not queries or any(validate_query(query) or not is_explicit_expression(query) for query in queries):
                    raise ToolRoutingError(t("批量文件缺少有效查询，未提交文件中的自然语言。", "The batch file contains invalid queries."))
                step["queries"] = [apply_query_constraints(query, step["constraints"]) for query in queries]
        options["_tool_plan"] = plan
        plan["status"] = "planned"
        if options.get("save", True):
            if options.get("outfile"):
                destination = Path(options["outfile"]).expanduser()
                plan_artifact = destination.with_name(f"{destination.stem}.tool-plan.json")
            else:
                plan_artifact = _ensure_run_dir(options, original) / "tool-plan.json"
            plan_artifact.parent.mkdir(parents=True, exist_ok=True)
            plan_artifact.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
        if not machine:
            section(t("AI 查询工具计划", "AI query tool plan"),
                    t("由模型选择，参数与范围已校验", "Model-selected; parameters and scope validated"))
            for index, step in enumerate(prepared, 1):
                console.print(f'{index}. {step["tool"]} · {step["purpose"]}', markup=False)
        if prepared[0]["tool"] == "vulnerability_query":
            options["ai_query"], options["query"] = original, None
            options["_tool_routed"] = True
            options["_planning_only"] = True
            plan["status"] = "delegated"
            return False
        from core.fields import account_tier

        info = getattr(client, "user_info", None) or {}
        limits = SelectionPolicy(
            intent=original + "；" + str(options.get("field_intent") or ""),
            tier=account_tier(info.get("vip_level", info.get("level"))), size=options.get("size") or settings.search.size,
            max_records=options.get("max_records") or settings.search.max_records, max_pages=_search_window(options)[1],
        ).review(None)["constraints"]
        budget = {"max_records": limits["max_records"], "max_pages": limits["max_pages"], "records": 0, "pages": 0}
        options["_tool_search_budget"] = budget
        # Every step is prepared before the first request, avoiding partial work
        # followed by a preventable local syntax/constraint failure.
        for step_number, step in enumerate(prepared, 1):
            action = step["tool"]
            if action == "host_query":
                data = await client.host_profile(step["target"], detail=bool(options.get("host_detail", True)))
                if options.get("check_alive"):
                    step["liveness"] = await _probe_host_ports(data, step["target"])
                step["executed"] = True
                if machine:
                    _emit_json({"tool": action, "target": step["target"], "result": data}, options["output_format"])
                else:
                    render_host(data)
                continue
            if action == "stat_query":
                step["executed_queries"] = []
                for query in step["queries"]:
                    data = await client.stats(query, step["stats_fields"], size=5)
                    step["executed_queries"].append(query)
                    if machine:
                        _emit_json({"tool": action, "query": query, "fields": step["stats_fields"], "result": data},
                                   options["output_format"])
                    else:
                        render_stats(data, query)
                continue
            queries = list(step["queries"])
            if action == "icon_query":
                if budget["records"] >= budget["max_records"] or budget["pages"] >= budget["max_pages"]:
                    continue
                query = await IconHashCalculator.get_hash(step["target"])
                if not query:
                    raise ToolRoutingError(t("未能取得来源网站图标，未猜测 Hash 值。", "Could not fetch the favicon; no hash was guessed."))
                queries = [apply_query_constraints(query, step["constraints"])]
                if not machine:
                    console.print(t("已计算图标 Hash：", "Computed favicon hash: ") + queries[0], markup=False)
            step["compiled_queries"] = queries
            local = {**options, "query": None, "icon_query": None, "ai_query": None,
                     "field_intent": options.get("field_intent") or original}
            if options.get("outfile") and len(prepared) > 1:
                destination = Path(options["outfile"])
                local["outfile"] = destination.with_name(f"{destination.stem}_step{step_number}{destination.suffix}")
            await _run_searches(client, queries, local)
            step["executed"] = budget["pages"]
        plan["budget_used"] = dict(budget)
        plan["status"] = "completed"
        return True
    except (ValueError, asyncio.TimeoutError) as exc:
        plan["status"] = "failed"
        raise click.ClickException(str(exc) or t("AI 工具规划超时，未将自然语言直接发送到 FOFA。",
                                                 "AI tool planning timed out; the request was not sent as FOFA syntax.")) from exc
    except BaseException:
        plan["status"] = "failed"
        raise
    finally:
        if plan_artifact is not None:
            plan_artifact.write_text(json.dumps(plan, ensure_ascii=False, indent=2), encoding="utf-8")
        await registry.aclose()


async def _main_async(**options: Any) -> int:
    action = options.get("cmd")
    machine = _machine_output(options)
    if action == "schedule":
        from core.schedules import ScheduleRequest, write_schedule_index
        from service.scheduler import run_due, schedule_store

        try:
            schedules = schedule_store()
            operation = options.get("schedule_action") or "list"
            if operation in {"create", "update"}:
                if options.get("schedule_spec"):
                    request = ScheduleRequest.model_validate_json(options["schedule_spec"].read_text(encoding="utf-8"))
                else:
                    if not all(options.get(key) for key in ("schedule_name", "schedule_task", "schedule_when")):
                        raise click.UsageError("Provide --schedule-name, --schedule-task, --schedule-when (or --schedule-spec JSON)")
                    request = ScheduleRequest(
                        name=options["schedule_name"],
                        task=options["schedule_task"],
                        when=options["schedule_when"],
                        timezone=options["schedule_timezone"],
                        queries=list(options.get("schedule_queries") or []),
                        check_alive=options.get("check_alive") if options.get("_explicit_check_alive") else None,
                        language="en" if options.get("report_lang") == "en" else "zh",
                    )
                if operation == "update" and not options.get("schedule_id"):
                    raise click.UsageError("--schedule-id is required")
                item = schedules.update(options["schedule_id"], request) if operation == "update" else schedules.create(request)
                payload = {"schedule": item, "worker": schedules.worker_status()}
            elif operation == "run-due":
                payload = {"runs": await run_due(schedules, heartbeat=False)}
            elif operation in {"pause", "resume", "stop", "delete", "history"}:
                if not options.get("schedule_id"):
                    raise click.UsageError("--schedule-id is required")
                if operation == "history":
                    payload = {"runs": schedules.runs(options["schedule_id"])}
                elif operation == "stop":
                    payload = {"schedule": schedules.stop(options["schedule_id"])}
                elif operation == "delete":
                    payload = {"schedule": schedules.delete(options["schedule_id"])}
                else:
                    payload = {"schedule": schedules.set_enabled(options["schedule_id"], operation == "resume")}
            else:
                payload = {"schedules": schedules.list(), "worker": schedules.worker_status()}
            from service.paths import output_root

            index = write_schedule_index(schedules, output_root() / "schedules")
            payload["index"] = str(index)
            _emit_json(payload, options["output_format"] if machine else "json")
            return 0
        except (ValueError, KeyError) as exc:
            raise click.ClickException(str(exc)) from exc
    if action == "integrate":
        from core.integrations import (
            HOSTS,
            IntegrationError,
            export_skill,
            import_skill,
            integrate_host,
            integration_status,
            supported_hosts,
        )

        if options.get("check_stale"):
            requested = options.get("integration_agent")
            if not requested:
                raise click.UsageError(t("--check-stale 需要搭配 --agent <name|all>", "--check-stale requires --agent <name|all>"))
            if options.get("export_skill") or options.get("import_skill") or options.get("uninstall_integration"):
                raise click.UsageError(t("--check-stale 不能与导入、导出或卸载同时使用。",
                                         "--check-stale cannot be combined with import, export or removal."))
            targets = [host.id for host in HOSTS] if requested == "all" else [requested]
            states = [integration_status(target, scope=options["integration_scope"], root=options.get("project_root"))
                      for target in targets]
            ok = all(state["ok"] for state in states)
            _emit_json({"ok": ok, "integrations": states}, options["output_format"] if machine else "json")
            return 0 if ok else 1

        if options.get("export_skill") and options.get("import_skill"):
            raise click.UsageError(t("--export-skill 和 --import-skill 只能选择一项。", "Choose --export-skill or --import-skill."))
        if options.get("export_skill"):
            if options.get("dry_run"):
                _emit_json({"planned_skill_archive": str(options["export_skill"])}, options["output_format"] if machine else "json")
                return 0
            try:
                path = export_skill(options["export_skill"])
            except IntegrationError as exc:
                raise click.ClickException(str(exc)) from exc
            _emit_json({"skill_archive": str(path)}, options["output_format"] if machine else "json")
            return 0
        if options.get("import_skill"):
            if not options.get("integration_agent") or options["integration_agent"] == "all":
                raise click.UsageError(t("--import-skill 需要通过 --agent 指定单个宿主。", "--import-skill requires one --agent target."))
            try:
                changes = import_skill(
                    options["import_skill"],
                    options["integration_agent"],
                    scope=options["integration_scope"],
                    root=options.get("project_root"),
                    force=bool(options.get("force_integration")),
                    dry_run=bool(options.get("dry_run")),
                )
            except IntegrationError as exc:
                raise click.ClickException(str(exc)) from exc
            _emit_json({"skill_changes": changes}, options["output_format"] if machine else "json")
            return 0

        if options.get("list_integrations"):
            payload = {"hosts": supported_hosts(display_language=None if machine else language())}
            if machine:
                _emit_json(payload, options["output_format"])
            else:
                section(t("智能体集成支持矩阵", "Supported integrations"), t("MCP 与 Skill", "MCP and Skills"))
                delimiter = t("：", ": ")
                for host in payload["hosts"]:
                    console.print(
                        f"[bold cyan]{host['id']:<20}[/] MCP{delimiter}[green]{_support_label(host['mcp'])}[/]  "
                        f"Skill{delimiter}[green]{_support_label(host['skills'])}[/]"
                    )
                    if host["notes"]:
                        console.print(f"  [dim]{host['notes']}[/]")
            return 0
        requested = options.get("integration_agent")
        if not requested:
            raise click.UsageError(t("integrate 需要 --agent <name|all>，或使用 --list 查看支持矩阵。",
                                     "Use integrate with --agent <name|all> or --list to see supported integrations."))
        targets = [host.id for host in HOSTS] if requested == "all" else [requested]
        root = Path(options["project_root"]).expanduser() if options.get("project_root") else Path.cwd()
        try:
            results = [
                integrate_host(
                    target,
                    scope=options.get("integration_scope") or "user",
                    root=root,
                    server_command=options.get("server_command"),
                    uninstall=bool(options.get("uninstall_integration")),
                    dry_run=bool(options.get("dry_run")),
                    force=bool(options.get("force_integration")),
                    display_language=None if machine else language(),
                ).as_dict()
                for target in targets
            ]
        except IntegrationError as exc:
            raise click.ClickException(str(exc)) from exc
        payload = {"integrations": results}
        if machine:
            _emit_json(payload, options["output_format"])
        else:
            if options.get("uninstall_integration"):
                heading = t("智能体集成卸载", "Remove agent integrations")
            else:
                heading = t("智能体集成安装", "Install agent integrations")
            if options.get("dry_run"):
                heading += t("预览", " · Preview")
            scope = t("项目级", "Project") if options.get("integration_scope") == "project" else t("用户级", "User")
            section(heading, t(f"范围：{scope}", f"Scope: {scope}"))
            for result in results:
                console.print(
                    f"[bold green]✓ {result['target']}[/] · MCP {_support_label(result['mcp_support'])} · "
                    f"Skill {_support_label(result['skill_support'])}"
                )
                for change in result["changes"]:
                    console.print("  " + _integration_change(change), style="dim", markup=False)
                for note in result["notes"]:
                    console.print("  " + note, style="yellow", markup=False)
                if result["deeplink"]:
                    console.print(f"  [cyan]{result['deeplink']}[/]")
        return 0
    if action == "init":
        if machine:
            _emit_json({"config": "config/settings.example.yaml", "secrets": ".env.example"}, options["output_format"])
            return 0
        # Defensive fallback for programmatic callers. The normal human CLI
        # executes this synchronously before entering asyncio (see main()).
        return await asyncio.to_thread(_interactive_init)
    if action == "models":
        from providers.registry import ProviderRegistry
        from utils.model_setup import catalog_error, model_label

        registry = ProviderRegistry(settings, execution_mode="interactive")
        limit = asyncio.Semaphore(4)

        async def read_catalog(provider):
            async with limit:
                try:
                    return await provider.discover_catalog()
                except Exception as exc:
                    return {"error": catalog_error(exc)}

        try:
            results = await asyncio.gather(*(read_catalog(provider) for provider in registry.providers.values()))
            catalog = dict(zip(registry.providers, results, strict=True))
        finally:
            await registry.aclose()
        if machine:
            _emit_json(catalog, options["output_format"])
        else:
            section(t("模型目录", "Model catalog"), t("用 fofamap models --configure 选择模型", "Select with fofamap models --configure"))
            if not catalog:
                console.print(t("还没有配置模型。", "No models configured yet."))
            for name, rows in catalog.items():
                console.print(name, style="bold cyan", markup=False)
                if isinstance(rows, dict):
                    console.print(rows["error"], style="yellow", markup=False)
                    continue
                if not rows:
                    console.print(t("接口没有返回模型", "No models returned"), style="dim")
                for item in rows:
                    console.print("  " + model_label(item), markup=False, highlight=False)
        return 0
    if action == "fields":
        catalog = field_catalog()
        if machine:
            _emit_json(catalog, options["output_format"])
        else:
            render_field_catalog(catalog)
        return 0
    if action == "syntax":
        from core.syntax import syntax_catalog

        catalog = syntax_catalog()
        if machine:
            _emit_json(catalog, options["output_format"])
        else:
            section(t("FOFA 官方查询语法", "FOFA syntax reference"), catalog["source"])
            for item in catalog["operators"]:
                console.print(f"[bold cyan]{item['op']:<4}[/] {item['meaning']}")
            console.print()
            for item in catalog["query_fields"]:
                console.print(f"[bold]{item['field']:<16}[/] {item['example']:<42} [dim]{item['meaning']}[/]")
            for note in catalog["notes"]:
                console.print(f"[dim]· {note}[/]")
        return 0
    if action == "rules":
        from core.rules import rules_catalog

        catalog = rules_catalog(options.get("key_word") or options.get("rule") or "", category=options.get("rule_category") or "")
        if machine:
            _emit_json(catalog, options["output_format"])
        else:
            section("FOFA 规则库参考集",
                    f"{catalog['count']}/{catalog['total']} 条 · {catalog['official_category_count']} 个官网分类"
                    f" · {catalog['threat_count']} 条高危漏洞规则 · {catalog['source']}")
            console.print(f"[dim]{catalog['note']}[/]")
            if options.get("rule_categories"):
                console.print(f"[cyan]规则快照 {catalog['checked_at']} · 产品规则 {catalog['library_total']} "
                              f"（已确认 {catalog['verified_count']} / legacy {catalog['legacy_count']}）"
                              f" · 高危漏洞 {catalog['threat_count']}[/]")
                for item in catalog["category_summary"]:
                    suffix = ""
                    if item.get("kind") == "vulnerability":
                        suffix = " · 暴露面规则"
                    elif item.get("legacy_category"):
                        suffix = " · 旧分类兼容"
                    console.print(f"  [bold cyan]{item['name']:<18}[/] {item['count']:>4} 条 · 已确认 {item['verified']}{suffix}")
                return 0
            for category, rules in catalog["categories"].items():
                console.print(f"\n[bold green]{category}[/]")
                for rule in rules:
                    if rule.get("kind") == "vulnerability":
                        meta = " · ".join(
                            part for part in (
                                "/".join(rule.get("cve") or []),
                                rule.get("severity") or "",
                                "暴露面规则，不代表已确认漏洞",
                            ) if part
                        )
                        console.print(f"  [bold cyan]{rule['name']:<20}[/] {rule['query']} [dim]({meta})[/]")
                    else:
                        status = "" if rule["verified"] else " [dim](legacy)[/]"
                        console.print(f"  [bold cyan]{rule['name']:<20}[/] {rule['query']}{status}")
        return 0
    if action == "serve":
        from service.api import main as serve

        serve()
        return 0
    if options.get("update_nuclei"):
        executable = await _ensure_scan_component(machine=machine)
        if not executable:
            return 130
        from core.nuclei_guide import command_guide
        from core.scanner import nuclei_subprocess_env

        for flag in ("-update", "-ut"):
            updated = subprocess.run([executable, flag], check=False, env=nuclei_subprocess_env())  # noqa: S603
            if updated.returncode:
                raise click.ClickException(f"Nuclei update failed: {flag} (exit {updated.returncode})")
        await command_guide(refresh=True)
        console.print(t("Nuclei 更新后已刷新本机命令指南。", "Nuclei command guide refreshed after the update."))
        return 0

    queries: list[str] = []
    if options.get("query"):
        queries.append(options["query"])
    if options.get("bat_query"):
        batch_queries = _load_batch(options["bat_query"])
        queries.extend(_combine_batch_queries(batch_queries, options.get("batch_group_size") or 100))
    if options.get("icon_query"):
        if not machine:
            section(t("图标哈希计算", "Favicon hash"), options["icon_query"])
        try:
            icon_query = await IconHashCalculator.get_hash(options["icon_query"])
        except ValueError as exc:
            raise click.ClickException(str(exc)) from exc
        if not icon_query:
            raise click.ClickException("无法获取网站图标或计算哈希。")
        if not machine:
            console.print(f"[green]✓[/] 已生成 FOFA 语句：[bold cyan]{icon_query}[/]")
        queries.append(icon_query)
    if options.get("icon_file"):
        try:
            icon_query = IconHashCalculator.from_file(options["icon_file"])
        except ValueError as exc:
            raise click.ClickException(str(exc)) from exc
        if not machine:
            section(t("本地图标哈希计算", "Local favicon hash"), options["icon_file"])
            console.print(f"[green]✓[/] 已生成 FOFA 语句：[bold cyan]{icon_query}[/]")
        queries.append(icon_query)

    async with FofaClient() as client:
        if action == "account":
            data = await _account(client, machine)
            if machine:
                _emit_json(data, options["output_format"])
            return 0
        advisory_only = advisory_only_request(str(options.get("ai_query") or ""))
        if not advisory_only or options.get("host_query") or options.get("count_query"):
            await _account(client, machine)
        if options.get("query") and not options.get("_tool_routed"):
            if _query_uses_ai_planning(options):
                handled = await _route_query_request(client, options)
                if handled:
                    return 130 if options.get("_scan_cancelled") else 0
                queries = []
        if options.get("host_query"):
            target = str(options["host_query"]).strip().strip("'\"")
            data = await client.host_profile(target, detail=bool(options.get("host_detail", True)))
            if options.get("check_alive"):
                await _probe_host_ports(data, target)
            if machine:
                _emit_json(data, options["output_format"])
            else:
                section(t("主机聚合查询", "Host details"))
                render_host(data)
            _classic_aggregate_reports(
                "host_query", data, options, target=target,
                liveness=data.get("liveness") if isinstance(data.get("liveness"), dict) else None,
            )
            return 0
        if options.get("count_query"):
            fields = _fields(options.get("query_fields") or "country,port,org")
            data = await client.stats(options["count_query"], fields, size=options.get("size") or 5)
            if machine:
                _emit_json(data, options["output_format"])
            else:
                section(t("FOFA 统计聚合", "FOFA statistics"))
                render_stats(data, options["count_query"])
            _classic_aggregate_reports("stat_query", data, options, query=options["count_query"], fields=fields)
            return 0
        if options.get("ai_query"):
            from core.agent import AgentState, FofaAgent
            from providers.registry import ProviderRegistry, ProviderRouter

            if liveness_intent(str(options["ai_query"])) is False:
                options["check_alive"] = False
            registry = ProviderRegistry(settings, execution_mode="interactive")
            router = ProviderRouter(registry)
            live: Live | None = None
            live_started = False
            latest_page: SearchPage | None = None
            if not machine:
                section(
                    t("AI 任务助手", "AI assistant"),
                    t("实时展示执行阶段、查询语句和资产结果", "Live stages, queries, and assets"),
                )
                render_run_switches(**_run_switch_flags(options))
                if console.is_interactive:
                    live = Live("", console=console, refresh_per_second=8, transient=True)

            def on_progress(agent_run, _step) -> None:
                nonlocal live_started
                # Capture once after page processing, before the summary prompt is built.
                if _step and _step.state == AgentState.SUMMARIZE and options.get("_liveness"):
                    agent_run.liveness = options["_liveness"].summary("cli")
                if live is None:
                    return
                live.update(build_agent_progress(agent_run, latest_page), refresh=True)
                if not live_started:
                    live.start(refresh=True)
                    live_started = True

            async def on_page(agent_run, page, _page_number) -> None:
                nonlocal latest_page
                if options.get("check_alive") or options.get("include") or options.get("key_word"):
                    values = [record.values for record in page.records]
                    values, fields = await _apply_alive_and_local_filters(
                        values,
                        fields=list(agent_run.fields or page.fields),
                        options=options,
                    )
                    agent_run.fields = fields
                    page.fields = fields
                    page.records = [AssetRecord(values=item) for item in values]
                    options["_page_filters_applied"] = True
                latest_page = page
                on_progress(agent_run, None)

            need_page_observer = (not machine) or bool(options.get("check_alive") or options.get("include") or options.get("key_word"))
            try:
                try:
                    from core.exposure import wants_sample

                    run = await FofaAgent(client, router).run(
                        options["ai_query"],
                        scan_requested=bool(options.get("nuclei")),
                        max_records=options.get("max_records") or settings.search.max_records,
                        max_pages=_search_window(options)[1],
                        size=(options.get("size") or settings.search.size) if options.get("ai_fields") else 100,
                        fields=None if _use_smart_fields(options) else _fields(options.get("query_fields")),
                        smart_fields=_use_smart_fields(options),
                        ai_fields=bool(options.get("ai_fields")),
                        require_status_code=_needs_index_status(options),
                        on_progress=on_progress if not machine or options.get("check_alive") else None,
                        on_page=on_page if need_page_observer else None,
                        web_search=options.get("deepseek_search"),
                        report_language="en" if options.get("report_lang") == "en" else "zh",
                        sample=wants_sample(str(options.get("ai_query") or "")),
                        summarize=not options.get("_planning_only", False),
                        check_alive=bool(options.get("check_alive")),
                    )
                finally:
                    if live is not None and live_started:
                        live.stop()
                await _apply_agent_result_filters(run, options, machine=machine)
                if options.get("_liveness"):
                    run.liveness = _liveness_summary(options, snapshot=run.liveness)
                if not machine:
                    render_agent(run)
                if run.error:
                    if options.get("_interactive_recovery") and not run.assets and not run.result_count:
                        error = run.error
                        from core.models import FofaErrorCode
                        from providers.base import ProviderError

                        if error.get("code") in {
                            "model_auth_failed", "model_not_found", "model_provider_not_configured", "model_credential_not_allowed"
                        }:
                            raise ProviderError("Model configuration requires repair", code=error["code"])
                        if error.get("code") == "auth_failed":
                            raise FofaError(FofaErrorCode.AUTH_FAILED, "FOFA credentials require repair")
                    if not machine:
                        _print_run_usage(run, router)
                    if machine:
                        _emit_json(public_agent_run(run), options["output_format"])
                    return 2
                if not machine:
                    _print_run_usage(run, router)
                scan_status, _ = await _agent_scan_and_report(run, options, machine, router)
                if machine:
                    _emit_json(run, options["output_format"])
                return 130 if scan_status in {"declined", "cancelled"} else 0
            finally:
                await registry.aclose()
        if queries:
            await _run_searches(client, queries, options)
            return 130 if options.get("_scan_cancelled") else 0
    raise click.UsageError("请选择向导任务，或提供 -q/-ai/-hq/-cq/-ico/-bq 参数。")


class _LocalizedCommand(click.RichCommand):
    """Rich Click processes --help before the main callback runs."""

    def format_usage(self, ctx: click.Context, formatter: click.HelpFormatter) -> None:
        formatter.write_usage(ctx.command_path, " ".join(self.collect_usage_pieces(ctx)), prefix=t("用法：", "Usage:"))


@click.command(
    cls=_LocalizedCommand,
    options_metavar=t("[选项]", "[OPTIONS]"),
    context_settings={"help_option_names": ["-h", "--help"], "max_content_width": 120},
    help=t("FOFA 资产检索、导出、MCP 与多模型智能体。无参数启动交互式向导。",
           "FOFA asset search, exports, MCP and AI assistants. Run without arguments to open the interactive menu."),
)
@click.help_option("-h", "--help", help=t("显示帮助并退出。", "Show this help and exit."))
@click.version_option(VERSION, "-V", "--version", prog_name="FofaMap", help=t("显示版本并退出。", "Show the version and exit."))
@click.argument(
    "cmd", required=False, type=click.Choice(["account", "fields", "syntax", "rules", "serve", "init", "integrate", "models", "schedule"])
)
@click.option(
    "--agent",
    "integration_agent",
    type=click.Choice(
        [
            "all",
            "cursor",
            "codex",
            "claude",
            "claude-code",
            "opencode",
            "zcode",
            "z-code",
            "workbuddy",
            "work-buddy",
            "codebuddy",
            "pi",
            "pi-agent",
            "generic",
            "stdio",
            "deepseek-harness",
            "deepseek",
            "dsh",
            "lmstudio",
            "lm-studio",
            "openclaw",
            "hermes",
            "grok",
            "gork",
        ]
    ),
    help=t("安装目标；all 表示全部支持的智能体", "Installation target. Use all for every supported agent."),
)
@click.option(
    "--scope",
    "integration_scope",
    type=click.Choice(["user", "project"]),
    default="user",
    show_default=True,
    help=t("用户级或项目级", "User or project scope."),
)
@click.option(
    "--schedule-action",
    type=click.Choice(["menu", "create", "update", "list", "pause", "resume", "stop", "delete", "history", "run-due"]),
    default="list",
    help=t("计划任务操作，默认列出任务。", "Schedule operation. Lists tasks by default."),
)
@click.option("--schedule-name", help=t("计划任务名称", "Scheduled task name."))
@click.option("--schedule-task", help=t("计划任务测绘需求", "Task description."))
@click.option(
    "--schedule-when",
    help=t("例如每10分钟、每天早上8点、每周一9点、明天15:00",
           "Time or recurrence, such as every 10 minutes or Mondays at 09:00."),
)
@click.option("--schedule-timezone", default="Asia/Shanghai", help=t("IANA 任务时区", "IANA time zone for the task."))
@click.option(
    "--schedule-query", "schedule_queries", multiple=True,
    help=t("固定 FOFA 查询，可重复；用于跨期可比",
           "Fixed query for comparisons across runs. Repeatable."),
)
@click.option("--schedule-id", help=t("暂停、恢复或查看历史的任务 ID", "Task ID for pausing, resuming or viewing history."))
@click.option(
    "--schedule-spec", type=click.Path(exists=True, dir_okay=False, path_type=Path),
    help=t("完整计划任务 JSON",
           "JSON file containing the full task specification."),
)
@click.option("--export-skill", type=click.Path(path_type=Path), help=t("导出可导入的 .skill 包", "Export an importable .skill archive."))
@click.option(
    "--import-skill", type=click.Path(exists=True, dir_okay=False, path_type=Path),
    help=t("仅向指定宿主导入 .skill",
           "Import a .skill archive into the selected host."),
)
@click.option(
    "--check-stale", is_flag=True,
    help=t("只读核对已安装 Skill 的版本和内容哈希；不一致时非零退出",
           "Check the installed Skill version and file hashes without changes. Exit with a nonzero code for a mismatch."),
)
@click.option("--list", "list_integrations", is_flag=True, help=t("列出 MCP 与 Skill 支持情况", "List MCP and Skill support."))
@click.option(
    "--uninstall", "uninstall_integration", is_flag=True,
    help=t("仅移除 FofaMap 管理的配置与文件",
           "Remove only files and settings managed by FofaMap."),
)
@click.option("--dry-run", is_flag=True, help=t("只显示将发生的集成变更", "Preview integration changes without applying them."))
@click.option(
    "--server-command",
    default=None,
    help=t("覆盖宿主启动 MCP 的命令；默认自动写入当前 Python 与 mcp_server.py 的绝对路径",
           "Override the MCP launch command. The default uses absolute paths to this Python interpreter and mcp_server.py."),
)
@click.option(
    "--project-root", type=click.Path(file_okay=False, path_type=Path),
    help=t("项目级安装时的项目根目录",
           "Project root for a project installation."),
)
@click.option(
    "--force", "force_integration", is_flag=True,
    help=t("备份后替换同名、非 FofaMap 管理的 Skill/插件",
           "Back up and replace a conflicting unmanaged Skill or plugin."),
)
@click.option(
    "-init", "--init", "init_mode", is_flag=True,
    help=t("启动安全初始化向导（兼容旧用法）", "Open the setup wizard (legacy option)."),
)
@click.option(
    "-ai", "--ai-query",
    prompt=t("请描述 AI 侦察需求", "Describe the AI task"), prompt_required=False,
    help=t("AI 智能侦察（兼容 2.0）",
           "AI task (2.0 compatibility)."),
)
@click.option(
    "-q", "--query",
    prompt=t("请输入 FOFA 查询语句", "Enter a FOFA query"), prompt_required=False,
    help=t("FOFA 标准查询语句（手工模式）；自然语言请用 -ai 或搭配 --ai-fields",
           "FOFA expression for manual mode; use -ai or --ai-fields for AI interpretation."),
)
@click.option(
    "-hq", "--host-query",
    prompt=t("请输入 IP 或域名", "Enter an IP address or domain"), prompt_required=False,
    help=t("主机聚合画像（兼容 2.0）",
           "Host profile (2.0 compatibility)."),
)
@click.option(
    "--host-detail/--no-host-detail", default=True,
    help=t("Host 聚合是否返回端口详情（官方 detail 参数）",
           "Include port details in the host profile."),
)
@click.option(
    "--rule-categories", is_flag=True,
    help=t("配合 rules 列出全部分类和数量，不查询资产",
           "List rule categories and counts without requesting asset data."),
)
@click.option("--rule-category", help=t("配合 rules 按分类筛选，例如 工业控制 / 人工智能 / OA系统", "Filter the rule catalog by category."))
@click.option("--rule", help=t("按 FOFA 规则库名称生成 app= 查询，例如 ThinkPHP / 致远OA", "FOFA rule name for an application query."))
@click.option(
    "-cq", "--count-query",
    prompt=t("请输入统计查询语法", "Enter the statistics query"), prompt_required=False,
    help=t("统计聚合查询（兼容 2.0）",
           "Aggregated statistics (2.0 compatibility)."),
)
@click.option(
    "-ico", "--icon-query",
    prompt=t("请输入网站 URL", "Enter the website URL"), prompt_required=False,
    help=t("计算网站图标哈希并反查",
           "Website favicon lookup."),
)
@click.option("--icon-file", help=t("计算本地图标文件哈希并反查（最大 4 MiB）", "Local favicon file for lookup (up to 4 MiB)."))
@click.option(
    "-bq", "--bat-query",
    prompt=t("请输入批量查询文件", "Enter the batch file path"), prompt_required=False,
    help=t("每行一条查询语句的 TXT 文件",
           "TXT file containing one query per line."),
)
@click.option(
    "-f", "--query-fields",
    help=t("逗号分隔的返回字段；与 --smart-fields 同时出现时以智能选择为准",
           "Comma-separated output fields. --smart-fields takes precedence."),
)
@click.option(
    "--smart-fields/--no-smart-fields",
    default=None,
    help=t("按账号等级和任务智能选择返回字段与字段数；AI 模式默认开启",
           "Choose output fields based on the task and membership. On by default in AI mode."),
)
@click.option(
    "--ai-fields", is_flag=True,
    help=t("在 -q 上显式启用 AI 工具规划，并由已配置的模型按需求和账号等级选择字段与页数",
           "Opt -q into AI tool planning and model-selected fields and pages within membership and caps."),
)
@click.option(
    "--field-intent",
    help=t("普通搜索搭配 --ai-fields 使用，描述所需列和记录数（将发送给模型）",
           "Describe columns and row count for --ai-fields in ordinary searches. This text goes to the model."),
)
@click.option("-p", "--pages", type=click.IntRange(1, 10_000), default=None, help=t("最大查询页数", "Maximum number of pages."))
@click.option(
    "--size", type=click.IntRange(1, 10_000), default=None,
    help=t("检索每页条数；统计聚合时为每个维度 Top N（官方默认 5）",
           "Rows per page, or top N entries per dimension for statistics (default 5)."),
)
@click.option(
    "--max-records", type=click.IntRange(1, 1_000_000), default=None,
    help=t("本次最多返回记录数", "Maximum total rows for this run."),
)
@click.option(
    "--batch-group-size",
    type=click.IntRange(1, 100),
    default=100,
    show_default=True,
    help=t("批量 IP/域名每组组合成一条 OR 查询；1 表示不组合", "Batch group size. A value of 1 disables grouping."),
)
@click.option(
    "--full/--no-full", default=None,
    help=t("是否查询历史数据（默认跟随配置）", "Include historical data. Defaults to the saved setting."),
)
@click.option("--dedupe-by", help=t("明确的逗号分隔去重键", "Comma-separated deduplication keys."))
@click.option(
    "-k", "--key-word",
    help=t("在本地结果中筛选关键词，逗号表示任一匹配；-q 与 -ai 均支持",
           "Local keyword filter for -q and -ai. Match any comma-separated term."),
)
@click.option(
    "-i", "--include",
    help=t("仅保留指定状态码，例如 200,403；-q 与 -ai 均支持", "Keep only the listed status codes in -q and -ai results."),
)
@click.option(
    "--check-alive/--no-check-alive",
    default=settings.fast_check.check_alive,
    help=t("对返回目标主动发起 HTTP/TCP 连接，检查本次响应。仅限已授权范围",
           "Actively connect over HTTP or TCP to check responses. Use only within authorized scope."),
)
@click.option("-o", "--outfile", help=t("完整结果导出路径", "File path for the full export."))
@click.option("--outdir", help=t("默认导出目录", "Default export folder."))
@click.option("--export-format", type=click.Choice(["xlsx", "csv", "jsonl"]), help=t("导出文件格式", "Export file format."))
@click.option("--save/--no-save", default=True, help=t("自动保存完整结果（默认开启）", "Save all results automatically (on by default)."))
@click.option(
    "--display-rows",
    type=click.IntRange(1, 100_000),
    default=None,
    help=t("每页终端展示行数；默认显示本页全部返回行（可显式设上限用于预览）",
           "Terminal preview rows per page. All rows are shown by default."),
)
@click.option(
    "--output-format", type=click.Choice(["table", "json", "jsonl"]), default="table",
    help=t("终端输出格式",
           "Terminal output format."),
)
@click.option("--json", "json_output", is_flag=True, help=t("等价于 --output-format json", "Equivalent to --output-format json."))
@click.option("-n", "--nuclei", is_flag=True, help=t("查询后生成精确 Nuclei 计划并请求执行审批", "Prepare a Nuclei plan for approval."))
@click.option(
    "--scan-ai-dedupe/--no-scan-ai-dedupe", default=None,
    help=t("审批前由 AI 按任务筛选和去重候选；保留审计理由",
           "AI review and deduplication before approval, with an audit trail."),
)
@click.option(
    "--nuclei-id",
    "nuclei_ids",
    multiple=True,
    help=t("覆盖 AI 方案的 Nuclei 模板 ID，可重复；输入 all 使用全部已安装模板",
           "Nuclei template IDs for approval. Repeatable. The value all includes every installed template."),
)
@click.option(
    "--nuclei-protocol",
    "nuclei_protocols",
    multiple=True,
    type=click.Choice(["http", "tcp", "dns", "ssl", "headless", "websocket", "whois", "javascript", "code", "file"]),
    help=t("Nuclei 模板协议，可重复；非 Web 目标保留真实端口", "Nuclei template protocol for approval. Repeatable."),
)
@click.option(
    "--nuclei-headless", is_flag=True,
    help=t("在审批方案中启用 Headless 模板", "Include headless templates in the approval request."),
)
@click.option(
    "--nuclei-code", is_flag=True,
    help=t("在审批方案中启用可信 Code 模板", "Include trusted code templates in the approval request."),
)
@click.option("--nuclei-file", is_flag=True, help=t("在审批方案中启用 File 模板", "Include file templates in the approval request."))
@click.option("--nuclei-oast", is_flag=True, help=t("在审批方案中启用 OAST 外带交互", "Include OAST interactions in the approval request."))
@click.option(
    "--severity",
    help=t("Nuclei 严重级别，例如 medium,high,critical；输入 all 使用全部级别",
           "Severity levels for approval. The value all includes every level."),
)
@click.option(
    "--scan-max-targets", type=click.IntRange(1, 10_000), default=200,
    help=t("单次审批最多扫描目标数", "Maximum targets per approval."),
)
@click.option(
    "--deepseek-search/--no-deepseek-search",
    default=None,
    help=t("是否允许本次 AI 任务联网搜索。默认沿用模型设置，公告检索可能额外计费。",
           "Allow web search for this AI task. Defaults to the model setting. Advisory lookups may cost extra."),
)
@click.option(
    "--report/--no-report", default=True,
    help=t("自动生成报告：AI/宿主/统计/主机模式生成 Markdown、HTML，统计聚合与主机画像另生成 Excel",
           "Generate Markdown and HTML reports. Statistics and host profiles also include Excel."),
)
@click.option(
    "--report-file",
    help=t("报告路径，支持 .md、.html 和 .htm；统计聚合与主机画像同时生成同名 Excel",
           "Report path (.md, .html or .htm). Statistics and host profiles also produce an Excel workbook."),
)
@click.option(
    "--report-lang",
    type=click.Choice(["zh", "en", "both"]),
    default=None,
    help=t("HTML 报告语言。不传则跟随配置里的界面语言，默认中文；both 表示中英各一份。",
           "Report language. Defaults to the interface language. Choose both for Chinese and English HTML editions."),
)
@click.option(
    "-batch", "--batch", is_flag=True,
    help=t("兼容 2.0 无人值守标记（不会跳过扫描审批）",
           "Legacy unattended mode. Scan approval is still required."),
)
@click.option(
    "--update", is_flag=True,
    help=t("从 GitHub 检查并安装最新版 FofaMap，保留配置与报告",
           "Check GitHub for updates and install the latest FofaMap release while keeping settings and reports."),
)
@click.option("-up", "--update-nuclei", is_flag=True, help=t("更新 Nuclei 与模板", "Update Nuclei and its templates."))
@click.option(
    "--configure", is_flag=True,
    help=t("fofamap models --configure 直接配置模型并读取最新目录",
           "Open model setup and refresh the catalog with fofamap models --configure."),
)
@click.option("--setup-if-needed", is_flag=True, hidden=True)
@click.option(
    "--setup", is_flag=True,
    help=t("打开账号与模型配置引导，保存后立即验证", "Open account and model setup and verify the saved settings."),
)
def main(**options: Any) -> None:
    """FOFA 资产检索、导出、MCP 与多模型智能体。无参数启动交互式向导。"""
    set_language(settings.system.language)
    context = click.get_current_context()
    from click.core import ParameterSource

    options["_explicit_check_alive"] = context.get_parameter_source("check_alive") == ParameterSource.COMMANDLINE
    if options.get("ai_fields") and (options.get("query_fields") or options.get("smart_fields") is False):
        raise click.UsageError(t("--ai-fields 与 -f 或 --no-smart-fields 不能同时使用",
                                 "Use --ai-fields without -f or --no-smart-fields."))
    if options.get("field_intent") and (not options.get("ai_fields") or options.get("ai_query")):
        raise click.UsageError(t("普通搜索请用 --ai-fields 搭配 --field-intent，AI 任务直接使用需求描述",
                                 "Use --field-intent with --ai-fields for ordinary searches. AI tasks use their own description."))
    report_language_explicit = options.get("report_lang") is not None
    if options.get("report_lang") not in {"zh", "en", "both"}:
        options["report_lang"] = "en" if settings.system.language == "en" else "zh"
    if options.pop("json_output"):
        options["output_format"] = "json"
    if options.pop("init_mode"):
        options["cmd"] = "init"
    mapped_from_rule = False
    if options.get("rule") and not options.get("query") and options.get("cmd") != "rules":
        from core.rules import resolve_rule_query

        try:
            options["query"] = resolve_rule_query(options["rule"]).query
            mapped_from_rule = True
        except ValueError as exc:
            raise click.ClickException(str(exc)) from exc
    full_from_cli = options.get("full")
    explicit_alive = any(arg in sys.argv for arg in ("--check-alive", "--no-check-alive"))
    if options.get("full") is None:
        options["full"] = settings.search.full
    logger.set_enabled(settings.system.logger)
    machine = _machine_output(options)
    if not machine:
        print_banner()
        if mapped_from_rule:
            console.print(f"[green]✓[/] 规则库已映射为：[bold cyan]{options['query']}[/]")
    from utils.onboarding import can_prompt
    from utils.onboarding import setup as guided_setup
    from utils.self_update import update_cli as update_application

    def guided_credentials() -> int:
        return _edit_credentials(guided=True)

    settings_handlers = {
        "init": _interactive_init,
        "credentials": _edit_credentials,
        "provider": _edit_provider,
        "query_defaults": _edit_query_defaults,
        "export_defaults": _edit_export_defaults,
        "check_defaults": _edit_check_defaults,
        "language": _edit_language,
        "field_preferences": _edit_field_preferences,
        "setup": lambda: 0 if guided_setup(guided_credentials, _edit_provider, force=True) else 130,
        "update_app": lambda: update_application(machine=False),
        "update_nuclei": lambda: asyncio.run(_main_async(**{**options, "cmd": None, "update_nuclei": True})),
    }
    interactive = not machine and can_prompt()
    if options.pop("configure", False):
        if not interactive or options.get("cmd") != "models":
            raise click.UsageError(t("请在交互终端执行 fofamap models --configure", "Run fofamap models --configure in a terminal"))
        raise SystemExit(_edit_provider())
    options["_interactive_recovery"] = interactive
    account_checked = False
    model_checked = False
    try:
        if options.get("update"):
            from utils.self_update import update_cli

            raise SystemExit(update_cli(machine=machine))
        if options.get("setup_if_needed") or options.get("setup"):
            if not interactive:
                notice = t(
                    "请在交互终端运行 fofamap --setup，打开账号与模型配置引导。",
                    "Run fofamap --setup in an interactive terminal to open account and model setup.",
                )
                if machine:
                    _emit_json({"setup_required": True, "command": "fofamap --setup", "message": notice}, options["output_format"])
                else:
                    console.print(notice)
                return
            from utils.onboarding import setup

            if not setup(guided_credentials, _edit_provider, force=bool(options.get("setup"))):
                raise SystemExit(130)
            return
        navigation = Navigation()
        if interactive and not _has_task(options) and not settings.fofa.api_key:
            from utils.onboarding import first_run

            # Offer onboarding once. Local menus remain available if the user cancels.
            if first_run() and guided_setup(guided_credentials, _edit_provider):
                account_checked = True
                model_checked = bool(settings.routing.planner or settings.routing.default)
        menu_defaults = options
        while True:
            if not _has_task(options):
                # Discard cancelled form values, but pick up preferences saved during this session.
                if not report_language_explicit:
                    options["report_lang"] = language()
                if full_from_cli is None:
                    options["full"] = settings.search.full
                if not explicit_alive:
                    options["check_alive"] = settings.fast_check.check_alive
                menu_defaults = options
                draft_options = dict(menu_defaults)
                wizard_options = _wizard(draft_options, navigation)
                if wizard_options is None:
                    if draft_options.pop("_wizard_choice_made", False):
                        continue
                    return
                options = wizard_options
                options.pop("_wizard_choice_made", None)
                options["_from_wizard"] = True
            action = options.get("cmd")
            from_menu = options.get("_from_wizard", False)
            advisory_only = advisory_only_request(str(options.get("ai_query") or ""))
            needs_account = action == "account" or any(
                options.get(key) for key in ("query", "host_query", "count_query", "icon_query", "icon_file", "bat_query")
            ) or (options.get("ai_query") and not advisory_only)
            # Configured wizard tasks check their account as part of execution.
            # Opening preferences and viewing local documentation require no live account.
            if interactive and needs_account and not account_checked and (not from_menu or not settings.fofa.api_key):
                from utils.onboarding import ensure_account, ensure_model, first_run

                initial = first_run()
                if not ensure_account(_edit_credentials, configure_first=initial):
                    if from_menu:
                        options = menu_defaults
                        continue
                    raise SystemExit(130)
                account_checked = True
                if initial and not from_menu:
                    if not ensure_model(_edit_provider, first_run=True, required=bool(options.get("ai_query"))):
                        raise SystemExit(130)
                    model_checked = True
            if (
                interactive
                and (options.get("ai_query") or options.get("query") and options.get("ai_fields"))
                and not advisory_only
                and (not model_checked or not (settings.routing.planner or settings.routing.default))
            ):
                from utils.onboarding import ensure_model

                if not ensure_model(_edit_provider, required=True):
                    if from_menu:
                        options = menu_defaults
                        continue
                    raise SystemExit(130)
                model_checked = True
            if not machine and action == "schedule" and options.get("schedule_action") == "menu":
                from utils.schedule_ui import schedule_menu

                schedule_menu(from_menu=from_menu)
                if not from_menu:
                    return
                options = menu_defaults
                continue
            # questionary/prompt_toolkit manages its own event loop. Running the
            # init wizard inside asyncio.run() causes a nested-loop RuntimeError.
            if not machine and action in _SETTINGS_ACTIONS:
                try:
                    code = settings_handlers[action]()
                except click.Abort:
                    if not from_menu:
                        raise
                    code = 130
                if not from_menu:
                    raise SystemExit(code)
                if action in {"credentials", "init", "setup"}:
                    account_checked = False
                if action in {"provider", "init", "setup"}:
                    model_checked = False
                options = menu_defaults
                continue
            from providers.base import ProviderError

            try:
                code = asyncio.run(_main_async(**options))
            except FofaError as exc:
                from core.models import FofaErrorCode

                if from_menu and action == "account":
                    if exc.code == FofaErrorCode.AUTH_FAILED:
                        notice = t("账号验证失败，请在设置中修改账号与密钥。", "Verification failed. Choose Edit account in Settings.")
                    else:
                        notice = t("暂时无法读取账号状态，请稍后再试。", "Account status is temporarily unavailable. Try again later.")
                    console.print(notice, style="yellow")
                    options = menu_defaults
                    continue
                if not interactive or exc.code != FofaErrorCode.AUTH_FAILED:
                    raise
                from utils.onboarding import ensure_account

                console.print(t("FOFA 账号已失效，进入配置。", "FOFA credentials expired. Opening setup."))
                if _edit_credentials() == 130 or not ensure_account(_edit_credentials):
                    if from_menu:
                        options = menu_defaults
                        continue
                    raise SystemExit(130) from None
                account_checked = True
                continue
            except ProviderError as exc:
                if not interactive or exc.code not in {
                    "model_auth_failed",
                    "model_not_found",
                    "model_provider_not_configured",
                    "model_credential_not_allowed",
                }:
                    raise
                from utils.onboarding import ensure_model

                console.print(t("模型无法使用，进入模型配置。", "The model is unavailable. Opening model setup."))
                if _edit_provider() == 130 or not ensure_model(_edit_provider, required=True):
                    if from_menu:
                        options = menu_defaults
                        continue
                    raise SystemExit(130) from None
                model_checked = True
                continue
            if from_menu and (code == 130 or action in READ_ONLY):
                options = menu_defaults
                continue
            break
    except FofaError as exc:
        if machine:
            _emit_json({"error": exc.as_dict()}, options["output_format"])
        else:
            render_error(exc.code.value, exc.message, exc.alternatives)
        raise SystemExit(2) from exc
    except KeyboardInterrupt:
        if not machine:
            console.print(t("\n操作已取消。", "\nOperation cancelled."), style="yellow")
        raise SystemExit(130) from None
    raise SystemExit(code)


if __name__ == "__main__":
    main()
