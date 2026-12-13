"""Async HTTPX client for Canvas LMS student REST API endpoints."""

import asyncio
import os
from collections.abc import Sequence
from typing import Literal, Self
from urllib.parse import quote

from httpx import AsyncClient, Response
from pydantic import TypeAdapter

from .models import (
    CanvasActivityStreamItem,
    CanvasActivityStreamSummary,
    CanvasAssignment,
    CanvasAssignmentGroup,
    CanvasCalendarEvent,
    CanvasConversation,
    CanvasConversationDetail,
    CanvasCourse,
    CanvasDiscussionEntry,
    CanvasDiscussionTopic,
    CanvasDiscussionView,
    CanvasFile,
    CanvasFolder,
    CanvasGradingStandard,
    CanvasGroup,
    CanvasModule,
    CanvasModuleItem,
    CanvasPage,
    CanvasPageDetail,
    CanvasPeerReview,
    CanvasPlannerItem,
    CanvasPlannerNote,
    CanvasPlannerOverride,
    CanvasQuiz,
    CanvasQuizSubmissionResponse,
    CanvasRecipient,
    CanvasRubric,
    CanvasSubmission,
    CanvasTab,
    CanvasTodoItem,
    CanvasUnreadCount,
    CanvasUser,
    CanvasUserProfile,
)
from .utils import (
    course_context_code,
    is_same_origin,
    normalize_api_base,
    parse_retry_after,
    validate_path,
)

type QueryParam = tuple[str, str | int | float | bool]


class CanvasAPI:
    """Async read-only Canvas REST API client decoupled from MCP transport."""

    def __init__(
        self,
        api_token: str | None = None,
        api_base: str | None = None,
        *,
        timeout: float = 30.0,
        max_retries: int = 3,
    ) -> None:
        token = (
            api_token
            or os.getenv("CANVAS_API_TOKEN")
            or os.getenv("CANVAS_ACCESS_TOKEN")
        )
        if not token:
            raise RuntimeError("CANVAS_API_TOKEN is required")

        raw_base = api_base or os.getenv("CANVAS_API_BASE")
        if not raw_base:
            raise RuntimeError("CANVAS_API_BASE is required")

        self.api_token = token
        self.base_url = normalize_api_base(raw_base)
        self.timeout = timeout
        self.max_retries = max_retries
        self.client = AsyncClient(
            base_url=self.base_url,
            headers={"Authorization": f"Bearer {self.api_token}"},
            timeout=timeout,
        )

    async def aclose(self) -> None:
        """Close the underlying HTTPX client."""
        await self.client.aclose()

    async def __aenter__(self) -> Self:
        return self

    async def __aexit__(self, *args: object) -> None:
        await self.aclose()

    async def _get(
        self,
        target: str,
        params: Sequence[QueryParam] | None = None,
        *,
        is_pagination_url: bool = False,
    ) -> Response:
        url = target if is_pagination_url else validate_path(target)
        query = tuple(params) if params is not None else None
        for attempt in range(self.max_retries + 1):
            response = await self.client.get(url, params=query)
            if response.status_code == 429 and attempt < self.max_retries:
                wait = parse_retry_after(
                    response.headers.get("Retry-After"),
                    attempt,
                )
                await asyncio.sleep(wait)
                continue
            response.raise_for_status()
            return response
        raise RuntimeError("Unreachable retry loop termination")

    async def _get_json[T](
        self,
        path: str,
        schema: type[T],
        params: Sequence[QueryParam] | None = None,
    ) -> T:
        response = await self._get(path, params=params)
        return TypeAdapter(schema).validate_python(response.json())

    async def _get_paginated[T](
        self,
        path: str,
        item_schema: type[T],
        params: Sequence[QueryParam] | None = None,
        *,
        per_page: int = 50,
        page: int | None = 1,
        max_pages: int = 100,
    ) -> list[T]:
        adapter = TypeAdapter(item_schema)

        if page is not None:
            query: list[QueryParam] = [
                *(params or ()),
                ("per_page", per_page),
                ("page", page),
            ]
            response = await self._get(path, params=query)
            payload = response.json()
            if not isinstance(payload, list):
                raise TypeError("Expected list response for paginated endpoint")
            return [adapter.validate_python(item) for item in payload]

        target = validate_path(path)
        query_params: list[QueryParam] | None = [
            *(params or ()),
            ("per_page", per_page),
            ("page", 1),
        ]
        results: list[T] = []
        seen_urls: set[str] = set()
        is_pagination_url = False

        for _ in range(max_pages):
            response = await self._get(
                target,
                params=query_params,
                is_pagination_url=is_pagination_url,
            )
            seen_urls.add(str(response.request.url))
            payload = response.json()
            if not isinstance(payload, list):
                raise TypeError("Expected list response for paginated endpoint")
            results.extend(adapter.validate_python(item) for item in payload)

            next_link = response.links.get("next")
            next_url = next_link.get("url") if next_link else None
            if (
                not next_url
                or not is_same_origin(next_url, self.base_url)
                or next_url in seen_urls
            ):
                break

            target = next_url
            query_params = None
            is_pagination_url = True

        return results

    # ------------------------------------------------------------------
    # User & Feeds
    # ------------------------------------------------------------------

    async def get_user(self) -> CanvasUser:
        """Return the authenticated Canvas user."""
        return await self._get_json("/users/self", CanvasUser)

    async def get_user_profile(self) -> CanvasUserProfile:
        """Return the authenticated user's full profile."""
        return await self._get_json("/users/self/profile", CanvasUserProfile)

    async def get_todo_items(
        self,
        *,
        per_page: int = 50,
        page: int | None = 1,
    ) -> list[CanvasTodoItem]:
        """Return dashboard TODO items for the authenticated user."""
        return await self._get_paginated(
            "/users/self/todo",
            CanvasTodoItem,
            per_page=per_page,
            page=page,
        )

    async def get_activity_stream(
        self,
        *,
        only_active_courses: bool = True,
        per_page: int = 50,
        page: int | None = 1,
    ) -> list[CanvasActivityStreamItem]:
        """Return the authenticated user's recent activity stream."""
        params: list[QueryParam] = [("only_active_courses", only_active_courses)]
        return await self._get_paginated(
            "/users/self/activity_stream",
            CanvasActivityStreamItem,
            params,
            per_page=per_page,
            page=page,
        )

    async def get_activity_stream_summary(
        self,
        *,
        only_active_courses: bool = True,
    ) -> list[CanvasActivityStreamSummary]:
        """Return unread/total counts grouped by activity stream type."""
        params: list[QueryParam] = [("only_active_courses", only_active_courses)]
        return await self._get_json(
            "/users/self/activity_stream/summary",
            list[CanvasActivityStreamSummary],
            params,
        )

    # ------------------------------------------------------------------
    # Courses & Tabs
    # ------------------------------------------------------------------

    async def get_courses(
        self,
        *,
        enrollment_state: Literal["active", "invited_or_pending", "completed"]
        | None = "active",
        include: Sequence[str] = ("term", "total_scores"),
        state: Sequence[str] = ("available",),
        per_page: int = 100,
        page: int | None = 1,
    ) -> list[CanvasCourse]:
        """List courses visible to the authenticated user."""
        params: list[QueryParam] = []
        if enrollment_state is not None:
            params.append(("enrollment_state", enrollment_state))
        for item in state:
            params.append(("state[]", item))
        for item in include:
            params.append(("include[]", item))
        return await self._get_paginated(
            "/courses",
            CanvasCourse,
            params,
            per_page=per_page,
            page=page,
        )

    async def get_course(
        self,
        course_id: int | str,
        *,
        include: Sequence[str] = ("term", "total_scores", "syllabus_body"),
    ) -> CanvasCourse:
        """Fetch a single course by ID."""
        params: list[QueryParam] = [("include[]", item) for item in include]
        return await self._get_json(
            f"/courses/{course_id}",
            CanvasCourse,
            params or None,
        )

    async def get_tabs(
        self,
        course_id: int | str,
        *,
        per_page: int = 50,
        page: int | None = 1,
    ) -> list[CanvasTab]:
        """List navigation tabs in a course."""
        return await self._get_paginated(
            f"/courses/{course_id}/tabs",
            CanvasTab,
            per_page=per_page,
            page=page,
        )

    async def get_grading_standard(
        self,
        course_id: int | str,
        grading_standard_id: int | str,
    ) -> CanvasGradingStandard:
        """Fetch a course grading standard by ID."""
        return await self._get_json(
            f"/courses/{course_id}/grading_standards/{grading_standard_id}",
            CanvasGradingStandard,
        )

    async def get_course_permissions(
        self,
        course_id: int | str,
        *,
        permissions: Sequence[str] = (),
    ) -> dict[str, bool]:
        """Return the caller's permission flags for a course."""
        params: list[QueryParam] = [("permissions[]", perm) for perm in permissions]
        return await self._get_json(
            f"/courses/{course_id}/permissions",
            dict[str, bool],
            params or None,
        )

    # ------------------------------------------------------------------
    # Modules
    # ------------------------------------------------------------------

    async def get_modules(
        self,
        course_id: int | str,
        *,
        include: Sequence[str] = ("items",),
        search_term: str | None = None,
        per_page: int = 50,
        page: int | None = 1,
    ) -> list[CanvasModule]:
        """List modules in a course."""
        params: list[QueryParam] = [("include[]", item) for item in include]
        if search_term is not None:
            params.append(("search_term", search_term))
        return await self._get_paginated(
            f"/courses/{course_id}/modules",
            CanvasModule,
            params,
            per_page=per_page,
            page=page,
        )

    async def get_module(
        self,
        course_id: int | str,
        module_id: int | str,
        *,
        include: Sequence[str] = ("items",),
    ) -> CanvasModule:
        """Fetch a single module by ID."""
        params: list[QueryParam] = [("include[]", item) for item in include]
        return await self._get_json(
            f"/courses/{course_id}/modules/{module_id}",
            CanvasModule,
            params or None,
        )

    async def get_module_items(
        self,
        course_id: int | str,
        module_id: int | str,
        *,
        include: Sequence[str] = ("content_details",),
        search_term: str | None = None,
        per_page: int = 50,
        page: int | None = 1,
    ) -> list[CanvasModuleItem]:
        """List items inside a course module."""
        params: list[QueryParam] = [("include[]", item) for item in include]
        if search_term is not None:
            params.append(("search_term", search_term))
        return await self._get_paginated(
            f"/courses/{course_id}/modules/{module_id}/items",
            CanvasModuleItem,
            params,
            per_page=per_page,
            page=page,
        )

    async def get_module_item(
        self,
        course_id: int | str,
        module_id: int | str,
        item_id: int | str,
        *,
        include: Sequence[str] = ("content_details",),
    ) -> CanvasModuleItem:
        """Fetch a single module item by ID."""
        params: list[QueryParam] = [("include[]", item) for item in include]
        return await self._get_json(
            f"/courses/{course_id}/modules/{module_id}/items/{item_id}",
            CanvasModuleItem,
            params or None,
        )

    # ------------------------------------------------------------------
    # Pages
    # ------------------------------------------------------------------

    async def get_pages(
        self,
        course_id: int | str,
        *,
        sort: Literal["title", "created_at", "updated_at"] = "updated_at",
        order: Literal["asc", "desc"] = "desc",
        search_term: str | None = None,
        published: bool | None = True,
        per_page: int = 50,
        page: int | None = 1,
    ) -> list[CanvasPage]:
        """List wiki pages in a course."""
        params: list[QueryParam] = [("sort", sort), ("order", order)]
        if published is not None:
            params.append(("published", published))
        if search_term is not None:
            params.append(("search_term", search_term))
        return await self._get_paginated(
            f"/courses/{course_id}/pages",
            CanvasPage,
            params,
            per_page=per_page,
            page=page,
        )

    async def get_page(self, course_id: int | str, page_url: str) -> CanvasPageDetail:
        """Fetch a wiki page including its body by URL slug or page ID."""
        encoded = quote(page_url, safe="")
        return await self._get_json(
            f"/courses/{course_id}/pages/{encoded}",
            CanvasPageDetail,
        )

    async def get_front_page(self, course_id: int | str) -> CanvasPageDetail:
        """Fetch a course's front page."""
        return await self._get_json(
            f"/courses/{course_id}/front_page",
            CanvasPageDetail,
        )

    # ------------------------------------------------------------------
    # Files & Folders
    # ------------------------------------------------------------------

    async def get_files(
        self,
        course_id: int | str,
        *,
        sort: Literal["name", "size", "created_at", "updated_at", "content_type"] = (
            "created_at"
        ),
        order: Literal["asc", "desc"] = "desc",
        search_term: str | None = None,
        per_page: int = 50,
        page: int | None = 1,
    ) -> list[CanvasFile]:
        """List files in a course."""
        params: list[QueryParam] = [("sort", sort), ("order", order)]
        if search_term is not None:
            params.append(("search_term", search_term))
        return await self._get_paginated(
            f"/courses/{course_id}/files",
            CanvasFile,
            params,
            per_page=per_page,
            page=page,
        )

    async def get_file(
        self,
        file_id: int | str,
        *,
        course_id: int | str | None = None,
    ) -> CanvasFile:
        """Fetch file metadata by ID (optionally scoped to a course)."""
        path = (
            f"/courses/{course_id}/files/{file_id}"
            if course_id is not None
            else f"/files/{file_id}"
        )
        return await self._get_json(path, CanvasFile)

    async def get_folders(
        self,
        course_id: int | str,
        *,
        per_page: int = 50,
        page: int | None = 1,
    ) -> list[CanvasFolder]:
        """List folders in a course."""
        return await self._get_paginated(
            f"/courses/{course_id}/folders",
            CanvasFolder,
            per_page=per_page,
            page=page,
        )

    async def get_folder(
        self,
        folder_id: int | str,
        *,
        course_id: int | str | None = None,
    ) -> CanvasFolder:
        """Fetch folder metadata by ID (optionally scoped to a course)."""
        path = (
            f"/courses/{course_id}/folders/{folder_id}"
            if course_id is not None
            else f"/folders/{folder_id}"
        )
        return await self._get_json(path, CanvasFolder)

    async def get_folder_files(
        self,
        folder_id: int | str,
        *,
        sort: Literal["name", "size", "created_at", "updated_at", "content_type"] = (
            "name"
        ),
        order: Literal["asc", "desc"] = "asc",
        per_page: int = 50,
        page: int | None = 1,
    ) -> list[CanvasFile]:
        """List files inside a specific folder."""
        params: list[QueryParam] = [("sort", sort), ("order", order)]
        return await self._get_paginated(
            f"/folders/{folder_id}/files",
            CanvasFile,
            params,
            per_page=per_page,
            page=page,
        )

    async def get_folder_subfolders(
        self,
        folder_id: int | str,
        *,
        per_page: int = 50,
        page: int | None = 1,
    ) -> list[CanvasFolder]:
        """List subfolders inside a specific folder."""
        return await self._get_paginated(
            f"/folders/{folder_id}/folders",
            CanvasFolder,
            per_page=per_page,
            page=page,
        )

    async def download_file(self, url: str) -> bytes:
        """Download file bytes while scoping the Canvas Bearer token to the Canvas origin."""
        if is_same_origin(url, self.base_url):
            response = await self.client.get(url, follow_redirects=True)
            response.raise_for_status()
            return response.content

        async with AsyncClient(timeout=self.timeout, follow_redirects=True) as client:
            response = await client.get(url)
            response.raise_for_status()
            return response.content

    # ------------------------------------------------------------------
    # Assignments, Submissions & Assignment Groups
    # ------------------------------------------------------------------

    async def get_assignments(
        self,
        course_id: int | str,
        *,
        order_by: Literal["position", "name", "due_at"] = "due_at",
        bucket: Literal[
            "past",
            "overdue",
            "undated",
            "ungraded",
            "unsubmitted",
            "upcoming",
            "future",
        ]
        | None = None,
        include: Sequence[str] = ("submission", "score_statistics"),
        search_term: str | None = None,
        per_page: int = 50,
        page: int | None = 1,
    ) -> list[CanvasAssignment]:
        """List assignments in a course."""
        params: list[QueryParam] = [("order_by", order_by)]
        if bucket is not None:
            params.append(("bucket", bucket))
        if search_term is not None:
            params.append(("search_term", search_term))
        for item in include:
            params.append(("include[]", item))
        return await self._get_paginated(
            f"/courses/{course_id}/assignments",
            CanvasAssignment,
            params,
            per_page=per_page,
            page=page,
        )

    async def get_assignment(
        self,
        course_id: int | str,
        assignment_id: int | str,
        *,
        include: Sequence[str] = ("submission", "score_statistics"),
    ) -> CanvasAssignment:
        """Fetch a single assignment by ID."""
        params: list[QueryParam] = [("include[]", item) for item in include]
        return await self._get_json(
            f"/courses/{course_id}/assignments/{assignment_id}",
            CanvasAssignment,
            params or None,
        )

    async def get_assignment_groups(
        self,
        course_id: int | str,
        *,
        include: Sequence[str] = ("assignments", "submission"),
        per_page: int = 50,
        page: int | None = 1,
    ) -> list[CanvasAssignmentGroup]:
        """List assignment groups (with weights/rules and assignments) in a course."""
        params: list[QueryParam] = [("include[]", item) for item in include]
        return await self._get_paginated(
            f"/courses/{course_id}/assignment_groups",
            CanvasAssignmentGroup,
            params,
            per_page=per_page,
            page=page,
        )

    async def get_submissions(
        self,
        course_id: int | str,
        *,
        include: Sequence[str] = ("assignment", "submission_comments"),
        grouped: bool = False,
        per_page: int = 50,
        page: int | None = 1,
    ) -> list[CanvasSubmission]:
        """List the authenticated student's submissions in a course."""
        params: list[QueryParam] = [("student_ids[]", "self")]
        if grouped:
            params.append(("grouped", True))
        for item in include:
            params.append(("include[]", item))
        return await self._get_paginated(
            f"/courses/{course_id}/students/submissions",
            CanvasSubmission,
            params,
            per_page=per_page,
            page=page,
        )

    async def get_submission(
        self,
        course_id: int | str,
        assignment_id: int | str,
        *,
        include: Sequence[str] = ("submission_comments",),
    ) -> CanvasSubmission:
        """Fetch the authenticated student's submission for an assignment."""
        params: list[QueryParam] = [("include[]", item) for item in include]
        return await self._get_json(
            f"/courses/{course_id}/assignments/{assignment_id}/submissions/self",
            CanvasSubmission,
            params or None,
        )

    async def get_rubrics(
        self,
        course_id: int | str,
        *,
        per_page: int = 50,
        page: int | None = 1,
    ) -> list[CanvasRubric]:
        """List rubrics in a course."""
        return await self._get_paginated(
            f"/courses/{course_id}/rubrics",
            CanvasRubric,
            per_page=per_page,
            page=page,
        )

    async def get_rubric(
        self,
        course_id: int | str,
        rubric_id: int | str,
        *,
        include: Sequence[str] = (),
    ) -> CanvasRubric:
        """Fetch a single rubric by ID."""
        params: list[QueryParam] = [("include[]", item) for item in include]
        return await self._get_json(
            f"/courses/{course_id}/rubrics/{rubric_id}",
            CanvasRubric,
            params or None,
        )

    async def get_peer_reviews(
        self,
        course_id: int | str,
        assignment_id: int | str,
        *,
        include: Sequence[str] = ("user",),
        per_page: int = 50,
        page: int | None = 1,
    ) -> list[CanvasPeerReview]:
        """List peer reviews for an assignment."""
        params: list[QueryParam] = [("include[]", item) for item in include]
        return await self._get_paginated(
            f"/courses/{course_id}/assignments/{assignment_id}/peer_reviews",
            CanvasPeerReview,
            params,
            per_page=per_page,
            page=page,
        )

    # ------------------------------------------------------------------
    # Discussions & Announcements
    # ------------------------------------------------------------------

    async def get_discussion_topics(
        self,
        course_id: int | str,
        *,
        only_announcements: bool | None = None,
        order_by: Literal["position", "recent_activity", "title"] | None = None,
        search_term: str | None = None,
        per_page: int = 50,
        page: int | None = 1,
    ) -> list[CanvasDiscussionTopic]:
        """List discussion topics or announcements in a course."""
        params: list[QueryParam] = []
        if only_announcements is not None:
            params.append(("only_announcements", only_announcements))
        if order_by is not None:
            params.append(("order_by", order_by))
        if search_term is not None:
            params.append(("search_term", search_term))
        return await self._get_paginated(
            f"/courses/{course_id}/discussion_topics",
            CanvasDiscussionTopic,
            params,
            per_page=per_page,
            page=page,
        )

    async def get_discussion_topic(
        self,
        course_id: int | str,
        topic_id: int | str,
    ) -> CanvasDiscussionTopic:
        """Fetch a single discussion topic by ID."""
        return await self._get_json(
            f"/courses/{course_id}/discussion_topics/{topic_id}",
            CanvasDiscussionTopic,
        )

    async def get_discussion_view(
        self,
        course_id: int | str,
        topic_id: int | str,
    ) -> CanvasDiscussionView:
        """Fetch the threaded entries and participants of a discussion topic."""
        return await self._get_json(
            f"/courses/{course_id}/discussion_topics/{topic_id}/view",
            CanvasDiscussionView,
        )

    async def get_discussion_entries(
        self,
        course_id: int | str,
        topic_id: int | str,
        *,
        per_page: int = 50,
        page: int | None = 1,
    ) -> list[CanvasDiscussionEntry]:
        """List top-level entries for a course discussion topic."""
        return await self._get_paginated(
            f"/courses/{course_id}/discussion_topics/{topic_id}/entries",
            CanvasDiscussionEntry,
            per_page=per_page,
            page=page,
        )

    async def get_discussion_entry_replies(
        self,
        course_id: int | str,
        topic_id: int | str,
        entry_id: int | str,
        *,
        per_page: int = 50,
        page: int | None = 1,
    ) -> list[CanvasDiscussionEntry]:
        """List replies to a specific course discussion entry."""
        return await self._get_paginated(
            f"/courses/{course_id}/discussion_topics/{topic_id}/entries/{entry_id}/replies",
            CanvasDiscussionEntry,
            per_page=per_page,
            page=page,
        )

    async def get_group_discussion_topics(
        self,
        group_id: int | str,
        *,
        only_announcements: bool | None = None,
        order_by: Literal["position", "recent_activity", "title"] | None = None,
        search_term: str | None = None,
        per_page: int = 50,
        page: int | None = 1,
    ) -> list[CanvasDiscussionTopic]:
        """List discussion topics or announcements in a group."""
        params: list[QueryParam] = []
        if only_announcements is not None:
            params.append(("only_announcements", only_announcements))
        if order_by is not None:
            params.append(("order_by", order_by))
        if search_term is not None:
            params.append(("search_term", search_term))
        return await self._get_paginated(
            f"/groups/{group_id}/discussion_topics",
            CanvasDiscussionTopic,
            params,
            per_page=per_page,
            page=page,
        )

    async def get_group_discussion_topic(
        self,
        group_id: int | str,
        topic_id: int | str,
    ) -> CanvasDiscussionTopic:
        """Fetch a single group discussion topic by ID."""
        return await self._get_json(
            f"/groups/{group_id}/discussion_topics/{topic_id}",
            CanvasDiscussionTopic,
        )

    async def get_group_discussion_view(
        self,
        group_id: int | str,
        topic_id: int | str,
    ) -> CanvasDiscussionView:
        """Fetch the threaded entries and participants of a group discussion topic."""
        return await self._get_json(
            f"/groups/{group_id}/discussion_topics/{topic_id}/view",
            CanvasDiscussionView,
        )

    async def get_announcements(
        self,
        course_ids: Sequence[int | str],
        *,
        start_date: str | None = None,
        end_date: str | None = None,
        active_only: bool = True,
        per_page: int = 50,
        page: int | None = 1,
    ) -> list[CanvasDiscussionTopic]:
        """List announcements across one or more courses."""
        params: list[QueryParam] = [
            ("context_codes[]", course_context_code(cid)) for cid in course_ids
        ]
        params.append(("active_only", active_only))
        if start_date is not None:
            params.append(("start_date", start_date))
        if end_date is not None:
            params.append(("end_date", end_date))
        return await self._get_paginated(
            "/announcements",
            CanvasDiscussionTopic,
            params,
            per_page=per_page,
            page=page,
        )

    # ------------------------------------------------------------------
    # Conversations (Inbox)
    # ------------------------------------------------------------------

    async def get_conversations(
        self,
        *,
        scope: Literal["inbox", "unread", "archived", "starred", "sent"] | None = None,
        per_page: int = 25,
        page: int | None = 1,
    ) -> list[CanvasConversation]:
        """List Inbox conversations for the authenticated user."""
        params: list[QueryParam] = [("scope", scope)] if scope is not None else []
        return await self._get_paginated(
            "/conversations",
            CanvasConversation,
            params,
            per_page=per_page,
            page=page,
        )

    async def get_conversation(
        self,
        conversation_id: int | str,
        *,
        auto_mark_as_read: bool = False,
    ) -> CanvasConversationDetail:
        """Fetch a single Inbox conversation without marking it read by default."""
        return await self._get_json(
            f"/conversations/{conversation_id}",
            CanvasConversationDetail,
            [("auto_mark_as_read", auto_mark_as_read)],
        )

    async def get_unread_count(self) -> CanvasUnreadCount:
        """Return the authenticated user's unread Inbox conversation count."""
        return await self._get_json("/conversations/unread_count", CanvasUnreadCount)

    async def search_recipients(
        self,
        *,
        search: str | None = None,
        context: str | None = None,
        recipient_type: Literal["user", "context"] | None = None,
        per_page: int = 50,
        page: int | None = 1,
    ) -> list[CanvasRecipient]:
        """Search valid Inbox message recipients."""
        params: list[QueryParam] = []
        if search is not None:
            params.append(("search", search))
        if context is not None:
            params.append(("context", context))
        if recipient_type is not None:
            params.append(("type", recipient_type))
        return await self._get_paginated(
            "/search/recipients",
            CanvasRecipient,
            params,
            per_page=per_page,
            page=page,
        )

    # ------------------------------------------------------------------
    # Quizzes (Classic)
    # ------------------------------------------------------------------

    async def get_quizzes(
        self,
        course_id: int | str,
        *,
        search_term: str | None = None,
        per_page: int = 50,
        page: int | None = 1,
    ) -> list[CanvasQuiz]:
        """List Classic Quizzes in a course."""
        params: list[QueryParam] = (
            [("search_term", search_term)] if search_term is not None else []
        )
        return await self._get_paginated(
            f"/courses/{course_id}/quizzes",
            CanvasQuiz,
            params,
            per_page=per_page,
            page=page,
        )

    async def get_quiz(self, course_id: int | str, quiz_id: int | str) -> CanvasQuiz:
        """Fetch a single Classic Quiz by ID."""
        return await self._get_json(
            f"/courses/{course_id}/quizzes/{quiz_id}",
            CanvasQuiz,
        )

    async def get_quiz_submission(
        self,
        course_id: int | str,
        quiz_id: int | str,
    ) -> CanvasQuizSubmissionResponse:
        """Fetch the authenticated student's submission record for a Classic Quiz."""
        return await self._get_json(
            f"/courses/{course_id}/quizzes/{quiz_id}/submission",
            CanvasQuizSubmissionResponse,
        )

    # ------------------------------------------------------------------
    # Planner & Calendar
    # ------------------------------------------------------------------

    async def get_planner_items(
        self,
        *,
        start_date: str | None = None,
        end_date: str | None = None,
        context_codes: Sequence[str] = (),
        filter_mode: Literal["new_activity", "incomplete_items", "complete_items"]
        | None = None,
        per_page: int = 50,
        page: int | None = 1,
    ) -> list[CanvasPlannerItem]:
        """List planner items for the authenticated user."""
        params: list[QueryParam] = []
        if start_date is not None:
            params.append(("start_date", start_date))
        if end_date is not None:
            params.append(("end_date", end_date))
        if filter_mode is not None:
            params.append(("filter", filter_mode))
        for code in context_codes:
            params.append(("context_codes[]", code))
        return await self._get_paginated(
            "/planner/items",
            CanvasPlannerItem,
            params,
            per_page=per_page,
            page=page,
        )

    async def get_planner_notes(
        self,
        *,
        start_date: str | None = None,
        end_date: str | None = None,
        context_codes: Sequence[str] = (),
        per_page: int = 50,
        page: int | None = 1,
    ) -> list[CanvasPlannerNote]:
        """List personal planner notes for the authenticated user."""
        params: list[QueryParam] = []
        if start_date is not None:
            params.append(("start_date", start_date))
        if end_date is not None:
            params.append(("end_date", end_date))
        for code in context_codes:
            params.append(("context_codes[]", code))
        return await self._get_paginated(
            "/planner_notes",
            CanvasPlannerNote,
            params,
            per_page=per_page,
            page=page,
        )

    async def get_planner_note(self, note_id: int | str) -> CanvasPlannerNote:
        """Fetch a single personal planner note by ID."""
        return await self._get_json(f"/planner_notes/{note_id}", CanvasPlannerNote)

    async def get_planner_overrides(
        self,
        *,
        per_page: int = 50,
        page: int | None = 1,
    ) -> list[CanvasPlannerOverride]:
        """List planner completion/dismissal overrides for the authenticated user."""
        return await self._get_paginated(
            "/planner/overrides",
            CanvasPlannerOverride,
            per_page=per_page,
            page=page,
        )

    async def get_calendar_events(
        self,
        *,
        event_type: Literal["event", "assignment"] | None = None,
        start_date: str | None = None,
        end_date: str | None = None,
        context_codes: Sequence[str] = (),
        all_events: bool | None = None,
        excludes: Sequence[str] = ("child_events",),
        per_page: int = 50,
        page: int | None = 1,
    ) -> list[CanvasCalendarEvent]:
        """List calendar events for the authenticated user or contexts."""
        params: list[QueryParam] = []
        if event_type is not None:
            params.append(("type", event_type))
        if start_date is not None:
            params.append(("start_date", start_date))
        if end_date is not None:
            params.append(("end_date", end_date))
        if all_events is not None:
            params.append(("all_events", all_events))
        for code in context_codes:
            params.append(("context_codes[]", code))
        for item in excludes:
            params.append(("excludes[]", item))
        return await self._get_paginated(
            "/calendar_events",
            CanvasCalendarEvent,
            params,
            per_page=per_page,
            page=page,
        )

    async def get_calendar_event(self, event_id: int | str) -> CanvasCalendarEvent:
        """Fetch a single calendar event by ID."""
        return await self._get_json(
            f"/calendar_events/{event_id}",
            CanvasCalendarEvent,
        )

    # ------------------------------------------------------------------
    # Groups
    # ------------------------------------------------------------------

    async def get_groups(
        self,
        *,
        per_page: int = 50,
        page: int | None = 1,
    ) -> list[CanvasGroup]:
        """List active student groups the authenticated user belongs to."""
        return await self._get_paginated(
            "/users/self/groups",
            CanvasGroup,
            per_page=per_page,
            page=page,
        )

    async def get_group(self, group_id: int | str) -> CanvasGroup:
        """Fetch a single group by ID."""
        return await self._get_json(f"/groups/{group_id}", CanvasGroup)

    async def get_group_users(
        self,
        group_id: int | str,
        *,
        per_page: int = 50,
        page: int | None = 1,
    ) -> list[CanvasUser]:
        """List members of a group."""
        return await self._get_paginated(
            f"/groups/{group_id}/users",
            CanvasUser,
            per_page=per_page,
            page=page,
        )

    async def get_group_files(
        self,
        group_id: int | str,
        *,
        sort: Literal["name", "size", "created_at", "updated_at", "content_type"] = (
            "created_at"
        ),
        order: Literal["asc", "desc"] = "desc",
        per_page: int = 50,
        page: int | None = 1,
    ) -> list[CanvasFile]:
        """List files in a group."""
        params: list[QueryParam] = [("sort", sort), ("order", order)]
        return await self._get_paginated(
            f"/groups/{group_id}/files",
            CanvasFile,
            params,
            per_page=per_page,
            page=page,
        )


__all__ = ["CanvasAPI", "QueryParam"]
