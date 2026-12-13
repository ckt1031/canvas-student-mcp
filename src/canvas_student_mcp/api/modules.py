"""Canvas course modules and module items API."""

from collections.abc import Sequence

from ..models import CanvasModule, CanvasModuleItem
from .base import CanvasClient, QueryParam


class ModulesAPI(CanvasClient):
    async def get_modules(
        self,
        course_id: int | str,
        *,
        include: Sequence[str] = ("items", "content_details"),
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
        include: Sequence[str] = ("items", "content_details"),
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
