"""Interface language. Chinese is the default; English is chosen in setup."""

from __future__ import annotations

_LANGUAGE = "zh"


def language() -> str:
    return _LANGUAGE


def set_language(value: str | None) -> str:
    global _LANGUAGE
    _LANGUAGE = "en" if str(value or "").strip().lower() == "en" else "zh"
    return _LANGUAGE


def t(zh: str, en: str) -> str:
    return en if _LANGUAGE == "en" else zh


class StepText(str):
    """A progress callback receives a string. Reports can render either edition later."""

    zh: str
    en: str

    def __new__(cls, zh: str, en: str) -> StepText:
        message = super().__new__(cls, t(zh, en))
        message.zh, message.en = zh, en
        return message

    def __getnewargs__(self) -> tuple[str, str]:
        return self.zh, self.en

    def render(self, lang: str) -> str:
        return self.en if lang == "en" else self.zh
