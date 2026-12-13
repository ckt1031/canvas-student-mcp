"""Canvas assignment, submission, and assignment group models."""

from __future__ import annotations

from pydantic import Field

from .base import CanvasModel
from .rubric import CanvasRubricCriterion, CanvasRubricCriterionAssessment


class CanvasScoreStatistics(CanvasModel):
    """Aggregate score distribution for an assignment."""

    min: float
    max: float
    mean: float
    # Quartiles are omitted when fewer than 5 submissions are graded.
    upper_q: float | None = None
    median: float | None = None
    lower_q: float | None = None


class CanvasSubmissionComment(CanvasModel):
    """Comment attached to a student submission."""

    id: int
    author_id: int
    author_name: str
    comment: str
    created_at: str
    edited_at: str | None
    attempt: int | None


class CanvasSubmissionAttachment(CanvasModel):
    """File attached to a student submission."""

    id: int
    display_name: str
    filename: str
    content_type: str = Field(alias="content-type")
    url: str
    size: int


class CanvasSubmission(CanvasModel):
    """Student submission record for an assignment."""

    assignment_id: int
    user_id: int
    workflow_state: str
    submission_type: str | None
    attempt: int | None
    excused: bool | None
    late: bool
    missing: bool
    seconds_late: int
    points_deducted: float | None
    late_policy_status: str | None
    submitted_at: str | None
    graded_at: str | None
    posted_at: str | None
    body: str | None
    url: str | None
    preview_url: str
    # Omitted on synthetic records, hidden grades, or without include[].
    id: int | None = None
    grade: str | None = None
    score: float | None = None
    entered_grade: str | None = None
    entered_score: float | None = None
    submission_comments: list[CanvasSubmissionComment] = Field(default_factory=list)
    attachments: list[CanvasSubmissionAttachment] = Field(default_factory=list)
    rubric_assessment: dict[str, CanvasRubricCriterionAssessment] | None = None
    assignment: CanvasAssignment | None = None


class CanvasAssignment(CanvasModel):
    """Canvas assignment record."""

    id: int
    course_id: int
    name: str
    description: str | None
    assignment_group_id: int
    position: int
    points_possible: float | None
    grading_type: str
    due_at: str | None
    lock_at: str | None
    unlock_at: str | None
    created_at: str
    updated_at: str
    submission_types: list[str]
    allowed_attempts: int
    has_submitted_submissions: bool
    is_quiz_assignment: bool
    peer_reviews: bool
    omit_from_final_grade: bool
    html_url: str
    published: bool
    locked_for_user: bool
    # Conditional fields omitted unless configured on the assignment or requested via include[].
    allowed_extensions: list[str] = Field(default_factory=list)
    is_quiz_lti_assignment: bool = False
    quiz_id: int | None = None
    rubric: list[CanvasRubricCriterion] = Field(default_factory=list)
    submission: CanvasSubmission | None = None
    score_statistics: CanvasScoreStatistics | None = None


class CanvasAssignmentGroupRules(CanvasModel):
    """Drop rules configured on an assignment group."""

    drop_lowest: int = 0
    drop_highest: int = 0
    never_drop: list[int] = Field(default_factory=list)


class CanvasAssignmentGroup(CanvasModel):
    """Weighted or unweighted group of assignments in a course."""

    id: int
    name: str
    position: int
    group_weight: float
    rules: CanvasAssignmentGroupRules = Field(
        default_factory=CanvasAssignmentGroupRules
    )
    assignments: list[CanvasAssignment] = Field(default_factory=list)


CanvasSubmission.model_rebuild()
CanvasAssignment.model_rebuild()

__all__ = [
    "CanvasAssignment",
    "CanvasAssignmentGroup",
    "CanvasAssignmentGroupRules",
    "CanvasScoreStatistics",
    "CanvasSubmission",
    "CanvasSubmissionAttachment",
    "CanvasSubmissionComment",
]
