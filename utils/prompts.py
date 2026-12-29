"""Consistent Esc/Ctrl+C cancellation for synchronous and asynchronous terminal prompts."""

from __future__ import annotations

import sys

import questionary as _questionary
from prompt_toolkit.key_binding import KeyBindings, merge_key_bindings
from prompt_toolkit.utils import get_cwidth
from questionary import Choice, Style
from questionary.prompts.common import InquirerControl
from questionary.styles import merge_styles_default
from rich import get_console
from rich.text import Text

from utils.i18n import t

_PROMPT_STYLE = Style([
    ("qmark", "bold fg:#7bd1d5"),
    ("question", "bold"),
    ("answer", "bold fg:#7bd1d5"),
    ("pointer", "bold fg:#7bd1d5"),
    ("separator", "nobold fg:#8fc6d4"),
    ("instruction", "nobold fg:#a4b3c5"),
    ("highlighted", "bold reverse fg:#7bd1d5 bg:#102936"),
])


def _prepare(question):
    app = getattr(question, "application", None)
    if app is None:
        return question
    bindings = KeyBindings()

    @bindings.add("escape")
    @bindings.add("c-c", eager=True)
    def cancel(event):
        event.app.exit(result=None)

    app.key_bindings = merge_key_bindings([app.key_bindings, bindings]) if app.key_bindings else bindings
    app.timeoutlen = 0.25
    app.ttimeoutlen = 0.1
    return question


def _hint(kwargs):
    _prompt_options(kwargs)
    original = kwargs.get("instruction")
    if original:
        kwargs["instruction"] = " ".join(original.splitlines()).strip()
    else:
        kwargs.pop("instruction", None)
    return kwargs


def _prompt_options(kwargs):
    kwargs["style"] = merge_styles_default([_PROMPT_STYLE, kwargs.get("style")])
    if "output" not in kwargs and not sys.stdout.isatty() and sys.stderr.isatty():
        from prompt_toolkit.output.defaults import create_output

        kwargs["output"] = create_output(stdout=sys.stderr)
    return kwargs


def select(message, choices, **kwargs):
    choices = list(choices)
    show_back = kwargs.pop("show_back", True)
    if not kwargs.get("instruction"):
        kwargs["instruction"] = (
            t("输入筛选 · ↑↓ 选择 · 回车确认", "Type to filter · ↑↓ Move · Enter to confirm")
            if kwargs.get("use_search_filter") else t("↑↓ 选择 · 回车确认", "↑↓ Move · Enter to confirm")
        )
    if show_back and not any(isinstance(choice, Choice) and choice.value is None for choice in choices):
        back = Choice(t("↩ 返回上一级", "↩ Back"))
        back.value = None
        choices.append(back)
    # Questionary marks the initial ``default`` with class:selected indefinitely,
    # while the moving cursor uses class:highlighted. With the default theme that
    # leaves a grey bar stuck on the old row. For single-select prompts, the only
    # highlighted row should be the current pointer position.
    question = _questionary.select(message, choices=choices, **_hint(kwargs))
    _clear_initial_selection(question)
    return _prepare(question)


def _clear_initial_selection(question) -> None:
    """Find the InquirerControl in a Questionary layout and drop its stale default selection."""
    application = getattr(question, "application", None)
    layout = getattr(application, "layout", None)
    root = getattr(layout, "container", None)
    if root is None:
        return
    pending = [root]
    seen: set[int] = set()
    while pending:
        node = pending.pop()
        if node is None or id(node) in seen:
            continue
        seen.add(id(node))
        if isinstance(node, InquirerControl):
            node.selected_options.clear()
            return
        if isinstance(node, (list, tuple)):
            pending.extend(node)
            continue
        for attribute in ("children", "content"):
            child = getattr(node, attribute, None)
            if child is not None and not callable(child):
                pending.append(child)


def _wrap_prompt(text: str, width: int) -> str:
    """PromptSession clips lines above the input unless explicitly wrapped."""
    return "\n".join(line.plain.rstrip() for line in Text(text).wrap(get_console(), max(2, width)))


def text(message, **kwargs):
    _hint(kwargs)
    original = kwargs.get("instruction") or ""
    if not original.startswith(("例如", "For example")):
        return _prepare(_questionary.text(message, **kwargs))

    from prompt_toolkit.document import Document
    from prompt_toolkit.lexers import SimpleLexer
    from prompt_toolkit.shortcuts import PromptSession
    from questionary.prompts.common import build_validator

    default = kwargs.pop("default", "")
    validate = kwargs.pop("validate", None)
    style = kwargs.pop("style", None)
    qmark = kwargs.pop("qmark", "?")
    kwargs.pop("instruction")
    kwargs.setdefault("lexer", SimpleLexer("fg:#e2e8f0"))

    def prompt_tokens():
        width = session.app.output.get_size().columns - 1
        heading = message.strip()
        example = "  " + original
        if get_cwidth(qmark + " " + heading + example) > width:
            heading = _wrap_prompt(heading, width - get_cwidth(qmark) - 1)
            example = "\n" + _wrap_prompt(original, width)
        return [
            ("class:qmark", qmark),
            ("class:question", " " + heading),
            ("fg:#a4b3c5 italic", example),
            ("", "\n"),
            ("fg:#7bd1d5 nobold", "  › "),
        ]

    session = PromptSession(prompt_tokens, style=style, validator=build_validator(validate), **kwargs)
    session.default_buffer.reset(Document(default))
    return _prepare(_questionary.Question(session.app))


def password(message, **kwargs):
    return _prepare(_questionary.password(message, **_hint(kwargs)))


def confirm(message, **kwargs):
    # confirm does not accept an instruction option on every supported Questionary version.
    return _prepare(_questionary.confirm(message, **_prompt_options(kwargs)))
