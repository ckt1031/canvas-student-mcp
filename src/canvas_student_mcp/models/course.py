"""Canvas course, enrollment, term, grading standard, and navigation tab models."""

from pydantic import Field

from .base import CanvasModel


class CanvasTerm(CanvasModel):
    """Academic term associated with a Canvas course."""

    id: int
    name: str
    start_at: str | None
    end_at: str | None


class CanvasEnrollment(CanvasModel):
    """Caller's enrollment summary embedded on a course record."""

    type: str
    role: str
    user_id: int
    enrollment_state: str
    # Score fields are included only when requested via include[]=total_scores.
    computed_current_grade: str | None = None
    computed_current_score: float | None = None
    computed_final_grade: str | None = None
    computed_final_score: float | None = None


class CanvasGradingSchemeEntry(CanvasModel):
    """Single grade threshold entry in a Canvas grading standard."""

    name: str
    value: float
    calculated_value: float | None = None


class CanvasGradingStandard(CanvasModel):
    """Canvas grading standard mapping scores to letter grades."""

    id: int
    title: str
    context_type: str
    context_id: int
    grading_scheme: list[CanvasGradingSchemeEntry]
    points_based: bool = False
    scaling_factor: float | None = None


class CanvasCourse(CanvasModel):
    """Canvas course object."""

    id: int
    # Date-restricted courses (access_restricted_by_date=True) omit identifying and setting keys.
    name: str | None = None
    course_code: str | None = None
    workflow_state: str | None = None
    start_at: str | None = None
    end_at: str | None = None
    time_zone: str | None = None
    default_view: str | None = None
    syllabus_body: str | None = None
    term: CanvasTerm | None = None
    enrollments: list[CanvasEnrollment] = Field(default_factory=list)
    apply_assignment_group_weights: bool | None = None
    hide_final_grades: bool | None = None
    restrict_quantitative_data: bool | None = None
    access_restricted_by_date: bool = False
    grading_standard_id: int | None = None
    grading_scheme: list[tuple[str, float]] = Field(default_factory=list)
    points_based_grading_scheme: bool | None = None
    scaling_factor: float | None = None


class CanvasTab(CanvasModel):
    """Navigation tab in a Canvas course."""

    id: str
    label: str
    type: str
    position: int
    visibility: str
    html_url: str
    full_url: str
    # Present only on some tabs, such as copyleft and external tool tabs.
    url: str | None = None
    # Canvas includes hidden only when it is true.
    hidden: bool = False


__all__ = [
    "CanvasCourse",
    "CanvasEnrollment",
    "CanvasGradingSchemeEntry",
    "CanvasGradingStandard",
    "CanvasTab",
    "CanvasTerm",
]
