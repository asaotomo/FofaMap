"""Provider presets and explicit, auditable task routing."""

from __future__ import annotations

from typing import Any

from config import Config
from providers.base import ModelResult, ProviderError, RouteEvent
from providers.http import HttpModelProvider

MODEL_PRESETS: dict[str, dict[str, Any]] = {
    "openai": {
        "protocol": "openai_responses",
        "base_url": "https://api.openai.com/v1",
        "api_key_env": "OPENAI_API_KEY",
        "models": ["gpt-6.3-astra", "gpt-6.2-sol", "gpt-6-luna", "gpt-6.1-sol"],
    },
    "deepseek": {
        "protocol": "openai_chat",
        "base_url": "https://api.deepseek.com/v1",
        "api_key_env": "DEEPSEEK_API_KEY",
        "models": ["deepseek-flash", "deepseek-v4-pro"],
        "search": True,
    },
    "anthropic": {
        "protocol": "anthropic_messages",
        "base_url": "https://api.anthropic.com",
        "api_key_env": "ANTHROPIC_API_KEY",
        "models": ["claude-opus-5-6", "claude-fable-5-2", "claude-sonnet-5-6", "claude-haiku-5-5"],
    },
    "xai": {
        "protocol": "openai_chat",
        "base_url": "https://api.x.ai/v1",
        "api_key_env": "XAI_API_KEY",
        "models": ["grok-4.7"],
    },
    "gemini": {
        "protocol": "openai_chat",
        "base_url": "https://generativelanguage.googleapis.com/v1beta/openai",
        "api_key_env": "GEMINI_API_KEY",
        "models": ["gemini-4-carbon", "gemini-4-neon", "gemini-helium", "gemini-4-hydrogen"],
    },
    "kimi": {
        "protocol": "openai_chat",
        "base_url": "https://api.moonshot.cn/v1",
        "api_key_env": "MOONSHOT_API_KEY",
        "models": ["kimi-k3.1-pro", "kimi-k3.2-flash", "kimi-k3.1-pro-highspeed", "kimi-k3"],
    },
    "minimax": {
        "protocol": "openai_chat",
        "base_url": "https://api.minimax.cn/v1",
        "api_key_env": "MINIMAX_API_KEY",
        "models": ["MiniMax-M4", "MiniMax-M4-Highspeed", "MiniMax-M3.1-Flash"],
    },
    "mimo": {
        "protocol": "openai_chat",
        "base_url": "https://api.xiaomimimo.com/v1",
        "api_key_env": "MIMO_API_KEY",
        "models": ["mimo-v2.6-pro", "mimo-v2.6-flash", "mimo-v2.6-pro-ultraspeed"],
    },
    "siliconflow": {
        "protocol": "openai_chat",
        "base_url": "https://api.siliconflow.cn/v1",
        "api_key_env": "SILICONFLOW_API_KEY",
        "models": ["deepseek-ai/DeepSeek-V4.1-Flash", "deepseek-ai/DeepSeek-V4-Pro", "zai-org/GLM-5.3", "Pro/moonshotai/Kimi-K2.6"],
    },
    "zhipu": {
        "protocol": "openai_chat",
        "base_url": "https://open.bigmodel.cn/api/paas/v4",
        "api_key_env": "ZHIPU_API_KEY",
        "models": ["glm-5.4", "glm-5.3"],
    },
    "ollama": {
        "protocol": "ollama_native",
        "base_url": "http://127.0.0.1:11434",
        "api_key_env": "",
        "models": [],
    },
    "lmstudio": {
        "protocol": "openai_chat",
        "base_url": "http://127.0.0.1:1234/v1",
        "api_key_env": "",
        "models": [],
    },
}

PRESETS_CHECKED_AT = "2026-12-27"
RECOMMENDED_PROVIDER = "deepseek"
MODEL_PRESETS = {RECOMMENDED_PROVIDER: MODEL_PRESETS[RECOMMENDED_PROVIDER],
                 **{name: spec for name, spec in MODEL_PRESETS.items() if name != RECOMMENDED_PROVIDER}}

# Explicit facts from vendor documentation, not model-name pattern guesses.
_REQUIRED_THINKING = {
    "gpt-6.3-astra": ["low", "medium", "high", "xhigh", "max"],
    "gpt-6.2-sol": ["low", "medium", "high", "xhigh", "max"],
    "kimi-k3": ["low", "high", "max"],
    "glm-5.4": ["low", "high", "max"],
    "MiniMax-M4": ["low", "medium", "high", "xhigh", "max"],
    "MiniMax-M4-Highspeed": ["low", "medium", "high", "xhigh", "max"],
    "gpt-6.1-sol": ["low", "medium", "high", "xhigh", "max"],
    "gpt-6-astra": ["low", "medium", "high", "xhigh", "max"],
    "kimi-k3.1-pro": ["low", "high", "max"],
    "kimi-k3.1-pro-highspeed": ["low", "high", "max"],
    "kimi-k3.2-flash": ["low", "medium", "high", "xhigh", "max"],
    "glm-5.3": ["low", "high", "max"],
    "MiniMax-M3.1-Flash": ["low", "medium", "high", "xhigh", "max"],
}
_ADAPTIVE_THINKING = {
    "claude-opus-5-6": ["low", "medium", "high", "max"],
    "claude-fable-5-2": ["low", "medium", "high", "max"],
    "claude-sonnet-5-6": ["low", "medium", "high"],
    "claude-opus-5-5": ["low", "medium", "high", "max"],
    "claude-fable-5-1": ["low", "medium", "high", "max"],
    "claude-sonnet-5-5": ["low", "medium", "high"],
    "claude-haiku-5-5": ["low", "medium", "high"],
}
_LIMITS = {
    "gpt-6.3-astra": (1050000, 128000),
    "gpt-6.2-sol": (1050000, 128000),
    "gemini-4-carbon": (1048576, 65536),
    "gemini-4-neon": (1048576, 65536),
    "gemini-4-hydrogen": (1048576, 65536),
    "gemini-helium": (1048576, 65536),
    "deepseek-flash": (1048576, 393216),
    "deepseek-v4-pro": (1048576, 393216),
}


def preset_model_traits(model: str) -> dict[str, Any]:
    traits: dict[str, Any] = {}
    if model in _LIMITS:
        traits["context_window"], traits["max_output_tokens"] = _LIMITS[model]
    if model in _ADAPTIVE_THINKING:
        traits.update(thinking=True, thinking_required=True, thinking_mode="adaptive", effort=_ADAPTIVE_THINKING[model])
    elif model in _REQUIRED_THINKING:
        traits.update(thinking=True, thinking_required=True, thinking_mode="required", effort=_REQUIRED_THINKING[model])
    elif model in {"deepseek-flash", "deepseek-v4-pro"}:
        traits.update(thinking=True, effort=["low", "high", "max"])
    elif model == "grok-4.7":
        traits.update(thinking=True, effort=["low", "medium", "high", "xhigh"], context_window=500000)
    elif model in MODEL_PRESETS["mimo"]["models"]:
        traits.update(thinking=True, max_output_tokens=131072)
    return traits


def with_preset_traits(row: dict[str, Any]) -> dict[str, Any]:
    """Fill omissions only. The account's explicit capability flags always win."""
    merged = dict(row)
    inferred = []
    for key, value in preset_model_traits(row["id"]).items():
        if key == "effort" and row.get("effort_supported") is False:
            continue
        if key in {"thinking_mode", "thinking_required", "effort"} and row.get("thinking") is False:
            continue
        if key == "thinking_mode" and row.get("thinking_required") is False and value == "required":
            continue
        if row.get(key) is None or (key == "effort" and not row.get(key)):
            merged[key] = value
            inferred.append(key)
    if inferred:
        merged["preset_fields"] = inferred
    return merged


def apply_model_traits(raw: dict[str, Any], selected: dict[str, Any] | None = None) -> None:
    """Apply a chosen snapshot without enabling optional features or increasing a user's budget."""
    model = str(raw.get("model") or "")
    traits = selected if selected is not None else preset_model_traits(model)
    if traits.get("context_window"):
        raw["context_window"] = traits["context_window"]
    if traits.get("thinking") is False or traits.get("thinking_required") is False:
        raw["thinking_mode"] = traits.get("thinking_mode", "auto")
    elif traits.get("thinking_mode"):
        raw["thinking_mode"] = traits["thinking_mode"]
    levels = traits.get("effort") or []
    current = raw.get("reasoning_effort")
    if traits.get("thinking_required") and levels and current not in levels:
        raw["reasoning_effort"] = "low" if "low" in levels else levels[0]
    elif traits.get("thinking") is False or traits.get("effort_supported") is False:
        raw["reasoning_effort"] = None
    elif levels and current not in [*levels, "disabled", "off", "none"]:
        raw["reasoning_effort"] = traits.get("default_effort")
    limit = traits.get("max_output_tokens")
    if limit:
        raw["max_output_tokens"] = min(int(raw.get("max_output_tokens", 32768)), limit, 524288)
    if traits.get("vision") is False:
        raw["vision_enabled"] = False


def sync_builtin_profiles(data: dict[str, Any]) -> list[str]:
    """Seed absent cloud presets only for callers explicitly requesting initial defaults."""
    providers = data.setdefault("providers", {})
    changed = []
    for name, spec in MODEL_PRESETS.items():
        if name not in providers and spec["models"]:
            raw = {
                "protocol": spec["protocol"], "base_url": spec["base_url"],
                "model": spec["models"][0], "api_key_env": spec["api_key_env"],
                "structured_output_mode": "prompt" if name == "deepseek" else "auto",
            }
            apply_model_traits(raw)
            providers[name] = raw
            changed.append(name)
    return changed


class ProviderRegistry:
    def __init__(self, config: Config, *, execution_mode: str = "service") -> None:
        self.config = config
        self.execution_mode = execution_mode
        self.providers = {
            name: HttpModelProvider(name, profile, execution_mode=execution_mode) for name, profile in config.providers.items()
        }

    def get(self, name: str) -> HttpModelProvider:
        if name not in self.providers:
            raise ProviderError(
                f"AI 提供商 {name!r} 尚未配置。",
                code="model_provider_not_configured",
                hint="运行 `fofamap init` 重新配置 AI 提供商、模型 ID 和 API 密钥。",
            )
        return self.providers[name]

    async def aclose(self) -> None:
        for provider in self.providers.values():
            await provider.aclose()


class ProviderRouter:
    def __init__(self, registry: ProviderRegistry) -> None:
        self.registry = registry
        self.events: list[RouteEvent] = []

    def _profile_for_task(self, task: str) -> str:
        routing = self.registry.config.routing
        configured = getattr(routing, "planner" if task in {"field_selection", "constraints"} else task, "")
        if task == "reflector" and not configured:
            configured = routing.query_repair
        return configured or routing.default

    def primary_provider(self, task: str) -> HttpModelProvider | None:
        return self.registry.providers.get(self._profile_for_task(task))

    async def generate(self, task: str, *, system: str, prompt: str, schema: dict[str, Any] | None = None) -> ModelResult:
        primary = self._profile_for_task(task)
        if not primary:
            raise ProviderError(
                f"任务 {task!r} 没有配置可用的 AI 提供商。",
                code="model_provider_not_configured",
                hint="运行 `fofamap init`，选择 AI 提供商并配置默认模型。",
            )
        candidates = [primary]
        routing = self.registry.config.routing
        if routing.allow_cross_provider_fallback:
            candidates.extend(name for name in routing.fallbacks if name != primary)
        last_error: ProviderError | None = None
        for index, name in enumerate(candidates):
            provider = self.registry.get(name)
            try:
                # The column selector owns a shared budget for JSON, column and page errors.
                options = {"structured_retries": 0} if task == "field_selection" else {}
                result = await provider.generate(system=system, prompt=prompt, schema=schema, **options)
                self.events.append(
                    RouteEvent(
                        task=task,
                        provider=name,
                        model=result.model,
                        reason=f"fallback after: {last_error.code}" if last_error else "configured task route",
                        fallback=index > 0,
                        input_tokens=result.input_tokens,
                        output_tokens=result.output_tokens,
                    )
                )
                return result
            except ProviderError as exc:
                last_error = exc
                if index == 0 and (not routing.allow_cross_provider_fallback or not exc.retryable):
                    raise
        raise last_error or ProviderError("all configured providers failed")
