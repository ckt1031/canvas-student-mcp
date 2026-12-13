"""Canvas wiki page models."""

from .base import CanvasModel


class CanvasPage(CanvasModel):
    """Canvas course page summary."""

    page_id: int
    url: str
    title: str
    created_at: str
    updated_at: str
    html_url: str
    published: bool
    front_page: bool
    locked_for_user: bool
    hide_from_students: bool
    todo_date: str | None


class CanvasPageDetail(CanvasPage):
    """Canvas course page including HTML body."""

    body: str | None


__all__ = ["CanvasPage", "CanvasPageDetail"]
