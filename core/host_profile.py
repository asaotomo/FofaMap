"""Field extraction helpers for FOFA Host aggregation (detail and compact modes)."""

from __future__ import annotations

from typing import Any

from core.alive_status import order_host_ports

_LEVEL_NAMES = {
    "zh": {
        "5": "应用层",
        "4": "支持层",
        "3": "服务层",
        "2": "系统层",
        "1": "硬件层",
        "0": "无组件分层",
    },
    "en": {
        "5": "Application layer",
        "4": "Support layer",
        "3": "Service layer",
        "2": "System layer",
        "1": "Hardware layer",
        "0": "No component level",
    },
}


def _unique(values: list[str]) -> list[str]:
    return list(dict.fromkeys(value for value in values if value))


def host_port_rows(data: Any) -> list[dict[str, Any]]:
    """Detailed port rows from ``detail=true`` (already liveness-ordered by renderers)."""
    rows = data.get("ports") if isinstance(data, dict) else None
    return [row for row in rows if isinstance(row, dict)] if isinstance(rows, list) else []


def host_port_numbers(data: Any) -> list[str]:
    """Port values from detailed rows or the compact top-level ``port`` list."""
    numbers = [str(row.get("port")) for row in host_port_rows(data) if row.get("port") not in (None, "")]
    if not numbers and isinstance(data, dict):
        raw = data.get("port")
        if isinstance(raw, list):
            numbers = [str(item) for item in raw if item not in (None, "")]
        elif raw not in (None, ""):
            numbers = [str(raw)]
    return _unique(numbers)


def host_port_count(data: Any) -> int:
    return len(host_port_numbers(data))


def host_protocols(data: Any) -> list[str]:
    """Protocol values from detailed port rows or the compact top-level list."""
    protocols = [str(row.get("protocol") or "").strip() for row in host_port_rows(data)]
    protocols = _unique([item for item in protocols if item])
    if not protocols and isinstance(data, dict):
        raw = data.get("protocol")
        if isinstance(raw, list):
            protocols = _unique([str(item).strip() for item in raw if str(item or "").strip()])
        elif raw:
            protocols = [str(raw).strip()]
    return sorted(protocols)


def host_domains(data: Any) -> list[str]:
    """Associated domain names (a top-level list or a single string in some responses)."""
    raw = data.get("domain") if isinstance(data, dict) else None
    if isinstance(raw, list):
        return _unique([str(item).strip() for item in raw if str(item or "").strip()])
    if isinstance(raw, str):
        return [raw.strip()] if raw.strip() else []
    return []


def _product_name(product: dict[str, Any]) -> str:
    return str(product.get("product") or product.get("name") or "").strip()


def host_product_details(data: Any, lang: str = "zh") -> list[dict[str, Any]]:
    """Flatten product details while retaining the port/protocol they were observed on."""
    details: list[dict[str, Any]] = []
    for port in order_host_ports(host_port_rows(data)):
        for product in port.get("products") or []:
            if not isinstance(product, dict):
                continue
            name = _product_name(product)
            if not name:
                continue
            details.append(
                {
                    "port": port.get("port"),
                    "protocol": port.get("protocol"),
                    "product": name,
                    "company": str(product.get("company") or "").strip(),
                    "category": str(product.get("category") or "").strip(),
                    "level": product.get("level"),
                    "level_label": host_level_label(product.get("level"), lang),
                    "hardware": host_hardware_label(product, lang),
                }
            )
    return details


def host_product_names(data: Any) -> list[str]:
    """Distinct product labels from detail rows, falling back to the compact top-level list."""
    names = _unique([item["product"] for item in host_product_details(data) if item["product"]])
    if not names and isinstance(data, dict):
        raw = data.get("product")
        if isinstance(raw, list):
            names = _unique([str(item).strip() for item in raw if str(item or "").strip()])
        elif raw:
            names = [str(raw).strip()]
    return names


def host_categories(data: Any) -> list[str]:
    categories = _unique([item["category"] for item in host_product_details(data) if item["category"]])
    if not categories and isinstance(data, dict):
        raw = data.get("category")
        if isinstance(raw, list):
            categories = _unique([str(item).strip() for item in raw if str(item or "").strip()])
    return categories


def host_level_label(value: Any, lang: str = "zh") -> str:
    if value in (None, ""):
        return ""
    key = str(value).strip()
    label = _LEVEL_NAMES["en" if lang == "en" else "zh"].get(key)
    return f"{key} · {label}" if label else key


def _hardware_code(product: dict[str, Any]) -> Any:
    for key in ("soft_hard_code", "sort_hard_code"):
        if key in product and product[key] not in (None, ""):
            return product[key]
    return None


def host_hardware_label(value: Any, lang: str = "zh") -> str:
    """Interpret the Host product hardware marker (1 = hardware, otherwise not hardware)."""
    product = value if isinstance(value, dict) else {}
    code = _hardware_code(product) if product else value
    if code in (None, ""):
        return ""
    text = str(code).strip()
    if text.lower() in {"1", "1.0", "true"}:
        return "Hardware" if lang == "en" else "硬件"
    return "Non-hardware" if lang == "en" else "非硬件"


def host_product_columns(products: Any, lang: str = "zh") -> tuple[str, str, str]:
    """Display columns used by existing host tables (names, categories, translated levels)."""
    names: list[str] = []
    categories: list[str] = []
    levels: list[str] = []
    for product in products or []:
        if not isinstance(product, dict):
            continue
        name = _product_name(product)
        category = str(product.get("category") or "").strip()
        level = host_level_label(product.get("level"), lang)
        if name and name not in names:
            names.append(name)
        if category and category not in categories:
            categories.append(category)
        if level and level not in levels:
            levels.append(level)
    return ", ".join(names), ", ".join(categories), ", ".join(levels)
