from typing import Literal

from ..models import (
    CanvasActivityStreamItem,
    CanvasActivityStreamSummary,
    CanvasFile,
    CanvasGroup,
    CanvasTodoItem,
    CanvasUser,
    CanvasUserProfile,
)
from .base import CanvasClient, QueryParam


class UsersAPI(CanvasClient):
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
