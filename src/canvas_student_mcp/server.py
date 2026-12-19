"""FastMCP server for Canvas student tools."""

import asyncio
from datetime import UTC, datetime, timedelta
from typing import Annotated, Literal

from fastmcp.dependencies import Depends
from httpx import HTTPError, HTTPStatusError
from mcp.types import ToolAnnotations
from pydantic import AwareDatetime, Field, PositiveInt

from .api import CanvasAPI
from .auth import CanvasMCP
from .content import text_result
from .models import (
    CanvasAssignment,
    CanvasCourse,
    CanvasDiscussionTopic,
    CanvasModule,
    CanvasPage,
    CanvasPageDetail,
    CanvasRubric,
    CanvasTab,
    CanvasUser,
)
from .models.file import CanvasFile, CanvasFolder
from .models.grade import (
    CanvasAssignmentRubricAssessment,
    CanvasGrade,
    CanvasGradeChange,
    CanvasRecentGrades,
)
from .models.summary import (
    CanvasAnnouncementSummary,
    CanvasAssignmentSummary,
    CanvasCourseSummary,
    CanvasFileSummary,
    CanvasModuleSummary,
)

mcp = CanvasMCP("Canvas Student")


def read_only_tool(*, open_world: bool = True):
    """Register a repeatable read, defaulting to external Canvas data."""
    register = mcp.tool(
        annotations=ToolAnnotations(
            read_only_hint=True,
            destructive_hint=False,
            idempotent_hint=True,
            open_world_hint=open_world,
        )
    )

    def decorate(func):
        return register(text_result(func))

    return decorate


# FastMCP enters the client's async context and closes it after each call.
CANVAS_API = Depends(CanvasAPI)
PageSize = Annotated[int, Field(ge=1, le=100)]


@read_only_tool()
async def get_me(api: CanvasAPI = CANVAS_API) -> CanvasUser:
    """Get the authenticated Canvas user."""
    return await api.get_user()


@read_only_tool()
async def get_courses(
    enrollment_state: Literal["active", "invited_or_pending", "completed"]
    | None = "active",
    order_by: Literal["name", "course_code", "id"] = "name",
    descending: bool = False,
    page: PositiveInt = 1,
    per_page: PageSize = 20,
    api: CanvasAPI = CANVAS_API,
) -> list[CanvasCourseSummary]:
    """List active courses by default. Set enrollment_state to null for all enrollments."""
    # Canvas has no course ordering parameter. Sort across pages before slicing.
    courses = await api.get_courses(
        enrollment_state=enrollment_state,
        state=("available",) if enrollment_state == "active" else (),
        page=None,
    )
    if order_by == "id":
        courses.sort(key=lambda course: course.id, reverse=descending)
    else:
        courses.sort(
            key=lambda course: (
                (getattr(course, order_by) or "").casefold(),
                course.id,
            ),
            reverse=descending,
        )
    start = (page - 1) * per_page
    return [
        CanvasCourseSummary.model_validate(course)
        for course in courses[start : start + per_page]
    ]


@read_only_tool()
async def get_course(
    course_id: PositiveInt, api: CanvasAPI = CANVAS_API
) -> CanvasCourse:
    """Get a course by ID, including its syllabus and term."""
    return await api.get_course(course_id)


@read_only_tool()
async def get_tabs(
    course_id: PositiveInt,
    api: CanvasAPI = CANVAS_API,
) -> list[CanvasTab]:
    """List available navigation tabs in a course, in display order.

    Canvas ignores pagination on this endpoint and always returns the full
    tab list sorted by position. Hidden tabs are omitted for students.
    """
    return await api.get_tabs(course_id)


@read_only_tool()
async def get_assignments(
    course_id: PositiveInt,
    order_by: Literal["position", "name", "due_at"] = "due_at",
    search_term: str | None = None,
    page: PositiveInt = 1,
    per_page: PageSize = 20,
    api: CanvasAPI = CANVAS_API,
) -> list[CanvasAssignmentSummary]:
    """List deadlines, submission status and grades by due date. Use get_assignment for instructions."""
    assignments = await api.get_assignments(
        course_id,
        include=("submission",),
        order_by=order_by,
        search_term=search_term,
        page=page,
        per_page=per_page,
    )
    return [
        CanvasAssignmentSummary.model_validate(assignment) for assignment in assignments
    ]


@read_only_tool()
async def get_assignment(
    course_id: PositiveInt,
    assignment_id: PositiveInt,
    api: CanvasAPI = CANVAS_API,
) -> CanvasAssignment:
    """Get an assignment by course and assignment ID."""
    return await api.get_assignment(course_id, assignment_id)


async def _course_grades(api: CanvasAPI, course_id: int) -> list[CanvasGradeChange]:
    first_error = None
    try:
        assignments = await api.get_assignments(
            course_id, include=("submission",), page=None, per_page=100
        )
    except (HTTPError, ValueError, TypeError) as exc:
        first_error = exc
        assignments = []

    rows = [(a, a.submission) for a in assignments if a.submission is not None]
    # Some courses expose submissions only through the student endpoint.
    if not any(
        sub.graded_at and (sub.score is not None or sub.grade is not None)
        for _, sub in rows
    ):
        submissions = await api.get_submissions(
            course_id, include=("assignment",), page=None, per_page=100
        )
        if not submissions and first_error is not None:
            raise first_error
        rows = [(sub.assignment, sub) for sub in submissions]

    return [
        CanvasGradeChange(
            course_id=course_id,
            assignment_id=sub.assignment_id,
            name=assignment.name if assignment else None,
            points_possible=assignment.points_possible if assignment else None,
            score=sub.score,
            grade=sub.grade,
            graded_at=datetime.fromisoformat(sub.graded_at),
        )
        for assignment, sub in rows
        if sub.graded_at and (sub.score is not None or sub.grade is not None)
    ]


@read_only_tool()
async def list_recent_grade_changes(
    since: AwareDatetime | None = None,
    course_ids: list[PositiveInt] | None = None,
    api: CanvasAPI = CANVAS_API,
) -> CanvasRecentGrades:
    """List latest visible grades at or after since (default last 7 days), newest first.

    Defaults to active available courses. Empty courses have no visible dated grades
    across all dates. Failed courses are excluded from checked_course_ids.
    """
    if course_ids is None:
        courses = await api.get_courses(
            enrollment_state="active", state=("available",), page=None
        )
        course_ids = [course.id for course in courses]

    result = CanvasRecentGrades(
        since=since or datetime.now(UTC) - timedelta(days=7),
        changes=[],
        checked_course_ids=[],
        failed_courses={},
        empty_course_ids=[],
    )
    limit = asyncio.Semaphore(4)

    async def check(course_id: int):
        async with limit:
            try:
                return await _course_grades(api, course_id)
            except HTTPStatusError as exc:
                return f"HTTP {exc.response.status_code}"
            except (HTTPError, ValueError, TypeError) as exc:
                return type(exc).__name__

    ids = list(dict.fromkeys(course_ids))
    results = await asyncio.gather(*(check(course_id) for course_id in ids))
    for course_id, grades in zip(ids, results, strict=True):
        if isinstance(grades, str):
            result.failed_courses[course_id] = grades
            continue
        result.checked_course_ids.append(course_id)
        if not grades:
            result.empty_course_ids.append(course_id)
        result.changes.extend(g for g in grades if g.graded_at >= result.since)
    result.changes.sort(key=lambda g: g.graded_at, reverse=True)
    return result


@read_only_tool()
async def get_grade(
    course_id: PositiveInt,
    assignment_id: PositiveInt,
    api: CanvasAPI = CANVAS_API,
) -> CanvasGrade:
    """Get my assignment grade, score, and points possible.

    A null score means no overall score is available. For per-criterion
    feedback, use get_rubric_assessment; for the rubric definition itself,
    use get_rubrics or get_rubric.
    """
    submission = await api.get_submission(
        course_id, assignment_id, include=("assignment",)
    )
    return CanvasGrade.from_submission(submission)


@read_only_tool()
async def get_rubric_assessment(
    course_id: PositiveInt,
    assignment_id: PositiveInt,
    api: CanvasAPI = CANVAS_API,
) -> CanvasAssignmentRubricAssessment:
    """Get my assessed rubric criteria for an assignment.

    Each criterion carries its description, points earned and possible,
    rating, and comments. Feedback may be released while the overall
    score is still null; do not infer the score from the rubric. Use
    get_grade for the overall grade and score.
    """
    submission = await api.get_submission(
        course_id, assignment_id, include=("assignment", "rubric_assessment")
    )
    return CanvasAssignmentRubricAssessment.from_submission(submission)


@read_only_tool()
async def get_rubrics(
    course_id: PositiveInt,
    page: PositiveInt = 1,
    per_page: PageSize = 20,
    api: CanvasAPI = CANVAS_API,
) -> list[CanvasRubric]:
    """List rubrics defined in a course, with their criteria and ratings.

    This returns rubric definitions only. For my per-criterion feedback
    on a graded assignment, use get_rubric_assessment.
    """
    return await api.get_rubrics(course_id, page=page, per_page=per_page)


@read_only_tool()
async def get_rubric(
    course_id: PositiveInt,
    rubric_id: PositiveInt,
    api: CanvasAPI = CANVAS_API,
) -> CanvasRubric:
    """Get a single rubric by course and rubric ID, with its criteria and ratings."""
    return await api.get_rubric(course_id, rubric_id)


@read_only_tool()
async def get_announcements(
    course_id: PositiveInt,
    order_by: Literal["position", "recent_activity", "title"] = "recent_activity",
    search_term: str | None = None,
    page: PositiveInt = 1,
    per_page: PageSize = 20,
    api: CanvasAPI = CANVAS_API,
) -> list[CanvasAnnouncementSummary]:
    """List course announcements, ordered by recent activity by default."""
    announcements = await api.get_discussion_topics(
        course_id,
        only_announcements=True,
        order_by=order_by,
        search_term=search_term,
        page=page,
        per_page=per_page,
    )
    return [
        CanvasAnnouncementSummary.model_validate(announcement)
        for announcement in announcements
    ]


@read_only_tool()
async def get_announcement(
    course_id: PositiveInt,
    announcement_id: PositiveInt,
    api: CanvasAPI = CANVAS_API,
) -> CanvasDiscussionTopic:
    """Get an announcement by course and announcement ID."""
    topic = await api.get_discussion_topic(course_id, announcement_id)
    if not topic.is_announcement:
        raise ValueError("The requested topic is not an announcement.")
    return topic


def _module_include(
    include_items: bool, include_content_details: bool
) -> tuple[str, ...]:
    """Map tool include flags to Canvas include[] values for modules."""
    include: list[str] = []
    if include_items:
        include.append("items")
    if include_content_details:
        include.append("content_details")
    return tuple(include)


@read_only_tool()
async def get_modules(
    course_id: PositiveInt,
    search_term: str | None = None,
    include_items: bool = True,
    include_content_details: bool = False,
    page: PositiveInt = 1,
    per_page: PageSize = 20,
    api: CanvasAPI = CANVAS_API,
) -> list[CanvasModuleSummary]:
    """List modules with item links. Set include_content_details for dates and locks.

    Set include_items to false for module headers only.
    """
    modules = await api.get_modules(
        course_id,
        include=_module_include(include_items, include_content_details),
        search_term=search_term,
        page=page,
        per_page=per_page,
    )
    return [CanvasModuleSummary.model_validate(module) for module in modules]


@read_only_tool()
async def get_module(
    course_id: PositiveInt,
    module_id: PositiveInt,
    include_items: bool = True,
    include_content_details: bool = True,
    api: CanvasAPI = CANVAS_API,
) -> CanvasModule:
    """Get a module by course and module ID, with items by default."""
    return await api.get_module(
        course_id,
        module_id,
        include=_module_include(include_items, include_content_details),
    )


@read_only_tool()
async def get_pages(
    course_id: PositiveInt,
    order_by: Literal["title", "created_at", "updated_at"] = "updated_at",
    descending: bool = True,
    search_term: str | None = None,
    published: bool | None = True,
    page: PositiveInt = 1,
    per_page: PageSize = 20,
    api: CanvasAPI = CANVAS_API,
) -> list[CanvasPage]:
    """List wiki pages in a course, most recently updated first by default.

    Set published to false for unpublished pages only, or to null for all pages.
    Courses with pages disabled return a Canvas 404 error.
    """
    return await api.get_pages(
        course_id,
        sort=order_by,
        order="desc" if descending else "asc",
        search_term=search_term,
        published=published,
        page=page,
        per_page=per_page,
    )


@read_only_tool()
async def get_page(
    course_id: PositiveInt,
    page_url: Annotated[str, Field(min_length=1)],
    api: CanvasAPI = CANVAS_API,
) -> CanvasPageDetail:
    """Get a page by its URL slug or numeric page ID, including its body as text."""
    return await api.get_page(course_id, page_url)


@read_only_tool()
async def get_home_page(
    course_id: PositiveInt,
    api: CanvasAPI = CANVAS_API,
) -> CanvasPageDetail:
    """Get the course home page (Canvas front page), including its body as text.

    Courses without a front page set return a Canvas 404 error. This works
    in some courses where the get_pages list returns 404 because pages are
    disabled. The same page is also reachable with get_page by its slug.
    """
    return await api.get_front_page(course_id)


@read_only_tool()
async def get_files(
    course_id: PositiveInt,
    order_by: Literal["name", "size", "created_at", "updated_at", "content_type"] = (
        "created_at"
    ),
    descending: bool = True,
    search_term: str | None = None,
    page: PositiveInt = 1,
    per_page: PageSize = 20,
    api: CanvasAPI = CANVAS_API,
) -> list[CanvasFileSummary]:
    """List file metadata, newest first by default. Use get_file for download URLs.

    Courses that hide the files tab return a Canvas 403 unauthorized error.
    Fetch individual files with get_file instead, including files linked
    from modules in courses that hide the files tab.
    """
    files = await api.get_files(
        course_id,
        sort=order_by,
        order="desc" if descending else "asc",
        search_term=search_term,
        page=page,
        per_page=per_page,
    )
    return [CanvasFileSummary.model_validate(file) for file in files]


@read_only_tool()
async def get_file(
    course_id: PositiveInt,
    file_id: PositiveInt,
    api: CanvasAPI = CANVAS_API,
) -> CanvasFile:
    """Get a file by course and file ID, including its signed download URL.

    The returned url carries a verifier token and downloads without further
    Canvas authentication. Use it exactly as returned, including all query
    parameters. Stripping the verifier makes Canvas return a login page.
    """
    return await api.get_file(file_id, course_id=course_id)


@read_only_tool()
async def get_folder(
    course_id: PositiveInt,
    folder_id: PositiveInt,
    api: CanvasAPI = CANVAS_API,
) -> CanvasFolder:
    """Get a folder by course and folder ID, including contained file and subfolder counts.

    This returns folder metadata and counts only. List files with get_files.
    Courses that hide the files tab return a Canvas 403 error here as well,
    even though module-linked files still work through get_file.
    """
    return await api.get_folder(folder_id, course_id=course_id)
