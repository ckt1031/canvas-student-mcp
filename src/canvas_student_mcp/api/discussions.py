from collections.abc import Sequence
from typing import Literal

from ..models import (
    CanvasDiscussionEntry,
    CanvasDiscussionTopic,
    CanvasDiscussionView,
)
from ..utils import (
    course_context_code,
)
from .base import CanvasClient, QueryParam


class DiscussionsAPI(CanvasClient):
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
