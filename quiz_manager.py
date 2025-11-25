"""
Quiz management and business logic for the AI-Powered Learning Companion.

This module contains the QuizManager class which orchestrates all quiz-related
operations including question management, statistics tracking, and game modes.
"""

import random
from datetime import datetime
from typing import Dict, List, Optional, Tuple, Any
from collections import defaultdict

from models import Question, QuestionType, QuestionSource, QuestionList
from file_manager import FileManager
from llm_client import LLMManager
from config.logging_config import get_logger

logger = get_logger(__name__)


class QuizManager:
    """
    Central manager for all quiz operations and business logic.

    Handles question generation, storage, retrieval, statistics tracking,
    and orchestrates practice and test modes with proper weighted selection
    and performance tracking.
    """

    def __init__(
        self,
        file_manager: Optional[FileManager] = None,
        llm_manager: Optional[LLMManager] = None,
        auto_save: bool = True,
    ):
        """
        Initialize QuizManager.

        Args:
            file_manager: FileManager instance (creates new if None)
            llm_manager: LLMManager instance (creates new if None)
            auto_save: Whether to automatically save changes
        """
        self.file_manager = file_manager or FileManager()
        self.llm_manager = llm_manager or LLMManager()
        self.auto_save = auto_save

        # Load existing questions and configuration
        self._questions: Dict[str, Question] = {}
        self._config: Dict[str, Any] = {}

        self._load_data()

        logger.info(f"QuizManager initialized with {len(self._questions)} questions")

    def _load_data(self) -> None:
        """Load questions and configuration from files."""
        # Load questions (FileManager now returns dict directly)
        questions_dict = self.file_manager.load_questions()
        self._questions = questions_dict
        logger.info(f"Loaded {len(questions_dict)} questions")

        # Load configuration
        success, config, error = self.file_manager.load_config()
        if success:
            self._config = config
            logger.info("Configuration loaded successfully")
        else:
            logger.warning(f"Failed to load config, using defaults: {error}")

    def _save_questions(self) -> bool:
        """Save questions to file if auto_save is enabled."""
        if self.auto_save:
            # FileManager expects a dictionary with question_id as keys
            return self.file_manager.save_questions(self._questions)
        return True

    # Question Management Methods

    def add_question(self, question: Question) -> bool:
        """
        Add a new question to the collection.

        Args:
            question: Question to add

        Returns:
            True if successful, False otherwise
        """
        try:
            question._validate()  # Validate before adding
            self._questions[question.question_id] = question

            if self._save_questions():
                logger.info(f"Added question: {question.question_id}")
                return True
            else:
                # Rollback on save failure
                del self._questions[question.question_id]
                logger.error("Failed to save after adding question, rolling back")
                return False

        except Exception as e:
            logger.error(f"Failed to add question: {e}")
            return False

    def get_question(self, question_id: str) -> Optional[Question]:
        """
        Get a question by ID.

        Args:
            question_id: ID of question to retrieve

        Returns:
            Question if found, None otherwise
        """
        return self._questions.get(question_id)

    @property
    def questions(self) -> Dict[str, Question]:
        """Get all questions (for backwards compatibility)."""
        return self._questions

    def get_all_questions(self, enabled_only: bool = False) -> List[Question]:
        """
        Get all questions.

        Args:
            enabled_only: If True, return only enabled questions

        Returns:
            List of questions
        """
        questions = list(self._questions.values())
        if enabled_only:
            questions = [q for q in questions if q.is_enabled]
        return questions

    def update_question(self, question_id: str, **updates: Any) -> bool:
        """
        Update a question's properties.

        Args:
            question_id: ID of question to update
            **updates: Properties to update

        Returns:
            True if successful, False otherwise
        """
        if question_id not in self._questions:
            logger.error(f"Question not found: {question_id}")
            return False

        try:
            question = self._questions[question_id]

            # Update properties
            for key, value in updates.items():
                if hasattr(question, key):
                    setattr(question, key, value)
                else:
                    logger.warning(f"Unknown property: {key}")

            question.modified_at = datetime.now()
            question._validate()  # Validate after updates

            if self._save_questions():
                logger.info(f"Updated question: {question_id}")
                return True
            else:
                logger.error("Failed to save after updating question")
                return False

        except Exception as e:
            logger.error(f"Failed to update question: {e}")
            return False

    def delete_question(self, question_id: str) -> bool:
        """
        Delete a question.

        Args:
            question_id: ID of question to delete

        Returns:
            True if successful, False otherwise
        """
        if question_id not in self._questions:
            logger.error(f"Question not found: {question_id}")
            return False

        try:
            del self._questions[question_id]

            if self._save_questions():
                logger.info(f"Deleted question: {question_id}")
                return True
            else:
                logger.error("Failed to save after deleting question")
                return False

        except Exception as e:
            logger.error(f"Failed to delete question: {e}")
            return False

    def toggle_question_status(self, question_id: str) -> bool:
        """
        Toggle enabled/disabled status of a question.

        Args:
            question_id: ID of question to toggle

        Returns:
            True if successful, False otherwise
        """
        if question_id not in self._questions:
            logger.error(f"Question not found: {question_id}")
            return False

        question = self._questions[question_id]
        question.is_enabled = not question.is_enabled
        question.modified_at = datetime.now()

        status = "enabled" if question.is_enabled else "disabled"

        if self._save_questions():
            logger.info(f"Question {question_id} {status}")
            return True
        else:
            # Rollback
            question.is_enabled = not question.is_enabled
            logger.error("Failed to save status change, rolling back")
            return False

    # Question Generation Methods

    def generate_questions(
        self,
        topic: str,
        count: int = 5,
        difficulty: int = 3,
        focus_areas: Optional[List[str]] = None,
    ) -> Tuple[bool, List[Question], Optional[str]]:
        """
        Generate questions using LLM for a given topic with enhanced parameters.

        Args:
            topic: Topic to generate questions about
            count: Number of questions to generate
            difficulty: Difficulty level (1-5)
            focus_areas: Specific areas to focus on

        Returns:
            Tuple of (success, questions_list, error_message)
        """
        logger.info(
            f"Generating {count} questions for topic: {topic}, difficulty: {difficulty}"
        )

        try:
            # Generate questions using enhanced LLM features
            success, questions_data, error = self.llm_manager.generate_questions(
                topic=topic,
                difficulty=difficulty,
                question_count=count,
                focus_areas=focus_areas,
            )

            if not success or not questions_data:
                return False, [], error or "Failed to generate questions"

            # Convert to Question objects
            questions = []
            for q_data in questions_data:
                try:
                    question = self._create_question_from_llm_data(
                        q_data, topic, difficulty
                    )
                    questions.append(question)
                except Exception as e:
                    logger.warning(f"Skipping invalid question data: {e}")
                    continue

            if not questions:
                return False, [], "No valid questions generated"

            logger.info(f"Successfully generated {len(questions)} questions")
            return True, questions, None

        except Exception as e:
            error_msg = f"Failed to generate questions: {e}"
            logger.error(error_msg)
            return False, [], error_msg

    def _create_question_from_llm_data(
        self, data: Dict[str, Any], topic: str, difficulty: int = 3
    ) -> Question:
        """
        Create a Question object from LLM-generated data.

        Args:
            data: Question data from LLM
            topic: Topic for the question
            difficulty: Difficulty level for the question

        Returns:
            Question object
        """
        question_type = (
            QuestionType.MCQ if data.get("type") == "mcq" else QuestionType.FREEFORM
        )

        # Prepare all fields before creating Question to avoid validation errors
        kwargs = {
            "question_type": question_type,
            "topic": topic,
            "question_text": data["question"],
            "source": QuestionSource.LLM,
            "explanation": data.get("explanation", ""),
            "difficulty_level": difficulty,
        }

        if question_type == QuestionType.MCQ:
            kwargs["options"] = data.get("options", [])
            kwargs["correct_answer"] = data.get("correct_answer", "")
        else:
            kwargs["reference_answer"] = data.get("reference_answer", "")
            kwargs["key_points"] = data.get("key_points", [])

        question = Question(**kwargs)

        return question

    # Practice and Test Mode Methods

    def get_practice_questions(
        self, 
        max_count: int = 10, 
        count: Optional[int] = None,
        topic: Optional[str] = None,
        difficulty: Optional[int] = None
    ) -> QuestionList:
        """
        Get questions for practice mode using weighted random selection.

        Args:
            max_count: Maximum number of questions to return
            count: Alias for max_count (for backward compatibility)
            topic: Filter by topic if provided
            difficulty: Filter by difficulty level if provided

        Returns:
            List of questions for practice
        """
        # Use count if provided, otherwise use max_count
        if count is not None:
            max_count = count
            
        enabled_questions = [q for q in self._questions.values() if q.is_enabled]

        if not enabled_questions:
            return []
        
        # Filter by topic if specified
        if topic:
            enabled_questions = [q for q in enabled_questions if q.topic.lower() == topic.lower()]
        
        # Filter by difficulty if specified
        if difficulty:
            enabled_questions = [q for q in enabled_questions if q.difficulty_level == difficulty]

        # If we have fewer questions than max_count, return all
        if len(enabled_questions) <= max_count:
            return enabled_questions

        # Use weighted random selection based on performance
        weights = [q.statistics.weight for q in enabled_questions]

        try:
            selected = random.choices(enabled_questions, weights=weights, k=max_count)
            logger.info(f"Selected {len(selected)} questions for practice mode")
            return selected
        except Exception as e:
            logger.error(f"Error in weighted selection: {e}")
            # Fallback to random selection
            return random.sample(
                enabled_questions, min(max_count, len(enabled_questions))
            )

    def get_test_questions(self, count: int) -> QuestionList:
        """
        Get questions for test mode using random selection without repetition.

        Args:
            count: Number of questions for the test

        Returns:
            List of questions for test
        """
        enabled_questions = [q for q in self._questions.values() if q.is_enabled]

        if len(enabled_questions) < count:
            logger.warning(
                f"Requested {count} questions but only {len(enabled_questions)} available"
            )
            count = len(enabled_questions)

        if count == 0:
            return []

        selected = random.sample(enabled_questions, count)
        logger.info(f"Selected {len(selected)} questions for test mode")
        return selected

    def evaluate_mcq_answer(self, question: Question, user_answer: str) -> bool:
        """
        Evaluate a multiple choice question answer.

        Args:
            question: The MCQ question
            user_answer: User's selected answer

        Returns:
            True if correct, False otherwise
        """
        if question.question_type != QuestionType.MCQ:
            raise ValueError("Question is not MCQ type")

        # Normalize answers for comparison
        correct = (question.correct_answer or "").strip().upper()
        user = user_answer.strip().upper()

        # Handle both "A" and "A)" formats
        if correct.endswith(")"):
            correct = correct[:-1]
        if user.endswith(")"):
            user = user[:-1]

        return correct == user

    def evaluate_freeform_answer(
        self, question: Question, user_answer: str
    ) -> Dict[str, Any]:
        """
        Evaluate a freeform answer using LLM.

        Args:
            question: The freeform question
            user_answer: User's text answer

        Returns:
            Dictionary with evaluation results
        """
        if question.question_type != QuestionType.FREEFORM:
            return {"error": "Question is not freeform type", "is_correct": False, "score": 0}

        try:
            success, evaluation, error = self.llm_manager.evaluate_answer(
                question.question_text, question.reference_answer or "", user_answer
            )

            if success and evaluation:
                logger.info(
                    f"Freeform answer evaluated: {evaluation.get('is_correct', False)}"
                )
                # Convert score_percentage to score for backward compatibility
                if 'score_percentage' in evaluation:
                    evaluation['score'] = evaluation['score_percentage']
                return evaluation
            else:
                return {"error": error or "Evaluation failed", "is_correct": False, "score": 0}

        except Exception as e:
            error_msg = f"Failed to evaluate freeform answer: {e}"
            logger.error(error_msg)
            return {"error": error_msg, "is_correct": False, "score": 0}

    def record_answer(
        self,
        question_id: str,
        is_correct: bool,
        response_time: float = 0.0,
        is_practice: bool = True,
    ) -> bool:
        """
        Record an answer attempt and update statistics.

        Args:
            question_id: ID of the question
            is_correct: Whether the answer was correct
            response_time: Time taken to answer
            is_practice: Whether this was in practice mode

        Returns:
            True if successful, False otherwise
        """
        if question_id not in self._questions:
            logger.error(f"Question not found: {question_id}")
            return False

        try:
            question = self._questions[question_id]
            question.update_statistics(is_correct, response_time, is_practice)

            if self._save_questions():
                logger.info(
                    f"Recorded answer for {question_id}: {'correct' if is_correct else 'incorrect'}"
                )
                return True
            else:
                logger.error("Failed to save statistics")
                return False

        except Exception as e:
            logger.error(f"Failed to record answer: {e}")
            return False

    def save_test_result(self, score: int, total_questions: int) -> bool:
        """
        Save test result to file.

        Args:
            score: Number of correct answers
            total_questions: Total questions in test

        Returns:
            True if successful, False otherwise
        """
        return self.file_manager.save_test_result(score, total_questions)

    # Statistics and Reporting Methods

    def get_question_statistics(self, topic: Optional[str] = None) -> Dict[str, Any]:
        """
        Get comprehensive statistics about questions.

        Args:
            topic: Filter by topic (None for all topics)

        Returns:
            Dictionary with statistics
        """
        questions = list(self._questions.values())

        if topic:
            questions = [q for q in questions if q.topic.lower() == topic.lower()]

        if not questions:
            return {
                "total_questions": 0,
                "enabled_questions": 0,
                "topics": [],
                "average_success_rate": 0.0,
                "total_attempts": 0,
            }

        # Calculate statistics
        enabled_count = sum(1 for q in questions if q.is_enabled)
        topics = list(set(q.topic for q in questions))
        total_attempts = sum(q.statistics.total_attempts for q in questions)

        # Calculate weighted average success rate
        if total_attempts > 0:
            weighted_success = sum(
                q.statistics.success_rate * q.statistics.total_attempts
                for q in questions
            )
            average_success_rate = weighted_success / total_attempts
        else:
            average_success_rate = 0.0

        # Question type breakdown
        type_breakdown: Dict[str, int] = defaultdict(int)
        for question in questions:
            type_breakdown[question.question_type.value] += 1

        # Source breakdown
        source_breakdown: Dict[str, int] = defaultdict(int)
        for question in questions:
            source_breakdown[question.source.value] += 1

        return {
            "total_questions": len(questions),
            "enabled_questions": enabled_count,
            "topics": sorted(topics),
            "average_success_rate": round(average_success_rate, 2),
            "total_attempts": total_attempts,
            "type_distribution": dict(type_breakdown),
            "source_distribution": dict(source_breakdown),
            "difficulty_distribution": self._get_difficulty_distribution(questions),
        }

    def _get_difficulty_distribution(self, questions: List[Question]) -> Dict[str, int]:
        """Get distribution of questions by difficulty level."""
        # Difficulty distribution
        distribution: Dict[str, int] = defaultdict(int)
        for question in questions:
            distribution[str(question.difficulty_level)] += 1
        return dict(distribution)

    def get_topic_performance(self) -> Dict[str, Dict[str, float]]:
        """
        Get performance statistics by topic.

        Returns:
            Dictionary mapping topics to performance metrics
        """
        topic_stats: Dict[str, Dict[str, int]] = defaultdict(lambda: {"attempts": 0, "correct": 0})

        for question in self._questions.values():
            topic = question.topic
            stats = question.statistics
            topic_stats[topic]["attempts"] += stats.total_attempts
            topic_stats[topic]["correct"] += stats.correct_answers

        # Calculate success rates
        topic_performance: Dict[str, Any] = {}
        for topic, topic_data in topic_stats.items():
            if topic_data["attempts"] > 0:
                success_rate = (topic_data["correct"] / topic_data["attempts"]) * 100
            else:
                success_rate = 0.0

            topic_performance[topic] = {
                "success_rate": round(success_rate, 2),
                "total_attempts": topic_data["attempts"],
                "correct_answers": topic_data["correct"],
            }

        return topic_performance

    def get_recent_performance(self, days: int = 7) -> Dict[str, Any]:
        """
        Get performance statistics for recent period.

        Args:
            days: Number of recent days to analyze

        Returns:
            Dictionary with recent performance data
        """
        cutoff_date = datetime.now().timestamp() - (days * 24 * 3600)
        recent_questions = []

        for question in self._questions.values():
            if (
                question.statistics.last_shown
                and question.statistics.last_shown.timestamp() >= cutoff_date
            ):
                recent_questions.append(question)

        if not recent_questions:
            return {
                "period_days": days,
                "questions_attempted": 0,
                "average_success_rate": 0.0,
            }

        total_attempts = sum(q.statistics.total_attempts for q in recent_questions)
        if total_attempts > 0:
            weighted_success = sum(
                q.statistics.success_rate * q.statistics.total_attempts
                for q in recent_questions
            )
            avg_success = weighted_success / total_attempts
        else:
            avg_success = 0.0

        return {
            "period_days": days,
            "questions_attempted": len(recent_questions),
            "total_attempts": total_attempts,
            "average_success_rate": round(avg_success, 2),
            "topics_covered": len(set(q.topic for q in recent_questions)),
        }

    # Utility Methods

    def search_questions(
        self, query: str, search_fields: Optional[List[str]] = None
    ) -> QuestionList:
        """
        Search questions by text query.

        Args:
            query: Search query
            search_fields: Fields to search in (default: question_text, topic)

        Returns:
            List of matching questions
        """
        if search_fields is None:
            search_fields = ["question_text", "topic"]

        query_lower = query.lower()
        matching_questions = []

        for question in self._questions.values():
            for field in search_fields:
                field_value = getattr(question, field, "")
                if isinstance(field_value, str) and query_lower in field_value.lower():
                    matching_questions.append(question)
                    break

        logger.info(f"Found {len(matching_questions)} questions matching '{query}'")
        return matching_questions

    def export_data(self, file_path: str, format_type: str = "json") -> bool:
        """
        Export all questions to a file.

        Args:
            file_path: Path to export file
            format_type: Export format ("json" or "csv")

        Returns:
            True if successful, False otherwise
        """
        questions = list(self._questions.values())
        return self.file_manager.export_questions(questions, file_path, format_type)

    def get_system_info(self) -> Dict[str, Any]:
        """
        Get system information and health status.

        Returns:
            Dictionary with system information
        """
        file_summary = self.file_manager.get_data_summary()
        question_stats = self.get_question_statistics()

        return {
            "questions_loaded": len(self._questions),
            "auto_save_enabled": self.auto_save,
            "llm_provider": getattr(self.llm_manager, "provider", "unknown"),
            "data_summary": file_summary,
            "question_statistics": question_stats,
        }

    def get_all_topics(self) -> List[str]:
        """
        Get all unique topics from questions.

        Returns:
            List of unique topics
        """
        topics = set()
        for question in self._questions.values():
            if question.topic:
                topics.add(question.topic)
        return sorted(list(topics))

    def get_questions_by_topic(self, topic: str) -> List[Question]:
        """
        Get all questions for a specific topic.

        Args:
            topic: Topic to filter by

        Returns:
            List of questions for the topic
        """
        return [q for q in self._questions.values() if q.topic == topic]

    def get_questions_by_difficulty(self, difficulty: int) -> List[Question]:
        """
        Get all questions for a specific difficulty level.

        Args:
            difficulty: Difficulty level (1-5)

        Returns:
            List of questions for the difficulty level
        """
        return [q for q in self._questions.values() if q.difficulty_level == difficulty]

    def get_question_by_id(self, question_id: str) -> Optional[Question]:
        """Get a question by its ID."""
        return self._questions.get(question_id)

    def set_question_enabled(self, question_id: str, enabled: bool) -> bool:
        """Enable or disable a question."""
        if question_id in self._questions:
            self._questions[question_id].is_enabled = enabled
            return self._save_questions()
        return False

    def update_question_statistics(self, question_id: str, is_correct: bool, response_time: float = 0.0) -> bool:
        """Update statistics for a question."""
        if question_id in self._questions:
            self._questions[question_id].update_statistics(is_correct, response_time, is_practice=True)
            return self._save_questions()
        return False

    def get_statistics_overview(self) -> Dict[str, Any]:
        """Get overall statistics summary."""
        total_questions = len(self._questions)
        enabled_questions = len([q for q in self._questions.values() if q.is_enabled])
        total_attempts = sum(q.statistics.correct_answers + q.statistics.incorrect_answers for q in self._questions.values())
        total_correct = sum(q.statistics.correct_answers for q in self._questions.values())
        
        return {
            "total_questions": total_questions,
            "enabled_questions": enabled_questions,
            "total_attempts": total_attempts,
            "accuracy": total_correct / max(1, total_attempts) * 100,
            "topics": len(set(q.topic for q in self._questions.values())),
            "type_breakdown": {
                "mcq": len([q for q in self._questions.values() if q.question_type.value == "mcq"]),
                "freeform": len([q for q in self._questions.values() if q.question_type.value == "freeform"])
            }
        }

    def _calculate_test_score(self, test_results: List[Dict[str, Any]]) -> float:
        """Calculate test score from results."""
        if not test_results:
            return 0.0
        
        correct_count = sum(1 for result in test_results if result.get("is_correct", False))
        return (correct_count / len(test_results)) * 100

    def _save_test_results(self, test_results: List[Dict[str, Any]], score: float) -> bool:
        """Save test results to file."""
        try:
            correct_count = sum(1 for r in test_results if r.get("is_correct", False))
            total_questions = len(test_results)
            
            # Save to file manager using correct parameters
            return self.file_manager.save_test_result(
                score=int(correct_count),
                total_questions=total_questions
            )
        except Exception as e:
            logger.error(f"Error saving test results: {e}")
            return False

    def _validate_question(self, question: Question) -> None:
        """Validate a question (delegates to Question's validation)."""
        question._validate()
