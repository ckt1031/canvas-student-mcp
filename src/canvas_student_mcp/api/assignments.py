from collections.abc import Sequence
from typing import Literal

from ..models import (
    CanvasAssignment,
    CanvasAssignmentGroup,
    CanvasPeerReview,
    CanvasRubric,
    CanvasSubmission,
)
from .base import CanvasClient, QueryParam


class AssignmentsAPI(CanvasClient):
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
