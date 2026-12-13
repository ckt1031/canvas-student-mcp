"""Canvas file and folder models."""

from pydantic import Field

from .base import CanvasModel


class CanvasFile(CanvasModel):
    """Canvas file metadata."""

    id: int
    folder_id: int
    display_name: str
    filename: str
    upload_status: str
    content_type: str = Field(alias="content-type")
    # Verifier-signed download URL. Agents must use it as-is without stripping
    # query parameters, otherwise Canvas returns a login page instead of the file.
    url: str
    size: int
    created_at: str
    updated_at: str
    modified_at: str
    # Always sent; null while the file has no unlock or lock date.
    unlock_at: str | None
    lock_at: str | None
    locked: bool
    hidden: bool
    hidden_for_user: bool
    # Always sent; null unless the file has a thumbnail image.
    thumbnail_url: str | None
    locked_for_user: bool
    mime_class: str
    # Always sent; null unless the file is a media (video/audio) entry.
    media_entry_id: str | None
    category: str
    visibility_level: str
    # Present only on the single-file response for previewable documents.
    canvadoc_session_url: str | None = None


class CanvasFolder(CanvasModel):
    """Canvas folder metadata."""

    id: int
    name: str
    full_name: str
    # Always sent; null on the root course files folder.
    position: int | None
    parent_folder_id: int | None
    context_type: str
    context_id: int
    all_url: str
    folders_url: str
    files_url: str
    files_count: int
    folders_count: int
    created_at: str
    updated_at: str
    # Always sent; null while the folder has no unlock or lock date.
    unlock_at: str | None
    lock_at: str | None
    locked: bool
    # Always sent; null unless the folder was explicitly hidden.
    hidden: bool | None
    hidden_for_user: bool
    locked_for_user: bool
    for_submissions: bool
    can_upload: bool


__all__ = ["CanvasFile", "CanvasFolder"]
