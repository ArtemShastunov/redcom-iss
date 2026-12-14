"""Санитайзер rich-text полей оценок.

Храним HTML, разрешаем только `<p>`, `<br>`, `<span style="color: ...">`.
Всё остальное (script, style, on*, href, чужие CSS-свойства) — вырезается.
Плоский текст автоматически оборачивается в `<p>` с `<br>` для `\n`.

Используется:
  * `schemas.py` — валидация входящих payload'ов EvaluationIn/Patch;
  * `exporters/xlsx.py` — при экспорте стрипаем HTML через `strip_html`.
"""

from __future__ import annotations

import html as _html
import re

import nh3

_HTML_TAG_RE = re.compile(r"<[a-zA-Z/][^>]*>")
_STYLE_ATTR_RE = re.compile(r'style="([^"]*)"', re.IGNORECASE)
_VALID_COLOR_RE = re.compile(
    r"^(#[0-9a-fA-F]{3,8}"
    r"|rgb\(\s*\d{1,3}\s*,\s*\d{1,3}\s*,\s*\d{1,3}\s*\)"
    r"|rgba\(\s*\d{1,3}\s*,\s*\d{1,3}\s*,\s*\d{1,3}\s*,\s*(?:0|1|0?\.\d+)\s*\)"
    r"|[a-zA-Z]{3,20})$"
)


def _filter_style(match: re.Match[str]) -> str:
    """Оставляем только валидный `color: <safe>`. Остальное — долой."""
    parts = [p.strip() for p in match.group(1).split(";") if p.strip()]
    for part in parts:
        key, sep, val = part.partition(":")
        if not sep or key.strip().lower() != "color":
            continue
        val = val.strip()
        if _VALID_COLOR_RE.match(val):
            return f'style="color: {val}"'
    return ""


def sanitize_rich_text(value: str | None) -> str | None:
    """Публичный вход. Возвращает безопасный HTML или None."""
    if value is None or not value.strip():
        return None

    if not _HTML_TAG_RE.search(value):
        escaped = _html.escape(value)
        return "<p>" + escaped.replace("\n", "<br>") + "</p>"

    cleaned = nh3.clean(
        value,
        tags={"p", "br", "span"},
        attributes={"span": {"style"}},
        strip_comments=True,
    )
    cleaned = _STYLE_ATTR_RE.sub(_filter_style, cleaned).strip()
    cleaned = re.sub(r"\s+>", ">", cleaned)
    return cleaned or None


def strip_html(value: str | None) -> str | None:
    """Plain-текст из HTML. Для экспорта в Excel."""
    if value is None:
        return None
    if not _HTML_TAG_RE.search(value):
        return value
    text = re.sub(r"<br\s*/?>", "\n", value, flags=re.IGNORECASE)
    text = re.sub(r"</p\s*>", "\n", text, flags=re.IGNORECASE)
    text = re.sub(r"<[^>]+>", "", text)
    text = _html.unescape(text).strip()
    return text or None
