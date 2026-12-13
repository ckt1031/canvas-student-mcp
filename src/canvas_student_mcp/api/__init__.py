"""Async HTTPX client for Canvas LMS student REST API endpoints."""

from .assignments import AssignmentsAPI
from .base import QueryParam
from .content import ContentAPI
from .conversations import ConversationsAPI
from .courses import CoursesAPI
from .discussions import DiscussionsAPI
from .files import FilesAPI
from .modules import ModulesAPI
from .planner import PlannerAPI
from .quizzes import QuizzesAPI
from .users import UsersAPI


class CanvasAPI(
    UsersAPI,
    CoursesAPI,
    ContentAPI,
    FilesAPI,
    AssignmentsAPI,
    DiscussionsAPI,
    ConversationsAPI,
    QuizzesAPI,
    PlannerAPI,
    ModulesAPI,
):
    """Async read-only Canvas REST API client decoupled from MCP transport."""


__all__ = ["CanvasAPI", "QueryParam"]
