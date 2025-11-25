"""
Unit tests for the file_manager module.

Tests the FileManager class including JSON persistence, backup functionality,
data validation, and error handling.
"""

import unittest
import json
import tempfile
import shutil
import os
from pathlib import Path
from datetime import datetime
from typing import Dict
from unittest.mock import Mock, patch, mock_open

from file_manager import FileManager
from models import Question, QuestionType, QuestionSource, QuestionStatistics


class TestFileManager(unittest.TestCase):
    """Test cases for FileManager class."""

    def setUp(self):
        """Set up test fixtures with temporary directory."""
        self.temp_dir = tempfile.mkdtemp()
        self.test_file = os.path.join(self.temp_dir, "test_questions.json")
        self.backup_dir = os.path.join(self.temp_dir, "backups")

        self.file_manager = FileManager(data_directory=self.temp_dir)        # Create sample questions for testing
        self.sample_questions = self._create_sample_questions()

    def tearDown(self):
        """Clean up temporary files."""
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def _create_sample_questions(self) -> Dict[str, Question]:
        """Create sample questions for testing."""
        q1 = Question(
            question_type=QuestionType.MCQ,
            topic="Mathematics",
            question_text="What is 2 + 2?",
            source=QuestionSource.MANUAL,
            options=["A) 3", "B) 4", "C) 5", "D) 6"],
            correct_answer="B",
            explanation="Basic addition",
            difficulty_level=1
        )
        
        q2 = Question(
            question_type=QuestionType.FREEFORM,
            topic="Science",
            question_text="Explain photosynthesis",
            source=QuestionSource.LLM,
            reference_answer="Process converting sunlight to energy",
            key_points=["sunlight", "chlorophyll", "glucose"],
            difficulty_level=3
        )
        
        return {"q1": q1, "q2": q2}

    def test_initialization(self):
        """Test FileManager initialization."""
        self.assertEqual(str(self.file_manager.data_dir), self.temp_dir)
        self.assertTrue(self.file_manager.backup_dir.exists())
        self.assertEqual(str(self.file_manager.backup_dir), str(self.file_manager.data_dir / "backups"))

    def test_save_questions_new_file(self):
        """Test saving questions to a new file."""
        success = self.file_manager.save_questions(self.sample_questions)
        
        self.assertTrue(success)
        self.assertTrue(self.file_manager.questions_file.exists())
        
        # Verify file content
        with open(self.file_manager.questions_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        self.assertIn("questions", data)
        self.assertIn("metadata", data)
        self.assertEqual(len(data["questions"]), 2)

    def test_save_questions_existing_file(self):
        """Test saving questions to an existing file (creates backup)."""
        # First save
        self.file_manager.save_questions(self.sample_questions)
        
        # Modify questions and save again
        q3 = Question(
            question_type=QuestionType.MCQ,
            topic="History",
            question_text="When was Python created?",
            source=QuestionSource.MANUAL,
            options=["A) 1989", "B) 1991", "C) 1995", "D) 2000"],
            correct_answer="B",
            difficulty_level=2
        )
        updated_questions = {**self.sample_questions, "q3": q3}
        
        success = self.file_manager.save_questions(updated_questions)
        
        self.assertTrue(success)
        
        # Check backup was created
        backup_files = os.listdir(self.backup_dir)
        backup_files = [f for f in backup_files if f.startswith("questions_backup_")]
        self.assertGreater(len(backup_files), 0)

    def test_load_questions_existing_file(self):
        """Test loading questions from existing file."""
        # First save some questions
        self.file_manager.save_questions(self.sample_questions)
        
        # Load them back
        loaded_questions = self.file_manager.load_questions()
        
        self.assertIsNotNone(loaded_questions)
        self.assertEqual(len(loaded_questions), 2)
        
        # Verify question details
        q1_id = next(iter(self.sample_questions.keys()))
        original_q1 = self.sample_questions[q1_id]
        loaded_q1 = loaded_questions[original_q1.question_id]
        
        self.assertEqual(loaded_q1.question_text, original_q1.question_text)
        self.assertEqual(loaded_q1.topic, original_q1.topic)
        self.assertEqual(loaded_q1.question_type, original_q1.question_type)

    def test_load_questions_nonexistent_file(self):
        """Test loading questions when file doesn't exist."""
        loaded_questions = self.file_manager.load_questions()
        
        self.assertEqual(loaded_questions, {})

    def test_load_questions_corrupted_file(self):
        """Test loading questions from corrupted JSON file."""
        # Create corrupted JSON file
        with open(self.test_file, 'w', encoding='utf-8') as f:
            f.write('{"invalid": json syntax}')
        
        loaded_questions = self.file_manager.load_questions()
        
        self.assertEqual(loaded_questions, {})

    def test_create_backup(self):
        """Test backup creation functionality."""
        # Create original file
        self.file_manager.save_questions(self.sample_questions)
        
        # Create backup explicitly
        backup_path = self.file_manager._create_backup()
        
        self.assertIsNotNone(backup_path)
        self.assertTrue(isinstance(backup_path, str))
        if isinstance(backup_path, str):
            self.assertTrue(os.path.exists(backup_path))
            # Verify backup content matches original
            with open(backup_path, 'r', encoding='utf-8') as f:
                backup_data = json.load(f)
            with open(self.file_manager.questions_file, 'r', encoding='utf-8') as f:
                original_data = json.load(f)
        
        self.assertEqual(backup_data["questions"], original_data["questions"])

    def test_backup_cleanup(self):
        """Test that old backups are cleaned up."""
        # Create multiple backups by saving multiple times
        for i in range(12):  # More than the default max_backups (10)
            self.file_manager.save_questions(self.sample_questions)
        
        backup_files = os.listdir(self.backup_dir)
        backup_files = [f for f in backup_files if f.startswith("test_questions_backup_")]
        
        # Should not exceed max_backups
        self.assertLessEqual(len(backup_files), 10)

    def test_validate_data_structure_valid(self):
        """Test data validation with valid structure."""
        valid_data = {
            "questions": {
                "q1": {
                    "question_id": "test-id-1",
                    "question_type": "mcq",
                    "topic": "Test",
                    "question_text": "Test question",
                    "source": "manual",
                    "is_enabled": True,
                    "difficulty_level": 3,
                    "created_at": datetime.now().isoformat(),
                    "modified_at": datetime.now().isoformat(),
                    "statistics": {
                        "times_shown_practice": 0,
                        "times_shown_test": 0,
                        "correct_answers": 0,
                        "incorrect_answers": 0,
                        "average_response_time": 0.0
                    }
                }
            },
            "metadata": {
                "version": "1.0",
                "last_modified": datetime.now().isoformat(),
                "total_questions": 1
            }
        }
        
        is_valid = self.file_manager._validate_data_structure(valid_data)
        self.assertTrue(is_valid)

    def test_validate_data_structure_invalid(self):
        """Test data validation with invalid structure."""
        invalid_data = {
            "questions": "not a dict",
            "metadata": {}
        }
        
        is_valid = self.file_manager._validate_data_structure(invalid_data)
        self.assertFalse(is_valid)

    def test_get_storage_statistics(self):
        """Test storage statistics functionality."""
        # Save some questions first
        self.file_manager.save_questions(self.sample_questions)
        
        stats = self.file_manager.get_storage_statistics()
        
        self.assertIn("file_size_bytes", stats)
        self.assertIn("total_questions", stats)
        self.assertIn("enabled_questions", stats)
        self.assertIn("backup_count", stats)
        self.assertIn("last_modified", stats)
        
        self.assertEqual(stats["total_questions"], 2)
        self.assertGreater(stats["file_size_bytes"], 0)

    @patch('builtins.open', side_effect=PermissionError("Permission denied"))
    def test_save_questions_permission_error(self, mock_open):
        """Test handling of permission errors during save."""
        success = self.file_manager.save_questions(self.sample_questions)
        
        self.assertFalse(success)

    @patch('builtins.open', side_effect=IOError("Disk full"))
    def test_save_questions_io_error(self, mock_open):
        """Test handling of IO errors during save."""
        success = self.file_manager.save_questions(self.sample_questions)
        
        self.assertFalse(success)

    def test_atomic_save_operation(self):
        """Test that save operation is atomic (uses temporary file)."""
        # Mock the Path.replace method to simulate a failure during atomic operation
        with patch('pathlib.Path.replace', side_effect=IOError("Interrupted")):
            success = self.file_manager.save_questions(self.sample_questions)
            
            self.assertFalse(success)

    def test_question_statistics_persistence(self):
        """Test that question statistics are properly saved and loaded."""
        # Modify statistics on sample questions
        q1_key = next(iter(self.sample_questions.keys()))
        q1 = self.sample_questions[q1_key]
        q1.statistics.correct_answers = 5
        q1.statistics.incorrect_answers = 2
        q1.statistics.times_shown_practice = 7
        q1.statistics.average_response_time = 15.5
        
        # Save and reload
        self.file_manager.save_questions(self.sample_questions)
        loaded_questions = self.file_manager.load_questions()
        
        loaded_q1 = loaded_questions[q1.question_id]
        self.assertEqual(loaded_q1.statistics.correct_answers, 5)
        self.assertEqual(loaded_q1.statistics.incorrect_answers, 2)
        self.assertEqual(loaded_q1.statistics.times_shown_practice, 7)
        self.assertEqual(loaded_q1.statistics.average_response_time, 15.5)

    def test_large_dataset_handling(self):
        """Test handling of larger datasets."""
        # Create a larger number of questions
        large_dataset = {}
        for i in range(100):
            q = Question(
                question_type=QuestionType.MCQ,
                topic=f"Topic {i}",
                question_text=f"Question {i}?",
                source=QuestionSource.LLM,
                options=[f"A) Option 1", f"B) Option 2", f"C) Option 3"],
                correct_answer="A",
                difficulty_level=1 + (i % 5)
            )
            large_dataset[f"q{i}"] = q
        
        # Test save and load
        success = self.file_manager.save_questions(large_dataset)
        self.assertTrue(success)
        
        loaded = self.file_manager.load_questions()
        self.assertEqual(len(loaded), 100)

    def test_unicode_handling(self):
        """Test handling of unicode characters in questions."""
        unicode_question = Question(
            question_type=QuestionType.FREEFORM,
            topic="Langues étrangères",
            question_text="Como se dice 'hello' en espanol?",
            source=QuestionSource.MANUAL,
            reference_answer="Hola",
            difficulty_level=2
        )
        unicode_question.reference_answer = "Hola!"
        
        unicode_questions = {"unicode_q": unicode_question}
        
        # Save and load
        success = self.file_manager.save_questions(unicode_questions)
        self.assertTrue(success)
        
        loaded = self.file_manager.load_questions()
        loaded_q = loaded[unicode_question.question_id]
        
        self.assertEqual(loaded_q.topic, "Langues étrangères")
        self.assertEqual(loaded_q.question_text, "Como se dice 'hello' en espanol?")
        self.assertEqual(loaded_q.reference_answer, "Hola!")


if __name__ == "__main__":
    unittest.main()
