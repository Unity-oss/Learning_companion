"""
Data models for the AI-Powered Learning Companion.

This module contains the core data classes that represent questions,
statistics, and other data structures used throughout the application.
"""

import uuid
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from config.logging_config import get_logger

logger = get_logger(__name__)


class QuestionType(Enum):
    """Enumeration of supported question types."""

    MCQ = "mcq"
    FREEFORM = "freeform"


class QuestionSource(Enum):
    """Enumeration of question sources."""

    LLM = "llm"
    MANUAL = "manual"


@dataclass
class QuestionStatistics:
    """
    Statistics tracking for a question's performance.

    Attributes:
        times_shown_practice: Number of times shown in practice mode
        times_shown_test: Number of times shown in test mode
        correct_answers: Number of times answered correctly
        incorrect_answers: Number of times answered incorrectly
        last_shown: Timestamp of when question was last shown
        average_response_time: Average time taken to answer (seconds)
    """

    times_shown_practice: int = 0
    times_shown_test: int = 0
    correct_answers: int = 0
    incorrect_answers: int = 0
    last_shown: Optional[datetime] = None
    average_response_time: float = 0.0

    @property
    def total_attempts(self) -> int:
        """Total number of times the question has been attempted."""
        return self.correct_answers + self.incorrect_answers

    @property
    def success_rate(self) -> float:
        """Success rate as a percentage (0-100)."""
        if self.total_attempts == 0:
            return 0.0
        return (self.correct_answers / self.total_attempts) * 100

    @property
    def weight(self) -> float:
        """
        Weight for question selection in practice mode.

        Returns higher weight for questions answered incorrectly more often.
        Range: 0.1 (very easy/often correct) to 2.0 (very difficult/often wrong)
        """
        if self.total_attempts == 0:
            return 1.0  # Default weight for new questions

        # Calculate weight based on failure rate
        failure_rate = self.incorrect_answers / self.total_attempts

        # Scale weight: 0.1 for 0% failure rate, 2.0 for 100% failure rate
        weight = 0.1 + (failure_rate * 1.9)

        return weight


@dataclass
class Question:
    """
    Represents a single question with all its metadata and statistics.

    This is the core data model for questions in the learning companion.
    Supports both multiple choice questions (MCQ) and freeform text questions.

    Attributes:
        question_id: Unique identifier for the question
        question_type: Type of question (MCQ or FREEFORM)
        topic: Subject/topic area of the question
        question_text: The actual question text
        options: List of options for MCQ (None for freeform)
        correct_answer: Correct answer/option for MCQ
        reference_answer: Reference answer for freeform questions
        key_points: Key points that should be covered in freeform answers
        explanation: Explanation of why the answer is correct
        source: How the question was created (LLM or MANUAL)
        is_enabled: Whether question is enabled for practice/test
        difficulty_level: Subjective difficulty (1-5 scale)
        created_at: When the question was created
        modified_at: When the question was last modified
        statistics: Performance statistics for this question
    """

    # Auto-assigned fields
    question_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    tags: List[str] = field(default_factory=list)
    question_type: QuestionType = QuestionType.FREEFORM
    topic: str = ""
    question_text: str = ""
    options: Optional[List[str]] = None
    correct_answer: Optional[str] = None
    reference_answer: Optional[str] = None
    key_points: List[str] = field(default_factory=list)
    explanation: str = ""
    source: QuestionSource = QuestionSource.MANUAL
    is_enabled: bool = True
    difficulty_level: int = 3
    created_at: datetime = field(default_factory=datetime.now)
    modified_at: datetime = field(default_factory=datetime.now)
    statistics: QuestionStatistics = field(default_factory=QuestionStatistics)

    def __post_init__(self) -> None:
        """Validate question data after initialization."""
        self._validate()
        logger.debug(
            f"Created question: {self.question_id} - {self.question_text[:50]}..."
        )

    def _validate(self) -> None:
        """
        Validate question data for consistency.

        Raises:
            ValueError: If question data is invalid
        """
        if not self.question_text.strip():
            raise ValueError("Question text cannot be empty")

        if not self.topic.strip():
            raise ValueError("Question topic cannot be empty")

        if self.question_type == QuestionType.MCQ:
            if not self.options or len(self.options) < 2:
                raise ValueError("MCQ questions must have at least 2 options")
            if not self.correct_answer:
                raise ValueError("MCQ questions must have a correct answer")
            if self.correct_answer not in [
                opt.split(") ")[0] if ") " in opt else opt for opt in self.options
            ]:
                raise ValueError("Correct answer must match one of the options")

        elif self.question_type == QuestionType.FREEFORM:
            if not self.reference_answer:
                raise ValueError("Freeform questions must have a reference answer")

        if not (1 <= self.difficulty_level <= 5):
            raise ValueError("Difficulty level must be between 1 and 5")

    def update_statistics(
        self, is_correct: bool, response_time: float = 0.0, is_practice: bool = True
    ) -> None:
        """
        Update question statistics after an attempt.

        Args:
            is_correct: Whether the answer was correct
            response_time: Time taken to answer in seconds
            is_practice: Whether this was in practice mode (vs test mode)
        """
        if is_practice:
            self.statistics.times_shown_practice += 1
        else:
            self.statistics.times_shown_test += 1

        if is_correct:
            self.statistics.correct_answers += 1
        else:
            self.statistics.incorrect_answers += 1

        # Update average response time
        if response_time > 0:
            total_attempts = self.statistics.total_attempts
            if total_attempts == 1:
                self.statistics.average_response_time = response_time
            else:
                # Calculate running average
                current_avg = self.statistics.average_response_time
                self.statistics.average_response_time = (
                    (current_avg * (total_attempts - 1)) + response_time
                ) / total_attempts

        self.statistics.last_shown = datetime.now()
        self.modified_at = datetime.now()

        logger.info(
            f"Updated stats for question {self.question_id}: {self.statistics.success_rate:.1f}% success rate"
        )

    def to_dict(self) -> Dict[str, Any]:
        """
        Convert question to dictionary for JSON serialization.

        Returns:
            Dictionary representation of the question
        """
        data = {
            "question_id": self.question_id,
            "question_type": self.question_type.value,
            "topic": self.topic,
            "question_text": self.question_text,
            "options": self.options,
            "correct_answer": self.correct_answer,
            "reference_answer": self.reference_answer,
            "key_points": self.key_points,
            "explanation": self.explanation,
            "source": self.source.value,
            "is_enabled": self.is_enabled,
            "difficulty_level": self.difficulty_level,
            "created_at": self.created_at.isoformat(),
            "modified_at": self.modified_at.isoformat(),
            "statistics": {
                "times_shown_practice": self.statistics.times_shown_practice,
                "times_shown_test": self.statistics.times_shown_test,
                "correct_answers": self.statistics.correct_answers,
                "incorrect_answers": self.statistics.incorrect_answers,
                "last_shown": (
                    self.statistics.last_shown.isoformat()
                    if self.statistics.last_shown
                    else None
                ),
                "average_response_time": self.statistics.average_response_time,
            },
        }
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Question":
        """
        Create Question from dictionary (for JSON deserialization).

        Args:
            data: Dictionary containing question data

        Returns:
            Question instance
        """
        # Parse statistics
        stats_data = data.get("statistics", {})
        statistics = QuestionStatistics(
            times_shown_practice=stats_data.get("times_shown_practice", 0),
            times_shown_test=stats_data.get("times_shown_test", 0),
            correct_answers=stats_data.get("correct_answers", 0),
            incorrect_answers=stats_data.get("incorrect_answers", 0),
            last_shown=(
                datetime.fromisoformat(stats_data["last_shown"])
                if stats_data.get("last_shown")
                else None
            ),
            average_response_time=stats_data.get("average_response_time", 0.0),
        )

        return cls(
            question_id=data["question_id"],
            question_type=QuestionType(data["question_type"]),
            topic=data["topic"],
            question_text=data["question_text"],
            options=data.get("options"),
            correct_answer=data.get("correct_answer"),
            reference_answer=data.get("reference_answer"),
            key_points=data.get("key_points", []),
            explanation=data.get("explanation", ""),
            source=QuestionSource(data.get("source", "manual")),
            is_enabled=data.get("is_enabled", True),
            difficulty_level=data.get("difficulty_level", 3),
            created_at=datetime.fromisoformat(data["created_at"]),
            modified_at=datetime.fromisoformat(data["modified_at"]),
            statistics=statistics,
        )

    def get_display_summary(self) -> str:
        """
        Get a formatted summary for display purposes.

        Returns:
            Formatted string with question summary
        """
        summary = f"[{self.question_id[:8]}] {self.question_type.value.upper()}: {self.question_text[:80]}"
        if len(self.question_text) > 80:
            summary += "..."
        summary += (
            f"\nTopic: {self.topic} | Success Rate: {self.statistics.success_rate:.1f}%"
        )
        summary += f" | Attempts: {self.statistics.total_attempts} | Status: {'Enabled' if self.is_enabled else 'Disabled'}"
        return summary


# Type aliases for convenience
QuestionDict = Dict[str, Any]
QuestionList = List[Question]
