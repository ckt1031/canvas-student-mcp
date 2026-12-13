"""Student-facing assignment grades."""

from .assignment import CanvasSubmission
from .base import CanvasModel
from .rubric import CanvasRubricCriterionAssessment


class CanvasCriterionGrade(CanvasRubricCriterionAssessment):
    description: str | None
    points_possible: float | None
    rating: str | None


class CanvasGrade(CanvasModel):
    assignment_id: int
    name: str | None
    grade: str | None
    score: float | None
    points_possible: float | None
    excused: bool | None
    rubric_assessment: dict[str, CanvasCriterionGrade]

    @classmethod
    def from_submission(cls, submission: CanvasSubmission) -> CanvasGrade:
        assignment = submission.assignment
        criteria = {row.id: row for row in assignment.rubric} if assignment else {}
        assessed = {}
        for key, assessment in (submission.rubric_assessment or {}).items():
            row = criteria.get(key)
            ratings = row.ratings if row else []
            assessed[key] = CanvasCriterionGrade(
                **assessment.model_dump(),
                description=row.description if row else None,
                points_possible=row.points if row else None,
                rating=next(
                    (r.description for r in ratings if r.id == assessment.rating_id),
                    None,
                ),
            )
        # Canvas can release criterion feedback without an overall grade.
        return cls(
            assignment_id=submission.assignment_id,
            name=assignment.name if assignment else None,
            grade=submission.grade,
            score=submission.score,
            points_possible=assignment.points_possible if assignment else None,
            excused=submission.excused,
            rubric_assessment=assessed,
        )
