"""Canvas user, profile, dashboard todo, and activity stream models."""

from .assignment import CanvasAssignment
from .base import CanvasModel
from .quiz import CanvasQuiz


class CanvasUser(CanvasModel):
    """Authenticated or course/group Canvas user."""

    id: int
    name: str
    short_name: str
    sortable_name: str
    # Omitted on /users/self and /groups/:id/users unless explicitly included.
    login_id: str | None = None
    avatar_url: str | None = None


class CanvasUserProfile(CanvasModel):
    """Authenticated user's detailed Canvas profile."""

    id: int
    name: str
    short_name: str
    sortable_name: str
    login_id: str
    primary_email: str | None
    bio: str | None
    time_zone: str
    locale: str | None
    effective_locale: str
    avatar_url: str | None = None


class CanvasTodoItem(CanvasModel):
    """Item from ``GET /users/self/todo``."""

    type: str
    context_type: str
    context_name: str
    html_url: str
    course_id: int | None = None
    assignment: CanvasAssignment | None = None
    quiz: CanvasQuiz | None = None


class CanvasActivityStreamItem(CanvasModel):
    """Entry from ``GET /users/self/activity_stream``."""

    id: int
    title: str | None
    message: str | None
    type: str
    read_state: bool
    context_type: str
    html_url: str
    created_at: str
    updated_at: str
    # Type-specific fields present only for announcements, discussions, or submissions.
    course_id: int | None = None
    announcement_id: int | None = None
    discussion_topic_id: int | None = None
    assignment_id: int | None = None
    score: float | None = None
    grade: str | None = None
    workflow_state: str | None = None


class CanvasActivityStreamSummary(CanvasModel):
    """Aggregate count entry from ``GET /users/self/activity_stream/summary``."""

    type: str
    notification_category: str | None
    count: int
    unread_count: int


__all__ = [
    "CanvasActivityStreamItem",
    "CanvasActivityStreamSummary",
    "CanvasTodoItem",
    "CanvasUser",
    "CanvasUserProfile",
]
