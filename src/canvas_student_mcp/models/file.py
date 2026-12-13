"""Canvas file and folder models."""

from pydantic import Field

from .base import CanvasModel


class CanvasFile(CanvasModel):
    """Canvas file metadata."""

    id: int
    folder_id: int
    display_name: str
    filename: str
    content_type: str = Field(alias="content-type")
    url: str
    size: int
    created_at: str
    updated_at: str
    modified_at: str
    unlock_at: str | None
    lock_at: str | None
    locked: bool
    hidden: bool
    locked_for_user: bool
    mime_class: str


class CanvasFolder(CanvasModel):
    """Canvas folder metadata."""

    id: int
    name: str
    full_name: str
    parent_folder_id: int | None
    context_type: str
    context_id: int
    files_count: int
    folders_count: int
    created_at: str
    updated_at: str
    unlock_at: str | None
    lock_at: str | None
    locked: bool
    hidden: bool | None
    locked_for_user: bool


__all__ = ["CanvasFile", "CanvasFolder"]
