"""Canvas rubric, criterion, rating, and rubric assessment models."""

from pydantic import Field

from .base import CanvasModel


class CanvasRubricRating(CanvasModel):
    """Rating level within a rubric criterion."""

    id: str
    description: str
    points: float
    criterion_id: str | None = None
    long_description: str | None = None


class CanvasRubricCriterion(CanvasModel):
    """Single criterion row in a Canvas rubric."""

    id: str
    description: str
    points: float
    ratings: list[CanvasRubricRating]
    long_description: str | None = None
    criterion_use_range: bool = False


class CanvasRubricCriterionAssessment(CanvasModel):
    """Score and comment awarded for a single rubric criterion."""

    points: float | None = None
    rating_id: str | None = None
    comments: str | None = None


class CanvasRubric(CanvasModel):
    """Canvas rubric definition."""

    id: int
    title: str
    context_id: int
    context_type: str
    points_possible: float | None = None
    free_form_criterion_comments: bool = False
    hide_score_total: bool = False
    data: list[CanvasRubricCriterion] = Field(default_factory=list)


__all__ = [
    "CanvasRubric",
    "CanvasRubricCriterion",
    "CanvasRubricCriterionAssessment",
    "CanvasRubricRating",
]
