from typing import Literal
from urllib.parse import quote

from ..models import (
    CanvasPage,
    CanvasPageDetail,
)
from .base import CanvasClient, QueryParam


class ContentAPI(CanvasClient):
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
