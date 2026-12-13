"""Canvas module and module item models."""

from pydantic import Field

from .base import CanvasModel


class CanvasModuleCompletionRequirement(CanvasModel):
    """Completion requirement status on a module item."""

    type: str
    min_score: float | None = None
    completed: bool | None = None


class CanvasModuleItem(CanvasModel):
    """Item within a Canvas course module."""

    id: int
    module_id: int
    position: int
    title: str
    indent: int
    type: str
    # Subheaders omit linked content; URL fields vary by item type.
    quiz_lti: bool = False
    content_id: int | None = None
    html_url: str | None = None
    url: str | None = None
    page_url: str | None = None
    external_url: str | None = None
    completion_requirement: CanvasModuleCompletionRequirement | None = None


class CanvasModule(CanvasModel):
    """Canvas course module."""

    id: int
    name: str
    position: int
    unlock_at: str | None
    require_sequential_progress: bool
    prerequisite_module_ids: list[int]
    items_count: int
    items_url: str
    # Student-specific or include[]=items fields.
    state: str | None = None
    completed_at: str | None = None
    published: bool | None = None
    items: list[CanvasModuleItem] = Field(default_factory=list)


__all__ = [
    "CanvasModule",
    "CanvasModuleCompletionRequirement",
    "CanvasModuleItem",
]
