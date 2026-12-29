"""Normalize model metadata without assuming all compatible APIs publish the same fields."""

from __future__ import annotations

import math
import re
from datetime import datetime, timezone
from typing import Any

from providers.base import ProviderError

# Only a fallback for IDs without explicit modalities. These endpoints cannot
# serve a text conversation, even if they are in the same /models response.
_NON_CHAT = re.compile(
    r"(?:^|[/_.:-])(?:embeddings?|embed|rerank(?:er)?|whisper|tts|stt|transcribe|moderation|"
    r"realtime|image(?:s)?|imagen|video|audio|speech|sora|dall-e|veo|asr|music|internal-model)(?:$|[/_.:-])", re.I
)
_EFFORTS = ("minimal", "low", "medium", "high", "xhigh", "max")


def _dict(value: Any) -> dict[str, Any]:
    return value if isinstance(value, dict) else {}


def _positive(*values: Any) -> int | None:
    for value in values:
        if isinstance(value, str) and re.fullmatch(r"[0-9]{1,12}", value):
            value = int(value)
        if type(value) is int and 0 < value < 10**12:
            return value
    return None


def _supported(value: Any) -> bool | None:
    if isinstance(value, dict):
        value = value.get("supported")
    return value if isinstance(value, bool) else None


def _words(value: Any) -> set[str]:
    if isinstance(value, list):
        value = " ".join(part for part in value if isinstance(part, str))
    return set(re.findall("[a-z0-9]+", value.lower())) if isinstance(value, str) else set()


def _time(value: Any) -> int | None:
    if isinstance(value, str) and "-" in value:
        try:
            value = re.sub(r"(:\d{2})\.\d+", r"\1", value)
            stamp = datetime.fromisoformat(value.replace("Z", "+00:00"))
            if stamp.tzinfo is None:
                stamp = stamp.replace(tzinfo=timezone.utc)
            return _positive(int(stamp.timestamp()))
        except (ValueError, OverflowError, OSError):
            return None
    stamp = _positive(value)
    return stamp if stamp and stamp <= 253402300799 else None


def catalog_traits(item: dict[str, Any]) -> dict[str, Any]:
    """Keep unknown separate from false. Image *output* is not vision input."""
    caps = _dict(item.get("capabilities"))
    flags = _words(item.get("capabilities"))
    arch = _dict(item.get("architecture"))
    modality = str(arch.get("modality") or item.get("modality") or "").partition("->")
    inputs = _words(item.get("input_modalities") or arch.get("input_modalities") or modality[0] or item.get("modalities"))
    outputs = _words(item.get("output_modalities") or arch.get("output_modalities") or modality[2])
    vision = _supported(caps.get("image_input", caps.get("vision", caps.get("image"))))
    if vision is None and (inputs or flags):
        vision = bool((inputs | flags) & {"image", "vision"})

    effort = _dict(item.get("effort"))
    nested = _dict(caps.get("effort"))
    reasoning = _dict(caps.get("reasoning"))
    local = _dict(item.get("thinking"))
    choices = (
        effort.get("supported_levels") or item.get("supported_efforts") or item.get("reasoning_efforts")
        or caps.get("reasoning_effort") or reasoning.get("allowed_options") or local.get("values")
        or [key for key in _EFFORTS if _supported(nested.get(key))]
    )
    levels = list(dict.fromkeys(
        val.strip() for val in (choices if isinstance(choices, list) else [])
        if isinstance(val, str) and re.fullmatch(r"[a-zA-Z0-9_-]{1,32}", val.strip()) and val.strip().lower() not in {"off", "on", "none"}
    ))
    default = effort.get("default_level") or caps.get("default_reasoning_effort") or reasoning.get("default") or local.get("default")
    thinking = _supported(caps.get("thinking", caps.get("reasoning")))
    if thinking is None:
        thinking = _supported(item.get("thinking", item.get("supports_reasoning", item.get("reasoning"))))
    if local.get("values") == [False]:
        thinking = False
    if thinking is None and (levels or "thinking" in flags or default is True or _supported(nested) or _supported(reasoning)):
        thinking = True
    types = _dict(_dict(caps.get("thinking")).get("types"))
    result: dict[str, Any] = {
        "effort": levels if thinking is not False else [],
        "thinking": thinking,
        "vision": vision,
        "tool_calling": _supported(caps.get("trained_for_tool_use", caps.get("tool_calling"))),
        "structured_output": _supported(caps.get("structured_outputs", caps.get("structured_output"))),
        "streaming": _supported(caps.get("streaming")),
    }
    if default in result["effort"]:
        result["default_effort"] = default
    if _supported(nested) is False:
        result["effort"] = []
        result["effort_supported"] = False
        result.pop("default_effort", None)
    if _supported(types.get("adaptive")):
        result["thinking_mode"] = "adaptive"
    if types and _supported(types.get("disabled")) is not None:
        result["thinking_required"] = not _supported(types["disabled"])
    elif isinstance(item.get("thinking_required"), bool):
        result["thinking_required"] = item["thinking_required"]
        if item["thinking_required"]:
            result["thinking_mode"] = "required"
    if thinking is False:
        result.pop("thinking_required", None)
        result.pop("thinking_mode", None)
    if flags:
        result["tool_calling"] = "tools" in flags
    methods = item.get("supportedGenerationMethods")
    if isinstance(methods, list):
        result["chat"] = "generateContent" in methods and (not outputs or "text" in outputs)
    elif item.get("type") in ("embedding", "decision", "rerank", "image", "audio", "llm"):
        result["chat"] = item["type"] == "llm"
    elif outputs:
        result["chat"] = "text" in outputs
    elif flags & {"completion", "embedding", "speech"}:
        result["chat"] = "completion" in flags
    return result


def model_info(item: dict[str, Any], *, gemini: bool = False) -> dict[str, Any] | None:
    model = item.get("id") or item.get("key") or item.get("name") or item.get("model")
    if not isinstance(model, str) or not model.strip() or not model.isprintable() or len(model) > 512:
        return None
    model = model.strip()
    if gemini:
        model = model.removeprefix("models/")
        if not model:
            return None
    info = _dict(item.get("model_info"))
    architecture = info.get("general.architecture")
    details = _dict(item.get("details"))
    top = _dict(item.get("top_provider"))
    name = item.get("display_name") or item.get("displayName") or item.get("name")
    row = {
        "id": model,
        "name": name if isinstance(name, str) and name.isprintable() else model,
        "context_window": _positive(
            item.get("context_window"), item.get("context_length"), item.get("max_context_length"),
            item.get("max_input_tokens"), item.get("inputTokenLimit"), item.get("max_model_len"),
            top.get("context_length"), details.get("context_length"), info.get(f"{architecture}.context_length"),
        ),
        "max_output_tokens": _positive(
            item.get("max_output_tokens"), item.get("max_completion_tokens"), item.get("outputTokenLimit"),
            item.get("max_tokens"), top.get("max_completion_tokens"),
        ),
        "created": _time(item.get("created") or item.get("created_at") or item.get("modified_at")),
        **catalog_traits(item),
    }
    # Published sampling defaults are informational. Omit them from requests so
    # the service can apply its own protocol-specific behavior.
    defaults = {}
    for key, native in (("temperature", "temperature"), ("top_p", "topP"), ("top_k", "topK")):
        value = item.get(native, item.get(key))
        if type(value) in (int, float) and 0 <= value < 10**9 and math.isfinite(value):
            defaults[key] = value
    if defaults:
        row["sampling_defaults"] = defaults
    if item.get("lifecycle") in ("deprecated", "retired") or item.get("deprecated") is True or item.get("shutdown_date"):
        row["deprecated"] = True
    if "chat" not in row and _NON_CHAT.search(model):
        row["chat"] = False
    return row


def parse_page(data: dict[str, Any], *, gemini: bool = False) -> list[dict[str, Any]]:
    rows = data.get("data")
    if rows is None:
        rows = data.get("models")
    if not isinstance(rows, list):
        raise ProviderError("Invalid model catalog", code="model_response_error")
    return [entry for row in rows if isinstance(row, dict) and (entry := model_info(row, gemini=gemini))]


def ranked_models(rows: list[dict[str, Any]], presets: list[str]) -> list[dict[str, Any]]:
    """Prefer dated releases. Never parse a version or capability out of a provider's model ID."""
    candidates = [row for row in rows if row.get("chat") is not False and not row.get("deprecated")]
    priority = {value: rank for rank, value in enumerate(presets)}
    return sorted(candidates, key=lambda row: (-(row.get("created") or 0), priority.get(row["id"], len(priority))))
