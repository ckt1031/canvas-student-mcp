from collections.abc import Sequence
from typing import Literal

from ..models import (
    CanvasCourse,
    CanvasGradingStandard,
    CanvasTab,
)
from .base import CanvasClient, QueryParam


class CoursesAPI(CanvasClient):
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
