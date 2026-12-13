"""Canvas Inbox conversation and recipient search models."""

from pydantic import Field

from .base import CanvasModel


class CanvasConversationParticipant(CanvasModel):
    """Participant in a Canvas Inbox conversation."""

    id: int
    name: str
    full_name: str


class CanvasConversationMessage(CanvasModel):
    """Individual message within a Canvas Inbox conversation."""

    id: int
    created_at: str
    body: str
    author_id: int | None
    generated: bool
    participating_user_ids: list[int]


class CanvasConversation(CanvasModel):
    """Canvas Inbox conversation summary."""

    id: int
    subject: str | None
    workflow_state: str
    last_message: str | None
    last_message_at: str | None
    message_count: int
    starred: bool
    subscribed: bool
    private: bool
    participants: list[CanvasConversationParticipant]
    # Omitted when the conversation is not associated with a course or group.
    context_code: str | None = None
    context_name: str | None = None


class CanvasConversationDetail(CanvasConversation):
    """Canvas Inbox conversation including full message history."""

    messages: list[CanvasConversationMessage]
    cannot_reply: bool = False


class CanvasUnreadCount(CanvasModel):
    """Unread Inbox conversation count."""

    unread_count: int


class CanvasRecipient(CanvasModel):
    """Recipient candidate returned by ``GET /search/recipients``."""

    id: int | str
    name: str
    full_name: str
    pronouns: str | None = None
    avatar_url: str | None = None
    common_courses: dict[str, list[str]] = Field(default_factory=dict)
    common_groups: dict[str, list[str]] = Field(default_factory=dict)


__all__ = [
    "CanvasConversation",
    "CanvasConversationDetail",
    "CanvasConversationMessage",
    "CanvasConversationParticipant",
    "CanvasRecipient",
    "CanvasUnreadCount",
]
