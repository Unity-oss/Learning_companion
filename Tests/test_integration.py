"""
Integration tests for the AI-Powered Learning Companion.

Tests complete workflows including question generation, practice sessions,
test mode, and data persistence integration.
"""

import unittest
import tempfile
import shutil
import json
import os
from unittest.mock import Mock, patch, MagicMock

from main import AILearningCompanion
from quiz_manager import QuizManager
from file_manager import FileManager
from llm_client import MockLLMClient
from user_interface import UserInterface
from models import Question, QuestionType, QuestionSource


class TestAILearningCompanionIntegration(unittest.TestCase):
    """Integration tests for the complete AI Learning Companion system."""

    def setUp(self):
        """Set up integration test environment."""
        # Create temporary directory for test files
        self.temp_dir = tempfile.mkdtemp()
        self.questions_file = os.path.join(self.temp_dir, "questions.json")
        self.results_file = os.path.join(self.temp_dir, "test_results.txt")
        
        # Initialize components
        self.file_manager = FileManager(self.questions_file)
        self.llm_client = MockLLMClient()
        self.quiz_manager = QuizManager(
            file_manager=self.file_manager,
            llm_client=self.llm_client
        )
        
        # Create sample questions for testing
        self._setup_sample_questions()

    def tearDown(self):
        """Clean up test environment."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def _setup_sample_questions(self):
        """Create and save sample questions for testing."""
        questions = {}
        
        # Mathematics MCQ
        q1 = Question(
            question_type=QuestionType.MCQ,
            topic="Mathematics",
            question_text="What is the derivative of x²?",
            source=QuestionSource.MANUAL,
        )
        q1.options = ["A) x", "B) 2x", "C) x²", "D) 2"]
        q1.correct_answer = "B"
        q1.explanation = "Using power rule: d/dx(x²) = 2x"
        q1.difficulty_level = 3
        questions[q1.question_id] = q1
        
        # Science Freeform
        q2 = Question(
            question_type=QuestionType.FREEFORM,
            topic="Science",
            question_text="Explain the process of cellular respiration",
            source=QuestionSource.LLM,
        )
        q2.reference_answer = "Cellular respiration converts glucose to ATP energy"
        q2.key_points = ["glucose", "ATP", "mitochondria", "oxygen"]
        q2.difficulty_level = 4
        questions[q2.question_id] = q2
        
        # History MCQ
        q3 = Question(
            question_type=QuestionType.MCQ,
            topic="History",
            question_text="In what year did World War II end?",
            source=QuestionSource.MANUAL,
        )
        q3.options = ["A) 1944", "B) 1945", "C) 1946", "D) 1947"]
        q3.correct_answer = "B"
        q3.difficulty_level = 2
        questions[q3.question_id] = q3
        
        # Save to file
        self.file_manager.save_questions(questions)

    def test_complete_question_generation_workflow(self):
        """Test complete question generation workflow from start to finish."""
        # Mock LLM response for question generation
        mock_response = Mock()
        mock_response.success = True
        mock_response.content = json.dumps({
            "questions": [
                {
                    "id": "gen-1",
                    "question": "What is machine learning?",
                    "type": "freeform",
                    "reference_answer": "ML is AI that learns from data",
                    "explanation": "Machine learning explanation"
                },
                {
                    "id": "gen-2", 
                    "question": "Which algorithm is used for classification?",
                    "type": "mcq",
                    "options": ["A) Linear", "B) Decision Tree", "C) Clustering", "D) PCA"],
                    "correct_answer": "B",
                    "explanation": "Decision trees classify data"
                }
            ]
        })
        
        with patch.object(self.llm_client, 'generate_questions', return_value=mock_response):
            # Generate questions
            success, questions, error = self.quiz_manager.generate_questions(
                topic="Machine Learning",
                count=2,
                difficulty=3,
                focus_areas=["algorithms", "theory"]
            )
            
            # Verify generation success
            self.assertTrue(success)
            self.assertEqual(len(questions), 2)
            self.assertIsNone(error)
            
            # Verify questions were saved
            all_questions = self.quiz_manager.get_all_questions()
            self.assertEqual(len(all_questions), 5)  # 3 original + 2 generated
            
            # Verify generated questions have correct properties
            ml_questions = [q for q in questions if q.topic == "Machine Learning"]
            self.assertEqual(len(ml_questions), 2)

    def test_practice_session_workflow(self):
        """Test complete practice session workflow."""
        # Get practice questions
        practice_questions = self.quiz_manager.get_practice_questions(
            count=2,
            topic="Mathematics"
        )
        
        self.assertGreater(len(practice_questions), 0)
        
        # Simulate answering questions
        for question in practice_questions:
            if question.question_type == QuestionType.MCQ:
                # Answer MCQ correctly
                is_correct = self.quiz_manager.evaluate_mcq_answer(
                    question, 
                    question.correct_answer
                )
                self.assertTrue(is_correct)
                
                # Update statistics
                self.quiz_manager.update_question_statistics(
                    question.question_id, 
                    True, 
                    response_time=12.5
                )
            
            elif question.question_type == QuestionType.FREEFORM:
                # Mock LLM evaluation for freeform
                mock_eval_response = Mock()
                mock_eval_response.success = True
                mock_eval_response.content = json.dumps({
                    "score": 85,
                    "feedback": "Good understanding demonstrated",
                    "is_correct": True,
                    "key_points_covered": ["main concept", "details"]
                })
                
                with patch.object(self.llm_client, 'evaluate_answer', return_value=mock_eval_response):
                    result = self.quiz_manager.evaluate_freeform_answer(
                        question,
                        "Comprehensive answer about the topic"
                    )
                    
                    self.assertIsNotNone(result)
                    self.assertEqual(result["score"], 85)
                    
                    # Update statistics
                    self.quiz_manager.update_question_statistics(
                        question.question_id,
                        result["is_correct"],
                        response_time=45.0
                    )
        
        # Verify statistics were updated
        updated_questions = self.quiz_manager.get_all_questions()
        for question in practice_questions:
            updated_q = updated_questions[question.question_id]
            self.assertGreater(updated_q.statistics.total_attempts, 0)

    def test_test_mode_workflow(self):
        """Test complete test mode workflow."""
        # Get test questions
        test_questions = self.quiz_manager.get_test_questions(count=3)
        
        self.assertLessEqual(len(test_questions), 3)
        
        # Simulate test session
        test_results = []
        for i, question in enumerate(test_questions):
            # Simulate mixed correct/incorrect answers
            if question.question_type == QuestionType.MCQ:
                # Answer first question correctly, others incorrectly
                if i == 0:
                    user_answer = question.correct_answer
                    is_correct = True
                else:
                    # Choose wrong answer
                    wrong_options = [opt for opt in ["A", "B", "C", "D"] 
                                   if opt != question.correct_answer]
                    user_answer = wrong_options[0] if wrong_options else "A"
                    is_correct = False
                
                actual_correct = self.quiz_manager.evaluate_mcq_answer(
                    question, user_answer
                )
                self.assertEqual(actual_correct, is_correct)
                
            else:  # Freeform
                is_correct = i == 0  # First answer correct
                
                mock_eval_response = Mock()
                mock_eval_response.success = True
                mock_eval_response.content = json.dumps({
                    "score": 90 if is_correct else 30,
                    "is_correct": is_correct,
                    "feedback": "Good" if is_correct else "Needs improvement"
                })
                
                with patch.object(self.llm_client, 'evaluate_answer', return_value=mock_eval_response):
                    result = self.quiz_manager.evaluate_freeform_answer(
                        question, "Test answer"
                    )
                    is_correct = result["is_correct"]
            
            # Record result
            test_results.append({
                "question_id": question.question_id,
                "question_text": question.question_text,
                "topic": question.topic,
                "correct": is_correct,
                "user_answer": user_answer if question.question_type == QuestionType.MCQ else "Test answer"
            })
        
        # Calculate and save test score
        correct_count = sum(1 for result in test_results if result["correct"])
        score = (correct_count / len(test_results)) * 100 if test_results else 0
        
        # Test result saving
        with patch('builtins.open', create=True) as mock_open:
            mock_file = Mock()
            mock_open.return_value.__enter__.return_value = mock_file
            
            self.quiz_manager._save_test_results(test_results, score)
            
            # Verify file operations
            mock_open.assert_called_once()
            mock_file.write.assert_called()
        
        # Verify score calculation
        self.assertGreaterEqual(score, 0)
        self.assertLessEqual(score, 100)

    def test_statistics_and_analytics_workflow(self):
        """Test statistics and analytics functionality."""
        # Generate some test activity
        questions = list(self.quiz_manager.get_all_questions().values())
        
        # Simulate practice sessions with different success rates
        for i, question in enumerate(questions[:3]):
            # Different performance patterns
            correct_answers = [3, 7, 1][i]  # Varying success
            incorrect_answers = [2, 3, 9][i]
            
            question.statistics.correct_answers = correct_answers
            question.statistics.incorrect_answers = incorrect_answers
            question.statistics.times_shown_practice = correct_answers + incorrect_answers
        
        # Save updated statistics
        self.file_manager.save_questions({q.question_id: q for q in questions})
        
        # Test overall statistics
        stats = self.quiz_manager.get_statistics_overview()
        
        self.assertIn("total_questions", stats)
        self.assertIn("average_success_rate", stats)
        self.assertIn("type_breakdown", stats)
        self.assertIn("difficulty_distribution", stats)
        
        # Test topic performance
        topic_performance = self.quiz_manager.get_topic_performance()
        
        self.assertIn("Mathematics", topic_performance)
        self.assertIn("Science", topic_performance)
        
        # Verify performance calculations
        math_perf = topic_performance["Mathematics"]
        self.assertIn("success_rate", math_perf)
        self.assertIn("total_attempts", math_perf)
        self.assertGreaterEqual(math_perf["success_rate"], 0)

    def test_data_persistence_integrity(self):
        """Test data persistence and integrity across sessions."""
        original_questions = self.quiz_manager.get_all_questions()
        original_count = len(original_questions)
        
        # Modify some questions
        first_question = next(iter(original_questions.values()))
        first_question.statistics.correct_answers += 5
        first_question.explanation = "Updated explanation"
        
        # Add a new question
        new_question = Question(
            question_type=QuestionType.MCQ,
            topic="Computer Science",
            question_text="What does CPU stand for?",
            source=QuestionSource.MANUAL,
        )
        new_question.options = ["A) Central Processing Unit", "B) Computer Program Unit", 
                               "C) Control Processing Unit", "D) Central Program Unit"]
        new_question.correct_answer = "A"
        
        self.quiz_manager.add_question(new_question)
        
        # Simulate new session - reload from disk
        new_quiz_manager = QuizManager(
            file_manager=self.file_manager,
            llm_client=self.llm_client
        )
        
        # Verify persistence
        reloaded_questions = new_quiz_manager.get_all_questions()
        self.assertEqual(len(reloaded_questions), original_count + 1)
        
        # Verify modifications persisted
        reloaded_first = reloaded_questions[first_question.question_id]
        self.assertEqual(reloaded_first.explanation, "Updated explanation")
        self.assertEqual(
            reloaded_first.statistics.correct_answers,
            first_question.statistics.correct_answers
        )
        
        # Verify new question exists
        cs_questions = [q for q in reloaded_questions.values() 
                       if q.topic == "Computer Science"]
        self.assertEqual(len(cs_questions), 1)

    def test_error_handling_and_recovery(self):
        """Test system behavior under error conditions."""
        # Test LLM failure during question generation
        mock_failed_response = Mock()
        mock_failed_response.success = False
        mock_failed_response.error_message = "API rate limit exceeded"
        
        with patch.object(self.llm_client, 'generate_questions', return_value=mock_failed_response):
            success, questions, error = self.quiz_manager.generate_questions(
                topic="Failed Topic",
                count=5
            )
            
            self.assertFalse(success)
            self.assertEqual(len(questions), 0)
            self.assertIsNotNone(error)
        
        # Test file corruption handling
        corrupted_file = os.path.join(self.temp_dir, "corrupted.json")
        with open(corrupted_file, 'w') as f:
            f.write('{"invalid": json}')  # Invalid JSON
        
        corrupted_file_manager = FileManager(corrupted_file)
        corrupted_quiz_manager = QuizManager(
            file_manager=corrupted_file_manager,
            llm_client=self.llm_client
        )
        
        # Should handle gracefully
        questions = corrupted_quiz_manager.get_all_questions()
        self.assertEqual(len(questions), 0)  # Empty due to corruption
        
        # Test recovery by saving new data
        recovery_question = Question(
            question_type=QuestionType.MCQ,
            topic="Recovery Test",
            question_text="Recovery question?",
            source=QuestionSource.MANUAL,
        )
        
        success = corrupted_quiz_manager.add_question(recovery_question)
        self.assertTrue(success)  # Should recover and save successfully

    def test_concurrent_access_simulation(self):
        """Test behavior with simulated concurrent access."""
        # Simulate multiple operations happening in sequence
        # (Real concurrent testing would require threading)
        
        # Operation 1: Add question
        q1 = Question(
            question_type=QuestionType.MCQ,
            topic="Concurrent Test 1",
            question_text="Test question 1?",
            source=QuestionSource.MANUAL,
        )
        success1 = self.quiz_manager.add_question(q1)
        self.assertTrue(success1)
        
        # Operation 2: Update statistics
        existing_q_id = next(iter(self.quiz_manager.get_all_questions().keys()))
        success2 = self.quiz_manager.update_question_statistics(
            existing_q_id, True, 10.0
        )
        self.assertTrue(success2)
        
        # Operation 3: Add another question
        q2 = Question(
            question_type=QuestionType.FREEFORM,
            topic="Concurrent Test 2",
            question_text="Test question 2?",
            source=QuestionSource.LLM,
        )
        success3 = self.quiz_manager.add_question(q2)
        self.assertTrue(success3)
        
        # Verify all operations succeeded and data is consistent
        final_questions = self.quiz_manager.get_all_questions()
        self.assertGreaterEqual(len(final_questions), 5)  # Original 3 + 2 new
        
        # Verify specific questions exist
        concurrent_questions = [q for q in final_questions.values() 
                               if q.topic.startswith("Concurrent Test")]
        self.assertEqual(len(concurrent_questions), 2)

    def test_performance_with_large_dataset(self):
        """Test system performance with larger dataset."""
        # Create larger dataset
        large_questions = {}
        
        for i in range(50):
            question = Question(
                question_type=QuestionType.MCQ if i % 2 == 0 else QuestionType.FREEFORM,
                topic=f"Topic {i % 10}",  # 10 different topics
                question_text=f"Question {i}?",
                source=QuestionSource.LLM,
            )
            
            if question.question_type == QuestionType.MCQ:
                question.options = [f"{chr(65+j)}) Option {j}" for j in range(4)]
                question.correct_answer = "B"
            else:
                question.reference_answer = f"Answer to question {i}"
            
            question.difficulty_level = (i % 5) + 1
            large_questions[question.question_id] = question
        
        # Save large dataset
        success = self.file_manager.save_questions(large_questions)
        self.assertTrue(success)
        
        # Create new quiz manager with large dataset
        large_quiz_manager = QuizManager(
            file_manager=self.file_manager,
            llm_client=self.llm_client
        )
        
        # Test operations with large dataset
        all_questions = large_quiz_manager.get_all_questions()
        self.assertEqual(len(all_questions), 50)
        
        # Test filtering operations
        topic_0_questions = large_quiz_manager.get_questions_by_topic("Topic 0")
        self.assertEqual(len(topic_0_questions), 5)  # 50 questions / 10 topics
        
        # Test practice question selection
        practice_questions = large_quiz_manager.get_practice_questions(count=10)
        self.assertLessEqual(len(practice_questions), 10)
        
        # Test statistics calculation
        stats = large_quiz_manager.get_statistics_overview()
        self.assertEqual(stats["total_questions"], 50)


if __name__ == "__main__":
    unittest.main()