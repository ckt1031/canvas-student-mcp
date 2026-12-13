from typing import Literal

from httpx import AsyncClient

from ..models import (
    CanvasFile,
    CanvasFolder,
)
from ..utils import (
    is_same_origin,
)
from .base import CanvasClient, QueryParam


class FilesAPI(CanvasClient):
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
        search_term: str | None = None,
        per_page: int = 50,
        page: int | None = 1,
    ) -> list[CanvasFile]:
        """List files inside a specific folder."""
        params: list[QueryParam] = [("sort", sort), ("order", order)]
        if search_term is not None:
            params.append(("search_term", search_term))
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
