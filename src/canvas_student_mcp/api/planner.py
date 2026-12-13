from collections.abc import Sequence
from typing import Literal

from ..models import (
    CanvasCalendarEvent,
    CanvasPlannerItem,
    CanvasPlannerNote,
    CanvasPlannerOverride,
)
from .base import CanvasClient, QueryParam


class PlannerAPI(CanvasClient):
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
