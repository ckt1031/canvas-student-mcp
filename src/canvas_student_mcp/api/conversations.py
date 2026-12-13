from typing import Literal

from ..models import (
    CanvasConversation,
    CanvasConversationDetail,
    CanvasRecipient,
    CanvasUnreadCount,
)
from .base import CanvasClient, QueryParam


class ConversationsAPI(CanvasClient):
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
