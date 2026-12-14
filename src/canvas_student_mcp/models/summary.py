"""Compact MCP list results projected from validated Canvas records."""

from pydantic import AliasPath, ConfigDict, Field

from .base import CanvasModel
from .module import CanvasModuleItemContentDetails


class _Summary(CanvasModel):
    # Validated API models supply attributes even when Canvas omitted the key.
    model_config = ConfigDict(from_attributes=True)


class CanvasEnrollmentSummary(_Summary):
    role: str
    enrollment_state: str
    # Only available with total_scores and visible grades.
    computed_current_grade: str | None
    computed_current_score: float | None
    computed_final_grade: str | None
    computed_final_score: float | None


class CanvasCourseSummary(_Summary):
    id: int
    # Date-restricted courses can be stubs.
    name: str | None
    course_code: str | None
    # A missing term leaves no nested name attribute to read.
    term_name: str | None = Field(None, validation_alias=AliasPath("term", "name"))
    access_restricted_by_date: bool
    enrollments: list[CanvasEnrollmentSummary]


class CanvasSubmissionSummary(_Summary):
    workflow_state: str
    submitted_at: str | None
    attempt: int | None
    late: bool
    missing: bool
    excused: bool | None
    # Canvas can withhold grades.
    grade: str | None
    score: float | None


class CanvasAssignmentSummary(_Summary):
    id: int
    name: str
    due_at: str | None
    unlock_at: str | None
    lock_at: str | None
    locked_for_user: bool
    points_possible: float | None
    grading_type: str
    omit_from_final_grade: bool
    submission_types: list[str]
    allowed_attempts: int
    html_url: str
    submission: CanvasSubmissionSummary | None


class CanvasAnnouncementSummary(_Summary):
    id: int
    title: str
    message: str | None
    posted_at: str | None
    user_name: str | None
    html_url: str
    pinned: bool
    read_state: str | None


class CanvasModuleItemSummary(_Summary):
    id: int
    title: str
    type: str
    indent: int
    # Navigation fields depend on the item type.
    content_id: int | None
    page_url: str | None
    external_url: str | None
    html_url: str | None
    content_details: CanvasModuleItemContentDetails | None


class CanvasModuleSummary(_Summary):
    id: int
    name: str
    state: str
    unlock_at: str | None
    items_count: int
    items: list[CanvasModuleItemSummary]


class CanvasFileSummary(_Summary):
    id: int
    folder_id: int
    display_name: str
    content_type: str
    size: int
    updated_at: str
    locked_for_user: bool
    unlock_at: str | None
    lock_at: str | None
