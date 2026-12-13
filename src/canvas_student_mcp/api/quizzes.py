from ..models import (
    CanvasQuiz,
    CanvasQuizSubmissionResponse,
)
from .base import CanvasClient, QueryParam


class QuizzesAPI(CanvasClient):
    async def get_quizzes(
        self,
        course_id: int | str,
        *,
        search_term: str | None = None,
        per_page: int = 50,
        page: int | None = 1,
    ) -> list[CanvasQuiz]:
        """List Classic Quizzes in a course."""
        params: list[QueryParam] = (
            [("search_term", search_term)] if search_term is not None else []
        )
        return await self._get_paginated(
            f"/courses/{course_id}/quizzes",
            CanvasQuiz,
            params,
            per_page=per_page,
            page=page,
        )

    async def get_quiz(self, course_id: int | str, quiz_id: int | str) -> CanvasQuiz:
        """Fetch a single Classic Quiz by ID."""
        return await self._get_json(
            f"/courses/{course_id}/quizzes/{quiz_id}",
            CanvasQuiz,
        )

    async def get_quiz_submission(
        self,
        course_id: int | str,
        quiz_id: int | str,
    ) -> CanvasQuizSubmissionResponse:
        """Fetch the authenticated student's submission record for a Classic Quiz."""
        return await self._get_json(
            f"/courses/{course_id}/quizzes/{quiz_id}/submission",
            CanvasQuizSubmissionResponse,
        )
