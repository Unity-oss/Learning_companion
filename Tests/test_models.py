"""
Unit tests for the models module.

Tests the core data classes including Question, QuestionStatistics,
and their associated methods and properties.
"""

import unittest
import json
from datetime import datetime
from unittest.mock import Mock, patch

from models import (
    Question,
    QuestionStatistics,
    QuestionType,
    QuestionSource,
)


class TestQuestionStatistics(unittest.TestCase):
    """Test cases for QuestionStatistics class."""

    def setUp(self):
        """Set up test fixtures."""
        self.stats = QuestionStatistics()

    def test_initialization_default_values(self):
        """Test that QuestionStatistics initializes with correct defaults."""
        self.assertEqual(self.stats.times_shown_practice, 0)
        self.assertEqual(self.stats.times_shown_test, 0)
        self.assertEqual(self.stats.correct_answers, 0)
        self.assertEqual(self.stats.incorrect_answers, 0)
        self.assertIsNone(self.stats.last_shown)
        self.assertEqual(self.stats.average_response_time, 0.0)

    def test_total_attempts_property(self):
        """Test total_attempts property calculation."""
        self.assertEqual(self.stats.total_attempts, 0)
        
        self.stats.correct_answers = 5
        self.stats.incorrect_answers = 3
        self.assertEqual(self.stats.total_attempts, 8)

    def test_success_rate_property_no_attempts(self):
        """Test success_rate when no attempts made."""
        self.assertEqual(self.stats.success_rate, 0.0)

    def test_success_rate_property_with_attempts(self):
        """Test success_rate calculation with attempts."""
        self.stats.correct_answers = 7
        self.stats.incorrect_answers = 3
        self.assertEqual(self.stats.success_rate, 70.0)
        
        self.stats.correct_answers = 10
        self.stats.incorrect_answers = 0
        self.assertEqual(self.stats.success_rate, 100.0)

    def test_weight_property_no_attempts(self):
        """Test weight property with no attempts."""
        self.assertEqual(self.stats.weight, 1.0)

    def test_weight_property_perfect_score(self):
        """Test weight property with perfect score (low weight)."""
        self.stats.correct_answers = 10
        self.stats.incorrect_answers = 0
        self.assertEqual(self.stats.weight, 0.1)

    def test_weight_property_all_wrong(self):
        """Test weight property with all wrong answers (high weight)."""
        self.stats.correct_answers = 0
        self.stats.incorrect_answers = 10
        self.assertEqual(self.stats.weight, 2.0)

    def test_weight_property_mixed_results(self):
        """Test weight property with mixed results."""
        self.stats.correct_answers = 6
        self.stats.incorrect_answers = 4
        # 40% failure rate: 0.1 + (0.4 * 1.9) = 0.86
        self.assertAlmostEqual(self.stats.weight, 0.86, places=2)


class TestQuestion(unittest.TestCase):
    """Test cases for Question class."""

    def setUp(self):
        """Set up test fixtures."""
        # Create MCQ question with all required fields to pass validation
        self.mcq_question = Question(
            question_type=QuestionType.MCQ,
            topic="Mathematics",
            question_text="What is 2 + 2?",
            source=QuestionSource.MANUAL,
            options=["A) 3", "B) 4", "C) 5", "D) 6"],
            correct_answer="B"
        )
        
        self.freeform_question = Question(
            question_type=QuestionType.FREEFORM,
            topic="Science",
            question_text="Explain photosynthesis",
            source=QuestionSource.LLM,
            reference_answer="Process by which plants convert sunlight into energy"
        )

    def test_question_initialization(self):
        """Test Question initialization with required fields."""
        self.assertEqual(self.mcq_question.question_type, QuestionType.MCQ)
        self.assertEqual(self.mcq_question.topic, "Mathematics")
        self.assertEqual(self.mcq_question.question_text, "What is 2 + 2?")
        self.assertEqual(self.mcq_question.source, QuestionSource.MANUAL)
        self.assertIsInstance(self.mcq_question.question_id, str)
        self.assertTrue(self.mcq_question.is_enabled)

    def test_question_id_uniqueness(self):
        """Test that each question gets a unique ID."""
        q1 = Question(
            question_type=QuestionType.FREEFORM,  # Use freeform to avoid validation
            topic="Test",
            question_text="Test question 1",
            source=QuestionSource.MANUAL,
            reference_answer="Answer 1"
        )
        q2 = Question(
            question_type=QuestionType.FREEFORM,  # Use freeform to avoid validation
            topic="Test",
            question_text="Test question 2",
            source=QuestionSource.MANUAL,
            reference_answer="Answer 2"
        )
        self.assertNotEqual(q1.question_id, q2.question_id)

    def test_mcq_question_setup(self):
        """Test MCQ question with options and correct answer."""
        # MCQ is already set up in setUp() method
        self.assertIsNotNone(self.mcq_question.options)
        if self.mcq_question.options is not None:
            self.assertEqual(len(self.mcq_question.options), 4)
        self.assertEqual(self.mcq_question.correct_answer, "B")

    def test_freeform_question_setup(self):
        """Test freeform question with reference answer and key points."""
        self.freeform_question.reference_answer = "Process by which plants convert sunlight into energy"
        self.freeform_question.key_points = ["sunlight", "chlorophyll", "glucose", "oxygen"]
        
        self.assertEqual(
            self.freeform_question.reference_answer,
            "Process by which plants convert sunlight into energy"
        )
        self.assertEqual(len(self.freeform_question.key_points), 4)

    def test_question_statistics_integration(self):
        """Test that Question includes QuestionStatistics."""
        self.assertIsInstance(self.mcq_question.statistics, QuestionStatistics)
        
        # Test updating statistics
        self.mcq_question.statistics.correct_answers = 5
        self.mcq_question.statistics.incorrect_answers = 2
        self.assertEqual(self.mcq_question.statistics.total_attempts, 7)
        self.assertAlmostEqual(self.mcq_question.statistics.success_rate, 71.43, places=2)

    def test_question_timestamps(self):
        """Test that created_at timestamp is set."""
        self.assertIsInstance(self.mcq_question.created_at, datetime)
        self.assertLessEqual(
            self.mcq_question.created_at,
            datetime.now(),
            "Created timestamp should be in the past or present"
        )

    def test_question_serialization(self):
        """Test question can be serialized to dict for JSON storage."""
        # Set up additional fields for complete MCQ question
        self.mcq_question.explanation = "Basic addition: 2 + 2 = 4"
        self.mcq_question.difficulty_level = 1
        self.mcq_question.tags = ["basic", "arithmetic"]
        
        # Convert to dict (would be used for JSON serialization)
        question_dict = {
            "question_id": self.mcq_question.question_id,
            "question_type": self.mcq_question.question_type.value,
            "topic": self.mcq_question.topic,
            "question_text": self.mcq_question.question_text,
            "options": self.mcq_question.options,
            "correct_answer": self.mcq_question.correct_answer,
            "explanation": self.mcq_question.explanation,
            "difficulty_level": self.mcq_question.difficulty_level,
            "tags": self.mcq_question.tags,
            "source": self.mcq_question.source.value,
            "is_enabled": self.mcq_question.is_enabled,
        }
        
        # Test that all fields are serializable
        json_str = json.dumps(question_dict)
        self.assertIsInstance(json_str, str)
        
        # Test deserialization
        loaded_dict = json.loads(json_str)
        self.assertEqual(loaded_dict["question_type"], "mcq")
        self.assertEqual(loaded_dict["topic"], "Mathematics")
        self.assertEqual(loaded_dict["correct_answer"], "B")

    def test_question_enable_disable(self):
        """Test enabling and disabling questions."""
        self.assertTrue(self.mcq_question.is_enabled)
        
        self.mcq_question.is_enabled = False
        self.assertFalse(self.mcq_question.is_enabled)
        
        self.mcq_question.is_enabled = True
        self.assertTrue(self.mcq_question.is_enabled)

    def test_question_difficulty_levels(self):
        """Test question difficulty level assignment."""
        self.mcq_question.difficulty_level = 3
        self.assertEqual(self.mcq_question.difficulty_level, 3)
        
        # Test valid range
        for level in [1, 2, 3, 4, 5]:
            self.mcq_question.difficulty_level = level
            self.assertEqual(self.mcq_question.difficulty_level, level)

    def test_question_tags(self):
        """Test question tagging functionality."""
        self.mcq_question.tags = ["math", "basic", "arithmetic"]
        self.assertEqual(len(self.mcq_question.tags), 3)
        self.assertIn("math", self.mcq_question.tags)
        self.assertIn("basic", self.mcq_question.tags)

    def test_question_explanation(self):
        """Test question explanation field."""
        explanation = "This tests basic addition skills."
        self.mcq_question.explanation = explanation
        self.assertEqual(self.mcq_question.explanation, explanation)


class TestQuestionTypes(unittest.TestCase):
    """Test cases for Question type enums."""

    def test_question_type_enum(self):
        """Test QuestionType enum values."""
        self.assertEqual(QuestionType.MCQ.value, "mcq")
        self.assertEqual(QuestionType.FREEFORM.value, "freeform")

    def test_question_source_enum(self):
        """Test QuestionSource enum values."""
        self.assertEqual(QuestionSource.LLM.value, "llm")
        self.assertEqual(QuestionSource.MANUAL.value, "manual")


if __name__ == "__main__":
    unittest.main()
