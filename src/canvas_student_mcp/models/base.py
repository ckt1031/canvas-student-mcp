"""Shared base model for Canvas API responses."""

from pydantic import BaseModel, ConfigDict


class CanvasModel(BaseModel):
    """Base Pydantic model that ignores unmodeled upstream Canvas fields."""

    model_config = ConfigDict(extra="ignore", populate_by_name=True)


__all__ = ["CanvasModel"]
