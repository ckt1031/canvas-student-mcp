"""Pydantic models for Canvas LMS REST API responses."""

from .assignment import (
    CanvasAssignment,
    CanvasAssignmentGroup,
    CanvasAssignmentGroupRules,
    CanvasScoreStatistics,
    CanvasSubmission,
    CanvasSubmissionAttachment,
    CanvasSubmissionComment,
)
from .base import CanvasModel
from .conversation import (
    CanvasConversation,
    CanvasConversationDetail,
    CanvasConversationMessage,
    CanvasConversationParticipant,
    CanvasRecipient,
    CanvasUnreadCount,
)
from .course import (
    CanvasCourse,
    CanvasEnrollment,
    CanvasGradingSchemeEntry,
    CanvasGradingStandard,
    CanvasTab,
    CanvasTerm,
)
from .discussion import (
    CanvasDiscussionAuthor,
    CanvasDiscussionEntry,
    CanvasDiscussionParticipant,
    CanvasDiscussionTopic,
    CanvasDiscussionView,
)
from .file import CanvasFile, CanvasFolder
from .group import CanvasGroup
from .module import (
    CanvasModule,
    CanvasModuleCompletionRequirement,
    CanvasModuleItem,
    CanvasModuleItemContentDetails,
)
from .page import CanvasPage, CanvasPageDetail, CanvasPageEditor
from .peer_review import CanvasPeerReview
from .planner import (
    CanvasCalendarEvent,
    CanvasPlannable,
    CanvasPlannerItem,
    CanvasPlannerNote,
    CanvasPlannerOverride,
    CanvasPlannerSubmissionStatus,
)
from .quiz import CanvasQuiz, CanvasQuizSubmission, CanvasQuizSubmissionResponse
from .rubric import (
    CanvasRubric,
    CanvasRubricCriterion,
    CanvasRubricCriterionAssessment,
    CanvasRubricRating,
)
from .user import (
    CanvasActivityStreamItem,
    CanvasActivityStreamSummary,
    CanvasTodoItem,
    CanvasUser,
    CanvasUserProfile,
)

__all__ = [
    "CanvasActivityStreamItem",
    "CanvasActivityStreamSummary",
    "CanvasAssignment",
    "CanvasAssignmentGroup",
    "CanvasAssignmentGroupRules",
    "CanvasCalendarEvent",
    "CanvasConversation",
    "CanvasConversationDetail",
    "CanvasConversationMessage",
    "CanvasConversationParticipant",
    "CanvasCourse",
    "CanvasDiscussionAuthor",
    "CanvasDiscussionEntry",
    "CanvasDiscussionParticipant",
    "CanvasDiscussionTopic",
    "CanvasDiscussionView",
    "CanvasEnrollment",
    "CanvasFile",
    "CanvasFolder",
    "CanvasGradingSchemeEntry",
    "CanvasGradingStandard",
    "CanvasGroup",
    "CanvasModel",
    "CanvasModule",
    "CanvasModuleCompletionRequirement",
    "CanvasModuleItem",
    "CanvasModuleItemContentDetails",
    "CanvasPage",
    "CanvasPageDetail",
    "CanvasPageEditor",
    "CanvasPeerReview",
    "CanvasPlannable",
    "CanvasPlannerItem",
    "CanvasPlannerNote",
    "CanvasPlannerOverride",
    "CanvasPlannerSubmissionStatus",
    "CanvasQuiz",
    "CanvasQuizSubmission",
    "CanvasQuizSubmissionResponse",
    "CanvasRecipient",
    "CanvasRubric",
    "CanvasRubricCriterion",
    "CanvasRubricCriterionAssessment",
    "CanvasRubricRating",
    "CanvasScoreStatistics",
    "CanvasSubmission",
    "CanvasSubmissionAttachment",
    "CanvasSubmissionComment",
    "CanvasTab",
    "CanvasTerm",
    "CanvasTodoItem",
    "CanvasUnreadCount",
    "CanvasUser",
    "CanvasUserProfile",
]
