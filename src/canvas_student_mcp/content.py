"""Compact rich text in Canvas tool results before FastMCP serializes them."""

import re
from functools import wraps

from html2text import HTML2Text

from .models import CanvasModel

_RICH_TEXT_FIELDS = {
    "bio",
    "body",
    "comment",
    "comments",
    "description",
    "last_message",
    "long_description",
    "message",
    "syllabus_body",
}


def _html_to_text(value: str) -> str:
    if not re.search(r"<[a-zA-Z][^>]*>", value):
        return value

    converter = HTML2Text()
    converter.body_width = 0
    converter.ignore_emphasis = True
    converter.images_to_alt = True
    return converter.handle(value).strip()


def _convert(value: object) -> object:
    if isinstance(value, CanvasModel):
        updates = {
            name: _html_to_text(item)
            if name in _RICH_TEXT_FIELDS and isinstance(item, str)
            else _convert(item)
            for name, item in value
        }
        return value.model_copy(update=updates)
    if isinstance(value, list):
        return [_convert(item) for item in value]
    if isinstance(value, dict):
        return {key: _convert(item) for key, item in value.items()}
    return value


def text_result(func):
    @wraps(func)
    async def wrapper(*args, **kwargs):
        return _convert(await func(*args, **kwargs))

    return wrapper
