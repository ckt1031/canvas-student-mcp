"""Canvas module and module item models."""

from pydantic import Field

from .base import CanvasModel


class CanvasModuleCompletionRequirement(CanvasModel):
    """Completion requirement status on a module item."""

    type: str
    # min_score is omitted for requirement types other than min_score.
    min_score: float | None = None
    # Student progress is omitted when Canvas has no status to report.
    completed: bool | None = None


class CanvasModuleItemContentDetails(CanvasModel):
    """Content details on a module item, present only with include[]=content_details."""

    # Canvas always sends this key when content details are present.
    locked_for_user: bool
    # The remaining keys are item-type-specific and omitted otherwise:
    # assignment/quiz items add points and dates, file items add display fields.
    points_possible: float | None = None
    due_at: str | None = None
    unlock_at: str | None = None
    lock_at: str | None = None
    # lock_explanation is sent only for locked items.
    lock_explanation: str | None = None
    display_name: str | None = None
    thumbnail_url: str | None = None


class CanvasModuleItem(CanvasModel):
    """Item within a Canvas course module."""

    id: int
    module_id: int
    position: int
    title: str
    indent: int
    type: str
    # Sent by some Canvas instances but omitted by others.
    module_id_position: int | None = None
    quiz_lti: bool = False
    # URL and content keys vary by item type and are omitted when not applicable.
    # Subheaders omit linked content entirely.
    content_id: int | None = None
    html_url: str | None = None
    url: str | None = None
    page_url: str | None = None
    external_url: str | None = None
    # publish_at is sent only on Page items.
    publish_at: str | None = None
    # Present only when a completion requirement is configured on the item.
    completion_requirement: CanvasModuleCompletionRequirement | None = None
    # new_tab is present only on ExternalUrl and ExternalTool items.
    new_tab: bool | None = None
    # Present only with include[]=content_details.
    content_details: CanvasModuleItemContentDetails | None = None


class CanvasModule(CanvasModel):
    """Canvas course module."""

    id: int
    position: int
    name: str
    # Canvas always sends unlock_at; it is null while the module has no unlock date.
    unlock_at: str | None
    require_sequential_progress: bool
    requirement_type: str
    publish_final_grade: bool
    prerequisite_module_ids: list[int]
    # state and completed_at describe the student's progress and are always sent.
    state: str
    completed_at: str | None
    items_count: int
    items_url: str
    # items is present only with include[]=items.
    items: list[CanvasModuleItem] = Field(default_factory=list)


__all__ = [
    "CanvasModule",
    "CanvasModuleCompletionRequirement",
    "CanvasModuleItem",
    "CanvasModuleItemContentDetails",
]
