"""Canvas peer review model."""

from .base import CanvasModel
from .user import CanvasUser


class CanvasPeerReview(CanvasModel):
    """Peer review assignment for a submission."""

    id: int
    assessor_id: int
    user_id: int
    asset_id: int
    asset_type: str
    workflow_state: str
    # Included only when requested via include[]=user.
    user: CanvasUser | None = None
    assessor: CanvasUser | None = None


__all__ = ["CanvasPeerReview"]
