"""Canvas discussion topic, announcement, and discussion view models."""

from __future__ import annotations

from typing import Any

from pydantic import Field, field_validator

from .base import CanvasModel


class CanvasDiscussionAuthor(CanvasModel):
    """Author metadata embedded on a discussion topic."""

    id: int | None = None
    display_name: str | None = None
    html_url: str | None = None


class CanvasDiscussionTopic(CanvasModel):
    """Canvas discussion topic or course announcement."""

    id: int
    title: str
    message: str | None
    html_url: str
    posted_at: str | None
    created_at: str
    last_reply_at: str | None
    delayed_post_at: str | None
    lock_at: str | None
    todo_date: str | None
    assignment_id: int | None
    discussion_type: str
    discussion_subentry_count: int
    unread_count: int
    is_announcement: bool
    pinned: bool
    published: bool
    locked: bool
    locked_for_user: bool
    user_name: str | None
    # context_code is present only on cross-course /announcements; read_state can be omitted.
    context_code: str | None = None
    read_state: str | None = None
    author: CanvasDiscussionAuthor | None = None

    @field_validator("author", mode="before")
    @classmethod
    def _empty_author_to_none(cls, value: Any) -> Any:
        # Canvas returns `{}` when an announcement has no visible author object.
        if isinstance(value, dict) and not value:
            return None
        return value


class CanvasDiscussionEntry(CanvasModel):
    """Threaded entry within a discussion view."""

    id: int
    user_id: int | None
    parent_id: int | None
    message: str | None
    created_at: str
    updated_at: str
    replies: list[CanvasDiscussionEntry] = Field(default_factory=list)


class CanvasDiscussionParticipant(CanvasModel):
    """Participant metadata in a discussion view."""

    id: int
    display_name: str
    html_url: str | None = None


class CanvasDiscussionView(CanvasModel):
    """Full threaded discussion view returned by ``/discussion_topics/:id/view``."""

    unread_entries: list[int]
    participants: list[CanvasDiscussionParticipant]
    view: list[CanvasDiscussionEntry]


CanvasDiscussionEntry.model_rebuild()

__all__ = [
    "CanvasDiscussionAuthor",
    "CanvasDiscussionEntry",
    "CanvasDiscussionParticipant",
    "CanvasDiscussionTopic",
    "CanvasDiscussionView",
]
