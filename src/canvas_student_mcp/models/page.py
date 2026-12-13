"""Canvas wiki page models."""

from .base import CanvasModel


class CanvasPageEditor(CanvasModel):
    """User who last edited a page, as sent in last_edited_by."""

    id: int
    anonymous_id: str
    display_name: str
    avatar_image_url: str
    html_url: str
    pronouns: str | None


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
    # Always sent; null until a todo date is set on the page.
    todo_date: str | None
    # Always sent; null while the page has no scheduled publish time.
    publish_at: str | None
    editing_roles: str
    # Omitted entirely on some courses, and null where no editor is recorded.
    last_edited_by: CanvasPageEditor | None = None


class CanvasPageDetail(CanvasPage):
    """Canvas course page including HTML body."""

    # Always sent on the single-page response; empty string for blank pages.
    body: str | None


__all__ = ["CanvasPage", "CanvasPageDetail", "CanvasPageEditor"]
