"""Canvas planner item, planner note, override, and calendar event models."""

from .base import CanvasModel


class CanvasPlannable(CanvasModel):
    """Embedded object inside a Canvas planner item."""

    id: int
    title: str
    # Fields depend on plannable_type (assignment, quiz, wiki_page, calendar_event, planner_note).
    due_at: str | None = None
    todo_date: str | None = None
    student_todo_at: str | None = None
    points_possible: float | None = None
    workflow_state: str | None = None
    start_at: str | None = None
    end_at: str | None = None
    location_name: str | None = None
    description: str | None = None


class CanvasPlannerSubmissionStatus(CanvasModel):
    """Submission flags attached to a Canvas planner item."""

    submitted: bool = False
    excused: bool = False
    graded: bool = False
    posted_at: str | None = None
    late: bool = False
    missing: bool = False
    needs_grading: bool = False
    has_feedback: bool = False
    redo_request: bool = False


class CanvasPlannerOverride(CanvasModel):
    """Completion/dismissal override on a Canvas planner item."""

    id: int
    plannable_type: str
    plannable_id: int
    user_id: int
    workflow_state: str
    marked_complete: bool
    dismissed: bool
    assignment_id: int | None
    created_at: str
    updated_at: str


class CanvasPlannerItem(CanvasModel):
    """Item from the student's Canvas planner feed."""

    plannable_id: int | str
    plannable_type: str
    plannable_date: str
    plannable: CanvasPlannable
    planner_override: CanvasPlannerOverride | None
    submissions: CanvasPlannerSubmissionStatus | bool | None
    new_activity: bool
    html_url: str
    # Omitted on personal planner notes or user-context calendar events.
    context_type: str | None = None
    course_id: int | None = None
    context_name: str | None = None


class CanvasPlannerNote(CanvasModel):
    """Personal planner note created by the student."""

    id: int
    title: str
    details: str | None
    todo_date: str | None
    course_id: int | None
    workflow_state: str
    linked_object_type: str | None = None
    linked_object_id: int | None = None
    linked_object_html_url: str | None = None


class CanvasCalendarEvent(CanvasModel):
    """Canvas calendar event or assignment event."""

    id: int
    title: str
    description: str | None
    type: str
    start_at: str | None
    end_at: str | None
    all_day: bool
    all_day_date: str | None
    location_name: str | None
    location_address: str | None
    context_code: str
    context_name: str
    workflow_state: str
    html_url: str


__all__ = [
    "CanvasCalendarEvent",
    "CanvasPlannable",
    "CanvasPlannerItem",
    "CanvasPlannerNote",
    "CanvasPlannerOverride",
    "CanvasPlannerSubmissionStatus",
]
