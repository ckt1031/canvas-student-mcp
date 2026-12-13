"""Canvas student group model."""

from .base import CanvasModel


class CanvasGroup(CanvasModel):
    """Canvas course or account group."""

    id: int
    name: str
    description: str | None
    context_type: str
    members_count: int
    max_membership: int | None
    is_public: bool
    join_level: str
    concluded: bool
    # Account-level groups omit course_id and context_name.
    course_id: int | None = None
    context_name: str | None = None
    group_category_id: int | None = None


__all__ = ["CanvasGroup"]
