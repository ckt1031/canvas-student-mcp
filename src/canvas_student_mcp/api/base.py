"""Shared Canvas HTTP client, retries and pagination."""

import asyncio
import os
from collections.abc import Sequence
from typing import Self

from httpx import AsyncClient, Response
from pydantic import TypeAdapter

from ..utils import (
    is_same_origin,
    normalize_api_base,
    parse_retry_after,
    validate_path,
)

type QueryParam = tuple[str, str | int | float | bool]


class CanvasClient:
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
