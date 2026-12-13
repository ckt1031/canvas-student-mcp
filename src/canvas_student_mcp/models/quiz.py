"""Canvas classic quiz and quiz submission models."""

from .base import CanvasModel


class CanvasQuiz(CanvasModel):
    """Canvas Classic Quiz definition."""

    id: int
    title: str
    description: str | None
    html_url: str
    quiz_type: str
    assignment_id: int | None
    assignment_group_id: int | None
    points_possible: float | None
    question_count: int
    time_limit: int | None
    allowed_attempts: int
    scoring_policy: str
    due_at: str | None
    lock_at: str | None
    unlock_at: str | None
    published: bool
    locked_for_user: bool
    has_access_code: bool
    require_lockdown_browser: bool


class CanvasQuizSubmission(CanvasModel):
    """Student's quiz submission record."""

    id: int
    quiz_id: int
    user_id: int
    workflow_state: str
    # Untaken and settings_only placeholder records omit attempt/score fields.
    submission_id: int | None = None
    attempt: int | None = None
    extra_attempts: int | None = None
    extra_time: int | None = None
    started_at: str | None = None
    finished_at: str | None = None
    end_at: str | None = None
    time_spent: int | None = None
    score: float | None = None
    kept_score: float | None = None
    overdue_and_needs_submission: bool = False


class CanvasQuizSubmissionResponse(CanvasModel):
    """Wrapper returned by ``GET /courses/:id/quizzes/:id/submission``."""

    quiz_submissions: list[CanvasQuizSubmission]


__all__ = [
    "CanvasQuiz",
    "CanvasQuizSubmission",
    "CanvasQuizSubmissionResponse",
]
