"""
Unit tests for the quiz_manager module.

Tests the QuizManager class including question generation, evaluation logic,
statistics calculation, practice mode, and test mode functionality.
"""

import unittest
import tempfile
import shutil
from datetime import datetime, timedelta
from unittest.mock import Mock, patch, MagicMock

from quiz_manager import QuizManager
from models import Question, QuestionType, QuestionSource, QuestionStatistics
from file_manager import FileManager


class TestQuizManager(unittest.TestCase):
    """Test cases for QuizManager class."""

    def setUp(self):
        """Set up test fixtures."""
        # Create temporary directory for test files
        self.temp_dir = tempfile.mkdtemp()
        self.test_file = f"{self.temp_dir}/test_questions.json"
        
        # Mock file manager
        self.mock_file_manager = Mock(spec=FileManager)
        
        # Mock LLM client
        self.mock_llm_client = Mock()
        
        # Create quiz manager with mocked dependencies
        self.quiz_manager = QuizManager(
            file_manager=self.mock_file_manager,
            llm_client=self.mock_llm_client
        )
        
        # Create sample questions for testing
        self.sample_questions = self._create_sample_questions()
        
        # Setup default mock returns
        self.mock_file_manager.load_questions.return_value = self.sample_questions

    def tearDown(self):
        """Clean up temporary files."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def _create_sample_questions(self):
        """Create sample questions for testing."""
        questions = {}
        
        # MCQ question 1
        q1 = Question(
            question_type=QuestionType.MCQ,
            topic="Mathematics",
            question_text="What is 2 + 2?",
            source=QuestionSource.MANUAL,
        )
        q1.options = ["A) 3", "B) 4", "C) 5", "D) 6"]
        q1.correct_answer = "B"
        q1.difficulty_level = 1
        q1.statistics.correct_answers = 8
        q1.statistics.incorrect_answers = 2
        questions[q1.question_id] = q1
        
        # MCQ question 2  
        q2 = Question(
            question_type=QuestionType.MCQ,
            topic="Science",
            question_text="What is H2O?",
            source=QuestionSource.LLM,
        )
        q2.options = ["A) Hydrogen", "B) Water", "C) Oxygen", "D) Helium"]
        q2.correct_answer = "B"
        q2.difficulty_level = 2
        q2.statistics.correct_answers = 5
        q2.statistics.incorrect_answers = 5
        questions[q2.question_id] = q2
        
        # Freeform question
        q3 = Question(
            question_type=QuestionType.FREEFORM,
            topic="History",
            question_text="Explain the causes of World War I",
            source=QuestionSource.LLM,
        )
        q3.reference_answer = "Complex web of alliances, imperialism, and nationalism"
        q3.key_points = ["alliances", "imperialism", "assassination", "nationalism"]
        q3.difficulty_level = 4
        q3.statistics.correct_answers = 3
        q3.statistics.incorrect_answers = 7
        questions[q3.question_id] = q3
        
        return questions

    def test_initialization(self):
        """Test QuizManager initialization."""
        self.assertEqual(self.quiz_manager.file_manager, self.mock_file_manager)
        self.assertEqual(self.quiz_manager.llm_client, self.mock_llm_client)

    def test_load_questions(self):
        """Test loading questions from file manager."""
        questions = self.quiz_manager.get_all_questions()
        
        self.mock_file_manager.load_questions.assert_called_once()
        self.assertEqual(len(questions), 3)

    def test_get_all_questions_enabled_only(self):
        """Test getting only enabled questions."""
        # Disable one question
        q_id = next(iter(self.sample_questions.keys()))
        self.sample_questions[q_id].is_enabled = False
        
        questions = self.quiz_manager.get_all_questions(enabled_only=True)
        
        self.assertEqual(len(questions), 2)  # Only enabled questions

    def test_get_question_by_id(self):
        """Test retrieving specific question by ID."""
        q_id = next(iter(self.sample_questions.keys()))
        
        question = self.quiz_manager.get_question_by_id(q_id)
        
        self.assertIsNotNone(question)
        self.assertEqual(question.question_id, q_id)

    def test_get_question_by_id_not_found(self):
        """Test retrieving non-existent question."""
        question = self.quiz_manager.get_question_by_id("nonexistent-id")
        
        self.assertIsNone(question)

    def test_add_question(self):
        """Test adding a new question."""
        new_question = Question(
            question_type=QuestionType.MCQ,
            topic="Geography",
            question_text="What is the capital of France?",
            source=QuestionSource.MANUAL,
        )
        new_question.options = ["A) London", "B) Paris", "C) Rome", "D) Madrid"]
        new_question.correct_answer = "B"
        
        self.mock_file_manager.save_questions.return_value = True
        
        success = self.quiz_manager.add_question(new_question)
        
        self.assertTrue(success)
        self.mock_file_manager.save_questions.assert_called_once()

    def test_update_question(self):
        """Test updating an existing question."""
        q_id = next(iter(self.sample_questions.keys()))
        
        self.mock_file_manager.save_questions.return_value = True
        
        success = self.quiz_manager.update_question(
            q_id,
            question_text="Updated question text",
            difficulty_level=3
        )
        
        self.assertTrue(success)
        self.mock_file_manager.save_questions.assert_called_once()

    def test_update_nonexistent_question(self):
        """Test updating non-existent question."""
        success = self.quiz_manager.update_question(
            "nonexistent-id",
            question_text="Updated text"
        )
        
        self.assertFalse(success)

    def test_delete_question(self):
        """Test deleting a question."""
        q_id = next(iter(self.sample_questions.keys()))
        
        self.mock_file_manager.save_questions.return_value = True
        
        success = self.quiz_manager.delete_question(q_id)
        
        self.assertTrue(success)
        self.mock_file_manager.save_questions.assert_called_once()

    def test_enable_disable_question(self):
        """Test enabling and disabling questions."""
        q_id = next(iter(self.sample_questions.keys()))
        
        self.mock_file_manager.save_questions.return_value = True
        
        # Disable question
        success = self.quiz_manager.set_question_enabled(q_id, False)
        self.assertTrue(success)
        
        # Enable question
        success = self.quiz_manager.set_question_enabled(q_id, True)
        self.assertTrue(success)

    def test_get_practice_questions_weighted_selection(self):
        """Test weighted question selection for practice mode."""
        # Mock random.choices to return predictable results
        with patch('quiz_manager.random.choices') as mock_choices:
            mock_choices.return_value = [list(self.sample_questions.values())[0]]
            
            questions = self.quiz_manager.get_practice_questions(count=1)
            
            self.assertEqual(len(questions), 1)
            mock_choices.assert_called_once()

    def test_get_practice_questions_difficulty_filter(self):
        """Test filtering practice questions by difficulty."""
        questions = self.quiz_manager.get_practice_questions(
            count=5,
            difficulty=1
        )
        
        # Should only return questions with difficulty level 1
        for question in questions:
            self.assertEqual(question.difficulty_level, 1)

    def test_get_practice_questions_topic_filter(self):
        """Test filtering practice questions by topic."""
        questions = self.quiz_manager.get_practice_questions(
            count=5,
            topic="Mathematics"
        )
        
        # Should only return Mathematics questions
        for question in questions:
            self.assertEqual(question.topic, "Mathematics")

    def test_evaluate_mcq_answer_correct(self):
        """Test MCQ answer evaluation - correct answer."""
        mcq_question = next(q for q in self.sample_questions.values() 
                           if q.question_type == QuestionType.MCQ)
        
        is_correct = self.quiz_manager.evaluate_mcq_answer(
            mcq_question,
            mcq_question.correct_answer
        )
        
        self.assertTrue(is_correct)

    def test_evaluate_mcq_answer_incorrect(self):
        """Test MCQ answer evaluation - incorrect answer."""
        mcq_question = next(q for q in self.sample_questions.values() 
                           if q.question_type == QuestionType.MCQ)
        
        wrong_answer = "A" if mcq_question.correct_answer != "A" else "C"
        
        is_correct = self.quiz_manager.evaluate_mcq_answer(
            mcq_question,
            wrong_answer
        )
        
        self.assertFalse(is_correct)

    def test_evaluate_mcq_answer_case_insensitive(self):
        """Test MCQ answer evaluation is case insensitive."""
        mcq_question = next(q for q in self.sample_questions.values() 
                           if q.question_type == QuestionType.MCQ)
        
        # Test lowercase answer
        is_correct = self.quiz_manager.evaluate_mcq_answer(
            mcq_question,
            mcq_question.correct_answer.lower()
        )
        
        self.assertTrue(is_correct)

    def test_evaluate_mcq_answer_with_parentheses(self):
        """Test MCQ answer evaluation with parentheses format."""
        mcq_question = next(q for q in self.sample_questions.values() 
                           if q.question_type == QuestionType.MCQ)
        
        # Test answer with parentheses
        answer_with_paren = mcq_question.correct_answer + ")"
        
        is_correct = self.quiz_manager.evaluate_mcq_answer(
            mcq_question,
            answer_with_paren
        )
        
        self.assertTrue(is_correct)

    def test_evaluate_freeform_answer_with_llm(self):
        """Test freeform answer evaluation using LLM."""
        freeform_question = next(q for q in self.sample_questions.values() 
                                if q.question_type == QuestionType.FREEFORM)
        
        # Mock LLM response
        mock_response = Mock()
        mock_response.success = True
        mock_response.content = '{"score": 85, "feedback": "Good answer", "is_correct": true}'
        self.mock_llm_client.evaluate_answer.return_value = mock_response
        
        result = self.quiz_manager.evaluate_freeform_answer(
            freeform_question,
            "A comprehensive answer about the complex causes"
        )
        
        self.assertIsNotNone(result)
        self.assertEqual(result["score"], 85)
        self.assertTrue(result["is_correct"])

    def test_update_question_statistics(self):
        """Test updating question statistics after answering."""
        q_id = next(iter(self.sample_questions.keys()))
        question = self.sample_questions[q_id]
        
        original_correct = question.statistics.correct_answers
        
        self.mock_file_manager.save_questions.return_value = True
        
        # Update statistics for correct answer
        self.quiz_manager.update_question_statistics(q_id, True, 15.5)
        
        # Verify statistics were updated
        self.assertEqual(
            question.statistics.correct_answers,
            original_correct + 1
        )
        self.assertIsNotNone(question.statistics.last_shown)

    def test_get_questions_by_topic(self):
        """Test retrieving questions filtered by topic."""
        math_questions = self.quiz_manager.get_questions_by_topic("Mathematics")
        
        self.assertGreater(len(math_questions), 0)
        for question in math_questions:
            self.assertEqual(question.topic, "Mathematics")

    def test_get_questions_by_difficulty(self):
        """Test retrieving questions filtered by difficulty."""
        easy_questions = self.quiz_manager.filter_by_difficulty(1)
        
        self.assertGreater(len(easy_questions), 0)
        for question in easy_questions:
            self.assertEqual(question.difficulty_level, 1)

    def test_get_statistics_overview(self):
        """Test getting overall statistics."""
        stats = self.quiz_manager.get_statistics_overview()
        
        self.assertIn("total_questions", stats)
        self.assertIn("enabled_questions", stats)
        self.assertIn("average_success_rate", stats)
        self.assertIn("type_breakdown", stats)
        self.assertIn("difficulty_distribution", stats)
        
        self.assertEqual(stats["total_questions"], 3)

    def test_get_topic_performance(self):
        """Test getting performance statistics by topic."""
        performance = self.quiz_manager.get_topic_performance()
        
        self.assertIsInstance(performance, dict)
        self.assertIn("Mathematics", performance)
        
        math_perf = performance["Mathematics"]
        self.assertIn("success_rate", math_perf)
        self.assertIn("total_attempts", math_perf)

    def test_search_questions(self):
        """Test searching questions by text."""
        results = self.quiz_manager.search_questions("water")
        
        # Should find the H2O question
        self.assertGreater(len(results), 0)

    def test_search_questions_multiple_fields(self):
        """Test searching across multiple fields."""
        results = self.quiz_manager.search_questions(
            "mathematics",
            search_fields=["topic", "question_text"]
        )
        
        self.assertGreater(len(results), 0)

    @patch('quiz_manager.datetime')
    def test_get_recent_performance(self, mock_datetime):
        """Test getting recent performance statistics."""
        # Mock current time
        mock_datetime.now.return_value = datetime(2025, 1, 15)
        
        # Set some questions to have recent activity
        for question in self.sample_questions.values():
            question.statistics.last_shown = datetime(2025, 1, 10)
        
        performance = self.quiz_manager.get_recent_performance(days=7)
        
        self.assertIsInstance(performance, dict)

    def test_generate_questions_success(self):
        """Test successful question generation via LLM."""
        mock_response = Mock()
        mock_response.success = True
        mock_response.content = """
        {
            "questions": [
                {
                    "id": "gen-1",
                    "question": "What is Python?",
                    "type": "mcq",
                    "options": ["A) Snake", "B) Language", "C) Food", "D) Tool"],
                    "correct_answer": "B",
                    "explanation": "Python is a programming language"
                }
            ]
        }
        """
        self.mock_llm_client.generate_questions.return_value = mock_response
        self.mock_file_manager.save_questions.return_value = True
        
        success, questions, error = self.quiz_manager.generate_questions(
            topic="Programming",
            count=1,
            difficulty=2
        )
        
        self.assertTrue(success)
        self.assertEqual(len(questions), 1)
        self.assertIsNone(error)

    def test_generate_questions_llm_failure(self):
        """Test question generation when LLM fails."""
        mock_response = Mock()
        mock_response.success = False
        mock_response.error_message = "API rate limit exceeded"
        self.mock_llm_client.generate_questions.return_value = mock_response
        
        success, questions, error = self.quiz_manager.generate_questions(
            topic="Programming",
            count=1
        )
        
        self.assertFalse(success)
        self.assertEqual(len(questions), 0)
        self.assertIsNotNone(error)

    def test_conduct_test_mode(self):
        """Test conducting a test with random questions."""
        test_questions = self.quiz_manager.get_test_questions(count=2)
        
        self.assertLessEqual(len(test_questions), 2)
        
        # Test questions should be unique
        question_ids = [q.question_id for q in test_questions]
        self.assertEqual(len(question_ids), len(set(question_ids)))

    def test_calculate_test_score(self):
        """Test test score calculation."""
        # Simulate test results
        test_results = [
            {"question_id": "q1", "correct": True},
            {"question_id": "q2", "correct": False},
            {"question_id": "q3", "correct": True},
        ]
        
        score = self.quiz_manager._calculate_test_score(test_results)
        
        self.assertEqual(score, 66.67)  # 2/3 = 66.67%

    def test_save_test_results(self):
        """Test saving test results to file."""
        test_results = [
            {"question_id": "q1", "correct": True, "topic": "Math"},
            {"question_id": "q2", "correct": False, "topic": "Science"},
        ]
        
        score = 50.0
        
        with patch('builtins.open', create=True) as mock_open:
            mock_file = Mock()
            mock_open.return_value.__enter__.return_value = mock_file
            
            self.quiz_manager._save_test_results(test_results, score)
            
            mock_open.assert_called_once()
            mock_file.write.assert_called()

    def test_question_validation_mcq(self):
        """Test MCQ question validation."""
        mcq_question = Question(
            question_type=QuestionType.MCQ,
            topic="Test",
            question_text="Test question?",
            source=QuestionSource.MANUAL,
        )
        
        # Missing required fields should fail validation
        self.assertRaises(ValueError, self.quiz_manager._validate_question, mcq_question)
        
        # Complete MCQ should pass
        mcq_question.options = ["A) 1", "B) 2", "C) 3", "D) 4"]
        mcq_question.correct_answer = "B"
        
        # Should not raise exception
        self.quiz_manager._validate_question(mcq_question)

    def test_question_validation_freeform(self):
        """Test freeform question validation."""
        freeform_question = Question(
            question_type=QuestionType.FREEFORM,
            topic="Test",
            question_text="Explain something",
            source=QuestionSource.LLM,
        )
        
        # Freeform with just question text should be valid
        self.quiz_manager._validate_question(freeform_question)


if __name__ == "__main__":
    unittest.main()
