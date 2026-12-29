"""Shared, non-billable model directory and setup prompts."""

from __future__ import annotations

import asyncio
from datetime import datetime, timezone
from typing import Any
from urllib.parse import urlsplit

from questionary import Choice

from config import ProviderProfile
from providers.base import ProviderError
from providers.catalog import ranked_models
from providers.http import HttpModelProvider
from providers.registry import MODEL_PRESETS, PRESETS_CHECKED_AT, apply_model_traits, with_preset_traits
from utils.cli_ui import console
from utils.i18n import t


def deepseek_search_supported(name: str, base_url: str) -> bool:
    """DeepSeek Search is only available through the official DeepSeek API endpoint."""
    if name != "deepseek":
        return False
    try:
        parsed = urlsplit((base_url or "").strip())
    except ValueError:
        return False
    return parsed.scheme == "https" and (parsed.hostname or "").lower().rstrip(".") == "api.deepseek.com"


def model_label(item: dict[str, Any]) -> str:
    parts = [item["id"]]
    if item.get("name") and item["name"] != item["id"]:
        parts.append(item["name"][:80])
    if item.get("created"):
        parts.append(datetime.fromtimestamp(item["created"], timezone.utc).date().isoformat())
    if item.get("context_window"):
        parts.append(t("上下文 ", "Context ") + f"{item['context_window']:,}")
    if item.get("max_output_tokens"):
        parts.append(t("输出上限 ", "Output limit ") + f"{item['max_output_tokens']:,}")
    if item.get("sampling_defaults"):
        parts.append(" ".join(f"{key}={value}" for key, value in item["sampling_defaults"].items()))
    if item.get("effort"):
        parts.append(t("思考 ", "Effort ") + "/".join(item["effort"]))
    elif item.get("thinking"):
        parts.append(t("支持思考", "Reasoning"))
    if item.get("vision"):
        parts.append(t("图像输入", "Image input"))
    if item.get("preset_fields"):
        parts.append(t("含预设参数", "Includes presets"))
    if item.get("deprecated"):
        parts.append(t("已弃用", "Deprecated"))
    if item.get("chat") is False:
        parts.append(t("非对话", "Non-chat"))
    return " · ".join(parts)


def catalog_error(exc: Exception) -> str:
    code = exc.code if isinstance(exc, ProviderError) else ""
    messages = {
        "model_auth_failed": t("密钥缺失或无目录权限", "Missing key or no catalog access"),
        "model_rate_limited": t("目录访问受限，请稍后重试", "Catalog rate limited, retry later"),
        "model_catalog_unavailable": t("接口不提供模型目录", "Model catalog unavailable"),
        "model_transport_error": t("目录连接失败或超时", "Catalog connection failed or timed out"),
        "model_response_error": t("目录格式异常或分页不完整", "Malformed or incomplete catalog"),
    }
    message = messages.get(code, t("无法读取模型目录", "Cannot load model catalog"))
    if isinstance(exc, ProviderError) and exc.status_code:
        message += f" (HTTP {exc.status_code})"
    return message


async def fetch_models(name: str, raw: dict[str, Any], entered: str) -> list[dict[str, Any]]:
    profile = ProviderProfile.model_validate({**raw, "api_key": raw.get("api_key") or raw.get("key") or ""})
    if entered:
        # A one-time credential must not be superseded by old environment/keychain values.
        profile = profile.model_copy(update={"api_key_env": "", "runtime_api_key": entered})
    provider = HttpModelProvider(name, profile, execution_mode="interactive")
    try:
        return await provider.discover_catalog()
    finally:
        await provider.aclose()


def _choose_model(
    prompts: Any, name: str, current: str, rows: list[dict[str, Any]], *, official: bool,
) -> dict[str, Any] | None:
    presets = MODEL_PRESETS.get(name, {}).get("models", []) if official else []
    available = ranked_models(rows, presets)
    if not rows:
        available = [with_preset_traits({"id": model}) for model in presets]
        notice = t("没有实时目录。可保留原配置或手填 ID。", "No live catalog. Keep the saved model or enter an ID.")
        if presets:
            notice += t(f" 也可选离线预设（{PRESETS_CHECKED_AT}）。", f" Offline presets available ({PRESETS_CHECKED_AT}).")
        console.print(notice, style="yellow")
    elif not available:
        console.print(t("未发现可推荐的对话模型。", "No eligible chat model found."), style="yellow")
    else:
        order = t("有日期的模型按时间倒序", "Dated models are newest first") if available[0].get("created") else t(
            "接口未给出日期，按预设和接口顺序排列", "No release dates. Using preset and API order"
        )
        console.print(order, style="dim")
    if current and not any(row["id"] == current for row in available):
        # Retain an explicit ID or alias even when an endpoint omits it.
        if rows:
            console.print(t("当前模型未列入可推荐的对话模型。可选择新模型或保留已有 ID。",
                            "The current ID is outside the suggested list. Choose a model or keep it."), style="yellow")
        available.append(with_preset_traits({"id": current, "saved_only": True}))
    # Use integer values so arbitrary model IDs cannot collide with menu actions.
    choices = []
    default = 0
    for index, row in enumerate(available):
        prefix = ""
        if row["id"] == current:
            default = index
            prefix = t("当前 · ", "Saved · ")
        elif index == 0 and rows:
            prefix = t("推荐 · ", "Suggested · ")
        choices.append(Choice(prefix + model_label(row), index))
    if choices:
        choices.append(Choice(t("手动填写模型 ID", "Enter a model ID"), -1))
        picked = prompts.select(
            t("选择模型（直接输入可筛选，参数自动匹配）", "Select a model (type to filter, automatic settings)"),
            choices=choices, default=default, use_search_filter=True, use_jk_keys=False,
        ).ask()
        if picked is None:
            return None
        if picked != -1:
            return available[picked]
    model = prompts.text(
        t("模型 ID", "Model ID"), default=current,
        validate=lambda value: bool(value.strip()) and value.isprintable(),
    ).ask()
    if not model or not model.strip():
        return None
    return next((item for item in rows if item["id"] == model.strip()), with_preset_traits({"id": model.strip()}))


def _advanced(prompts: Any, name: str, raw: dict[str, Any], selected: dict[str, Any]) -> bool:
    maximum = min(524288, selected.get("max_output_tokens") or 524288)
    limit = prompts.text(
        t(f"本次请求的输出上限（1–{maximum}）", f"Output token budget per request (1–{maximum})"),
        default=str(raw["max_output_tokens"]),
        validate=lambda value: value.isdecimal() and len(value) < 8 and 1 <= int(value) <= maximum,
    ).ask()
    if limit is None:
        return False
    raw["max_output_tokens"] = int(limit)
    levels = selected.get("effort") or []
    if levels:
        options = list(levels)
        if not selected.get("thinking_required"):
            options.insert(0, "disabled")
        effort = prompts.select(
            t("思考强度", "Reasoning effort"), choices=options,
            default=raw.get("reasoning_effort") if raw.get("reasoning_effort") in options else options[0],
        ).ask()
        if effort is None:
            return False
        raw["reasoning_effort"] = effort
    elif (
        selected.get("thinking") and not selected.get("thinking_required") and raw["protocol"] == "anthropic_messages"
        and selected.get("thinking_mode") != "adaptive"
    ):
        enabled = prompts.confirm(
            t("启用思考模式？", "Enable reasoning?"), default=raw.get("reasoning_effort") not in {None, "", "off", "disabled", "none"},
        ).ask()
        if enabled is None:
            return False
        raw["reasoning_effort"] = "enabled" if enabled else "disabled"
    if selected.get("vision") or raw.get("vision_enabled"):
        choice = prompts.confirm(t("允许图像输入？", "Allow image input?"), default=bool(raw.get("vision_enabled"))).ask()
        if choice is None:
            return False
        raw["vision_enabled"] = choice
    return True


def _address_ok(value: str) -> bool:
    try:
        url = urlsplit(value.strip())
        return bool(url.hostname and url.scheme in {"http", "https"} and not (url.username or url.password or url.query or url.fragment))
    except ValueError:
        return False


def configure_model(
    prompts: Any, name: str, existing: dict[str, Any] | None = None,
) -> tuple[dict[str, Any], str] | None:
    """Prepare a draft. Never touch disk, the keychain or the active route on cancellation."""
    spec = MODEL_PRESETS.get(name, {})
    raw = dict(existing or {})
    if not raw:
        protocol = spec.get("protocol", "openai_chat")
        if not spec:
            protocol = prompts.select(t("接口协议", "API protocol"),
                                      choices=["openai_chat", "openai_responses", "anthropic_messages", "ollama_native"]).ask()
            if not protocol:
                return None
        address = prompts.text(t("接口地址", "API address"), default=spec.get("base_url", ""), validate=_address_ok).ask()
        if not address:
            return None
        raw = {
            "protocol": protocol,
            "base_url": address.strip().rstrip("/"),
            "api_key_env": spec.get("api_key_env", "CUSTOM_MODEL_API_KEY"),
            "credential_kind": "none" if name in {"ollama", "lmstudio"} or protocol == "ollama_native" else "api_key",
            "structured_output_mode": "prompt" if name == "deepseek" else "auto",
        }
    if not existing and raw.get("credential_kind") == "none":
        raw["api_key_env"] = ""
    official = raw["base_url"].rstrip("/") == spec.get("base_url")
    entered = ""
    if not _address_ok(raw["base_url"]):
        console.print(t("请检查接口地址格式。地址中不能包含凭据或查询参数。",
                        "Check the endpoint URL. Remove embedded credentials and query parameters."), style="yellow")
        return None
    if raw.get("credential_kind") != "none" and not (name in {"ollama", "lmstudio"} and not raw.get("api_key_env")):
        # Never reuse a vendor secret when the user overrides the preset URL.
        if not existing and not official:
            raw["api_key_env"] = "CUSTOM_MODEL_API_KEY" if not spec else f"CUSTOM_{name.upper()}_API_KEY"
        host = urlsplit(raw["base_url"]).hostname or name
        console.print(t("读取模型目录 · ", "Read catalog · ") + host, markup=False, highlight=False)
        key = prompts.password(t("模型 API 密钥（留空沿用现有凭据）", "Model API key (blank keeps existing credentials)")).ask()
        if key is None:
            return None
        entered = key.strip()
        if not existing and not official and not entered:
            env_name = raw["api_key_env"]
            if not prompts.confirm(
                t(f"允许该接口使用 {env_name} 对应的凭据？", f"Allow this endpoint to use credentials for {env_name}?"), default=False,
            ).ask():
                return None
    rejected = False
    with console.status(t("正在获取模型和参数…", "Fetching model metadata…")):
        try:
            rows = asyncio.run(fetch_models(name, raw, entered))
        except (ProviderError, ValueError, OSError) as exc:
            console.print(catalog_error(exc), style="yellow", markup=False)
            rejected = isinstance(exc, ProviderError) and exc.code == "model_auth_failed" and bool(entered)
            rows = []
    if rejected and not prompts.confirm(
        t("新密钥无法读取目录，仍要使用该密钥继续离线配置？", "The new key cannot list models. Continue with this key offline?"),
        default=False,
    ).ask():
        return None
    current = raw.get("model", "")
    selected = _choose_model(prompts, name, current, rows, official=official)
    if selected is None:
        return None
    if selected["id"] != current:
        for key in ("thinking_mode", "reasoning_effort", "vision_enabled", "context_window"):
            raw.pop(key, None)
    raw["model"] = selected["id"]
    raw["max_output_tokens"] = int(raw.get("max_output_tokens", 32768))
    if not selected.get("saved_only") and (current != selected["id"] or rows):
        apply_model_traits(raw, selected)
    budget = raw["max_output_tokens"]
    effort = raw.get("reasoning_effort") or (t("关闭", "off") if name == "deepseek" else t("接口默认", "API default"))
    summary = t(f"采用自动参数 · 输出预算 {budget:,} · 思考 {effort}", f"Use settings · Output budget {budget:,} · Effort {effort}")
    choice = prompts.select(
        t("确认参数", "Confirm settings"),
        choices=[Choice(summary, "auto"), Choice(t("调整参数和可选功能", "Adjust limits and optional features"), "edit")],
    ).ask()
    if choice is None or (choice == "edit" and not _advanced(prompts, name, raw, selected)):
        return None
    if name == "deepseek" and deepseek_search_supported(name, str(raw.get("base_url") or "")):
        search_choice = prompts.confirm(
            t(
                "开启 DeepSeek Search 深度搜索？（每次 AI 任务仍可临时切换）",
                "Enable DeepSeek Search? (You can still switch it for each AI task)",
            ),
            default=True,
        ).ask()
        if search_choice is None:
            return None
        raw["search_enabled"] = bool(search_choice)
    elif name == "deepseek":
        raw["search_enabled"] = False
    return raw, entered
