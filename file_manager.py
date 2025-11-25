"""
File management and persistence for the AI-Powered Learning Companion.

This module handles all file I/O operations including saving and loading
questions, statistics, test results, and other persistent data.
"""

import json
import shutil
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple, Union
import csv

from models import Question, QuestionList
from config.logging_config import get_logger

logger = get_logger(__name__)


class FileManager:
    """
    Manages all file operations for the learning companion application.

    Handles loading and saving of questions, statistics, test results,
    and configuration data with proper error handling and backup functionality.
    """

    def __init__(self, data_directory: str = "data"):
        """
        Initialize FileManager with data directory.

        Args:
            data_directory: Directory to store all data files
        """
        self.data_dir = Path(data_directory)
        self.data_dir.mkdir(exist_ok=True)

        # Define file paths
        self.questions_file = self.data_dir / "questions.json"
        self.results_file = self.data_dir / "results.txt"
        self.config_file = self.data_dir / "config.json"
        self.backup_dir = self.data_dir / "backups"
        self.backup_dir.mkdir(exist_ok=True)

        logger.info(f"Initialized FileManager with data directory: {self.data_dir}")

    def save_questions(self, questions: Dict[str, Question]) -> bool:
        """
        Save questions to JSON file.

        Args:
            questions: Dictionary of Question objects (key: question_id, value: Question)

        Returns:
            True if successful, False otherwise
        """
        try:
            # Create backup of existing file if it exists
            if self.questions_file.exists():
                self._create_backup(self.questions_file)

            # Convert questions to dictionary format using question IDs as keys
            questions_data = {
                "metadata": {
                    "saved_at": datetime.now().isoformat(),
                    "version": "1.0",
                    "total_questions": len(questions),
                },
                "questions": {
                    question.question_id: question.to_dict() 
                    for question_id, question in questions.items()
                },
            }

            # Write to temporary file first, then rename (atomic operation)
            temp_file = self.questions_file.with_suffix(".tmp")
            with open(temp_file, "w", encoding="utf-8") as f:
                json.dump(questions_data, f, indent=2, ensure_ascii=False)

            # Atomic rename (use replace for cross-platform compatibility)
            temp_file.replace(self.questions_file)

            logger.info(
                f"Successfully saved {len(questions)} questions to {self.questions_file}"
            )
            return True

        except Exception as e:
            logger.error(f"Failed to save questions: {e}")
            # Clean up temporary file if it exists
            temp_file = self.questions_file.with_suffix(".tmp")
            if temp_file.exists():
                temp_file.unlink()
            return False

    def load_questions(self) -> Dict[str, Question]:
        """
        Load questions from JSON file.

        Returns:
            Dictionary of questions (key: question_id, value: Question)
        """
        try:
            if not self.questions_file.exists():
                logger.info("Questions file does not exist, returning empty dictionary")
                return {}

            with open(self.questions_file, "r", encoding="utf-8") as f:
                data = json.load(f)

            # Validate file structure
            if "questions" not in data:
                raise ValueError(
                    "Invalid questions file format: missing 'questions' key"
                )

            questions = {}
            # Handle both old list format and new dictionary format
            if isinstance(data["questions"], list):
                # Old format: list of questions
                for question_data in data["questions"]:
                    try:
                        question = Question.from_dict(question_data)
                        questions[question.question_id] = question
                    except Exception as e:
                        logger.warning(f"Skipping invalid question data: {e}")
                        continue
            else:
                # New format: dictionary of questions
                for question_id, question_data in data["questions"].items():
                    try:
                        question = Question.from_dict(question_data)
                        questions[question_id] = question
                    except Exception as e:
                        logger.warning(f"Skipping invalid question data for {question_id}: {e}")
                        continue

            logger.info(
                f"Successfully loaded {len(questions)} questions from {self.questions_file}"
            )
            return questions

        except json.JSONDecodeError as e:
            logger.error(f"Invalid JSON in questions file: {e}")
            return {}

        except Exception as e:
            logger.error(f"Failed to load questions: {e}")
            return {}

    def save_test_result(
        self, score: int, total_questions: int, test_date: Optional[datetime] = None
    ) -> bool:
        """
        Append test result to results file.

        Args:
            score: Number of correct answers
            total_questions: Total number of questions in test
            test_date: Date of test (defaults to now)

        Returns:
            True if successful, False otherwise
        """
        try:
            if test_date is None:
                test_date = datetime.now()

            percentage = (score / total_questions) * 100 if total_questions > 0 else 0
            result_line = (
                f"{test_date.isoformat()},{score},{total_questions},{percentage:.1f}%\n"
            )

            # Create header if file doesn't exist
            if not self.results_file.exists():
                with open(self.results_file, "w", encoding="utf-8") as f:
                    f.write("Date,Correct,Total,Percentage\n")

            # Append result
            with open(self.results_file, "a", encoding="utf-8") as f:
                f.write(result_line)

            logger.info(
                f"Saved test result: {score}/{total_questions} ({percentage:.1f}%)"
            )
            return True

        except Exception as e:
            logger.error(f"Failed to save test result: {e}")
            return False

    def load_test_results(self) -> Tuple[bool, List[Dict[str, Any]], Optional[str]]:
        """
        Load test results from file.

        Returns:
            Tuple of (success, results_list, error_message)
        """
        try:
            if not self.results_file.exists():
                logger.info("Results file does not exist, returning empty list")
                return True, [], None

            results = []
            with open(self.results_file, "r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                for row in reader:
                    try:
                        result = {
                            "date": datetime.fromisoformat(row["Date"]),
                            "correct": int(row["Correct"]),
                            "total": int(row["Total"]),
                            "percentage": float(row["Percentage"].rstrip("%")),
                        }
                        results.append(result)
                    except (ValueError, KeyError) as e:
                        logger.warning(f"Skipping invalid result row: {e}")
                        continue

            logger.info(f"Loaded {len(results)} test results")
            return True, results, None

        except Exception as e:
            error_msg = f"Failed to load test results: {e}"
            logger.error(error_msg)
            return False, [], error_msg

    def save_config(self, config_data: Dict[str, Any]) -> bool:
        """
        Save configuration data to JSON file.

        Args:
            config_data: Configuration dictionary to save

        Returns:
            True if successful, False otherwise
        """
        try:
            # Add metadata
            config_with_metadata = {
                "metadata": {"saved_at": datetime.now().isoformat(), "version": "1.0"},
                "config": config_data,
            }

            with open(self.config_file, "w", encoding="utf-8") as f:
                json.dump(config_with_metadata, f, indent=2)

            logger.info("Configuration saved successfully")
            return True

        except Exception as e:
            logger.error(f"Failed to save configuration: {e}")
            return False

    def load_config(self) -> Tuple[bool, Dict[str, Any], Optional[str]]:
        """
        Load configuration data from JSON file.

        Returns:
            Tuple of (success, config_dict, error_message)
        """
        try:
            if not self.config_file.exists():
                logger.info("Config file does not exist, returning default config")
                default_config = self._get_default_config()
                return True, default_config, None

            with open(self.config_file, "r", encoding="utf-8") as f:
                data = json.load(f)

            config = data.get("config", {})

            # Merge with defaults to ensure all required keys exist
            default_config = self._get_default_config()
            default_config.update(config)

            logger.info("Configuration loaded successfully")
            return True, default_config, None

        except Exception as e:
            error_msg = f"Failed to load configuration: {e}"
            logger.error(error_msg)
            # Return default config on error
            default_config = self._get_default_config()
            return False, default_config, error_msg

    def _get_default_config(self) -> Dict[str, Any]:
        """
        Get default configuration settings.

        Returns:
            Dictionary with default configuration
        """
        return {
            "llm_provider": "openai",
            "llm_model": "gpt-4o-mini",
            "max_questions_per_generation": 5,
            "default_difficulty": 3,
            "practice_mode_max_questions": 20,
            "test_mode_max_questions": 10,
            "auto_save": True,
            "backup_retention_days": 30,
        }

    def _create_backup(self, file_path: Optional[Path] = None) -> Union[bool, str, None]:
        """
        Create a timestamped backup of a file.

        Args:
            file_path: Path to file to backup. If None, backs up questions file.

        Returns:
            If file_path provided: True if backup successful, False otherwise
            If no file_path: Backup file path if successful, None otherwise
        """
        try:
            # Default to questions file if no path provided (for test compatibility)
            if file_path is None:
                file_path = self.questions_file
                return_path = True
            else:
                return_path = False
                
            if not file_path.exists():
                if return_path:
                    return None
                return False
                
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_name = f"{file_path.stem}_backup_{timestamp}{file_path.suffix}"
            backup_path = self.backup_dir / backup_name

            shutil.copy2(file_path, backup_path)
            logger.debug(f"Created backup: {backup_path}")

            # Clean old backups
            self._cleanup_old_backups()

            if return_path:
                return str(backup_path)
            return True

        except Exception as e:
            logger.warning(f"Failed to create backup for {file_path}: {e}")
            if return_path:
                return None
            return False

    def _cleanup_old_backups(self, retention_days: int = 30) -> None:
        """
        Remove backup files older than retention period.

        Args:
            retention_days: Number of days to keep backups
        """
        try:
            cutoff_time = datetime.now().timestamp() - (retention_days * 24 * 3600)

            for backup_file in self.backup_dir.glob("*"):
                if backup_file.stat().st_mtime < cutoff_time:
                    backup_file.unlink()
                    logger.debug(f"Deleted old backup: {backup_file}")

        except Exception as e:
            logger.warning(f"Failed to cleanup old backups: {e}")

    def export_questions(
        self, questions: QuestionList, export_path: str, format_type: str = "json"
    ) -> bool:
        """
        Export questions to specified format and location.

        Args:
            questions: List of questions to export
            export_path: Path to export file
            format_type: Export format ("json" or "csv")

        Returns:
            True if successful, False otherwise
        """
        try:
            export_file = Path(export_path)
            export_file.parent.mkdir(parents=True, exist_ok=True)

            if format_type.lower() == "json":
                return self._export_questions_json(questions, export_file)
            elif format_type.lower() == "csv":
                return self._export_questions_csv(questions, export_file)
            else:
                logger.error(f"Unsupported export format: {format_type}")
                return False

        except Exception as e:
            logger.error(f"Failed to export questions: {e}")
            return False

    def _export_questions_json(self, questions: QuestionList, file_path: Path) -> bool:
        """Export questions to JSON format."""
        try:
            export_data = {
                "export_metadata": {
                    "exported_at": datetime.now().isoformat(),
                    "total_questions": len(questions),
                    "format_version": "1.0",
                },
                "questions": [question.to_dict() for question in questions],
            }

            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(export_data, f, indent=2, ensure_ascii=False)

            logger.info(f"Exported {len(questions)} questions to {file_path}")
            return True

        except Exception as e:
            logger.error(f"Failed to export questions to JSON: {e}")
            return False

    def _export_questions_csv(self, questions: QuestionList, file_path: Path) -> bool:
        """Export questions to CSV format."""
        try:
            with open(file_path, "w", newline="", encoding="utf-8") as f:
                writer = csv.writer(f)

                # Write header
                header = [
                    "ID",
                    "Type",
                    "Topic",
                    "Question",
                    "Options",
                    "Correct Answer",
                    "Reference Answer",
                    "Explanation",
                    "Success Rate",
                    "Total Attempts",
                    "Enabled",
                    "Created",
                    "Modified",
                ]
                writer.writerow(header)

                # Write questions
                for question in questions:
                    options_str = (
                        "; ".join(question.options) if question.options else ""
                    )

                    row = [
                        question.question_id,
                        question.question_type.value,
                        question.topic,
                        question.question_text,
                        options_str,
                        question.correct_answer or "",
                        question.reference_answer or "",
                        question.explanation,
                        f"{question.statistics.success_rate:.1f}%",
                        question.statistics.total_attempts,
                        "Yes" if question.is_enabled else "No",
                        question.created_at.isoformat(),
                        question.modified_at.isoformat(),
                    ]
                    writer.writerow(row)

            logger.info(f"Exported {len(questions)} questions to {file_path}")
            return True

        except Exception as e:
            logger.error(f"Failed to export questions to CSV: {e}")
            return False

    def get_data_summary(self) -> Dict[str, Any]:
        """
        Get summary of data files and their status.

        Returns:
            Dictionary with file information and statistics
        """
        summary: Dict[str, Any] = {
            "data_directory": str(self.data_dir),
            "files": {},
            "backups_count": 0,
            "total_size_bytes": 0,
        }

        # Check main files
        files_to_check = [
            ("questions", self.questions_file),
            ("results", self.results_file),
            ("config", self.config_file),
        ]

        for name, file_path in files_to_check:
            if file_path.exists():
                stat = file_path.stat()
                summary["files"][name] = {
                    "exists": True,
                    "size_bytes": stat.st_size,
                    "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                }
                summary["total_size_bytes"] += stat.st_size
            else:
                summary["files"][name] = {"exists": False}

        # Count backups
        if self.backup_dir.exists():
            summary["backups_count"] = len(list(self.backup_dir.glob("*")))

        return summary

    def cleanup_old_backups(self, keep_count: int = 10) -> int:
        """
        Clean up old backup files, keeping only the most recent ones.

        Args:
            keep_count: Number of backups to keep

        Returns:
            Number of files deleted
        """
        try:
            if not self.backup_dir.exists():
                return 0

            # Get all backup files sorted by modification time (newest first)
            backup_files = sorted(
                self.backup_dir.glob("*"), key=lambda p: p.stat().st_mtime, reverse=True
            )

            # Delete old backups
            deleted_count = 0
            for backup_file in backup_files[keep_count:]:
                try:
                    backup_file.unlink()
                    deleted_count += 1
                    logger.debug(f"Deleted old backup: {backup_file}")
                except Exception as e:
                    logger.warning(f"Failed to delete backup {backup_file}: {e}")

            if deleted_count > 0:
                logger.info(
                    f"Cleaned up {deleted_count} old backups, kept {min(len(backup_files), keep_count)}"
                )

            return deleted_count

        except Exception as e:
            logger.error(f"Failed to cleanup old backups: {e}")
            return 0

    def validate_data_integrity(self) -> Dict[str, Any]:
        """
        Validate the integrity of stored data files.

        Returns:
            Dictionary with validation results
        """
        results: Dict[str, Any] = {
            "valid": True,
            "errors": [],
            "warnings": [],
            "questions_valid": False,
            "results_valid": False,
        }

        try:
            # Validate questions file
            if self.questions_file.exists():
                try:
                    with open(self.questions_file, "r", encoding="utf-8") as f:
                        data = json.load(f)

                    # Check required structure
                    if "metadata" not in data or "questions" not in data:
                        results["errors"].append(
                            "Questions file missing required structure"
                        )
                        results["valid"] = False
                    else:
                        results["questions_valid"] = True

                        # Validate each question
                        invalid_questions = []
                        for i, q_data in enumerate(data["questions"]):
                            try:
                                Question.from_dict(q_data)
                            except Exception as e:
                                invalid_questions.append(f"Question {i}: {str(e)}")

                        if invalid_questions:
                            results["warnings"].extend(invalid_questions)

                except json.JSONDecodeError as e:
                    results["errors"].append(
                        f"Questions file contains invalid JSON: {e}"
                    )
                    results["valid"] = False
                except Exception as e:
                    results["errors"].append(f"Failed to validate questions file: {e}")
                    results["valid"] = False

            # Validate results file
            if self.results_file.exists():
                try:
                    success, _, error = self.load_test_results()
                    if success:
                        results["results_valid"] = True
                    else:
                        results["errors"].append(
                            f"Results file validation failed: {error}"
                        )
                        results["valid"] = False

                except Exception as e:
                    results["errors"].append(f"Failed to validate results file: {e}")
                    results["valid"] = False

        except Exception as e:
            results["errors"].append(f"Data validation failed: {e}")
            results["valid"] = False

        return results

    def export_data_backup(self, backup_path: Optional[str] = None) -> bool:
        """
        Create a complete backup of all data files.

        Args:
            backup_path: Custom backup location (defaults to timestamped backup)

        Returns:
            True if successful, False otherwise
        """
        try:
            backup_location: Path
            if backup_path is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                backup_location = self.data_dir / f"full_backup_{timestamp}"
            else:
                backup_location = Path(backup_path)

            backup_location.mkdir(exist_ok=True)

            # Copy all data files
            files_copied = 0
            for file_path in [self.questions_file, self.results_file, self.config_file]:
                if file_path.exists():
                    dest = backup_location / file_path.name
                    shutil.copy2(file_path, dest)
                    files_copied += 1

            # Create backup manifest
            manifest = {
                "backup_date": datetime.now().isoformat(),
                "files_included": files_copied,
                "data_summary": self.get_data_summary(),
            }

            manifest_file = backup_location / "backup_manifest.json"
            with open(manifest_file, "w", encoding="utf-8") as f:
                json.dump(manifest, f, indent=2)

            logger.info(
                f"Created complete data backup at {backup_location} with {files_copied} files"
            )
            return True

        except Exception as e:
            logger.error(f"Failed to create data backup: {e}")
            return False

    def recover_from_backup(self, backup_source: str) -> bool:
        """
        Recover data from a backup source.

        Args:
            backup_source: Path to backup file or directory

        Returns:
            True if successful, False otherwise
        """
        try:
            backup_path = Path(backup_source)

            if not backup_path.exists():
                logger.error(f"Backup source does not exist: {backup_path}")
                return False

            # Create current backup before recovery
            self.export_data_backup()

            recovered_files = 0

            if backup_path.is_file() and backup_path.suffix == ".json":
                # Single questions file recovery
                dest = self.questions_file
                shutil.copy2(backup_path, dest)
                recovered_files += 1
                logger.info(f"Recovered questions from {backup_path}")

            elif backup_path.is_dir():
                # Directory recovery
                for file_name in ["questions.json", "results.txt", "config.json"]:
                    source_file = backup_path / file_name
                    if source_file.exists():
                        dest_file = self.data_dir / file_name
                        shutil.copy2(source_file, dest_file)
                        recovered_files += 1
                        logger.info(f"Recovered {file_name} from backup")

            if recovered_files > 0:
                logger.info(
                    f"Successfully recovered {recovered_files} files from backup"
                )
                return True
            else:
                logger.warning("No files were recovered from backup")
                return False

        except Exception as e:
            logger.error(f"Failed to recover from backup: {e}")
            return False

    def get_storage_stats(self) -> Dict[str, Any]:
        """
        Get detailed storage statistics and health metrics.

        Returns:
            Dictionary with storage information
        """
        stats = {
            "data_directory": str(self.data_dir),
            "total_size_mb": 0,
            "file_count": 0,
            "backup_count": 0,
            "backup_size_mb": 0,
            "oldest_backup": None,
            "newest_backup": None,
            "health_status": "good",
        }

        try:
            # Main data files
            total_size = 0
            file_count = 0

            for file_path in self.data_dir.rglob("*"):
                if file_path.is_file():
                    size = file_path.stat().st_size
                    total_size += size
                    file_count += 1

            stats["total_size_mb"] = round(total_size / (1024 * 1024), 2)
            stats["file_count"] = file_count

            # Backup statistics
            if self.backup_dir.exists():
                backup_files = list(self.backup_dir.glob("*"))
                stats["backup_count"] = len(backup_files)

                if backup_files:
                    backup_times = [f.stat().st_mtime for f in backup_files]
                    stats["oldest_backup"] = datetime.fromtimestamp(
                        min(backup_times)
                    ).isoformat()
                    stats["newest_backup"] = datetime.fromtimestamp(
                        max(backup_times)
                    ).isoformat()

                    backup_size = sum(
                        f.stat().st_size for f in backup_files if f.is_file()
                    )
                    stats["backup_size_mb"] = round(backup_size / (1024 * 1024), 2)

            # Health check
            validation = self.validate_data_integrity()
            if not validation["valid"]:
                stats["health_status"] = "corrupted"
            elif validation["warnings"]:
                stats["health_status"] = "warnings"

        except Exception as e:
            logger.error(f"Failed to get storage stats: {e}")
            stats["health_status"] = "error"

        return stats

    def get_storage_statistics(self) -> Dict[str, Any]:
        """
        Get storage statistics for FileManager tests compatibility.
        This is an alias for get_storage_stats() with test-expected format.
        
        Returns:
            Dictionary with storage statistics
        """
        try:
            # Get file stats first
            stats: Dict[str, Any] = {}
            
            # Get file size in bytes
            if self.questions_file.exists():
                stats["file_size_bytes"] = self.questions_file.stat().st_size
                stats["last_modified"] = datetime.fromtimestamp(
                    self.questions_file.stat().st_mtime
                ).isoformat()
            else:
                stats["file_size_bytes"] = 0
                stats["last_modified"] = None
            
            # Count questions
            questions = self.load_questions()
            stats["total_questions"] = len(questions)
            stats["enabled_questions"] = len([q for q in questions.values() if q.is_enabled])
            
            # Count backups
            if self.backup_dir.exists():
                backup_files = list(self.backup_dir.glob("questions_backup_*.json"))
                stats["backup_count"] = len(backup_files)
            else:
                stats["backup_count"] = 0
            
            return stats
            
        except Exception as e:
            logger.error(f"Failed to get storage statistics: {e}")
            return {
                "file_size_bytes": 0,
                "total_questions": 0,
                "enabled_questions": 0,
                "backup_count": 0,
                "last_modified": None,
            }

    def _validate_data_structure(self, data: Dict[str, Any]) -> bool:
        """
        Validate the structure of loaded data.
        
        Args:
            data: The data structure to validate
            
        Returns:
            True if data structure is valid, False otherwise
        """
        try:
            if not isinstance(data, dict):
                logger.error("Data must be a dictionary")
                return False
            
            # Check required top-level keys
            if "questions" not in data:
                logger.error("Missing 'questions' key in data")
                return False
                
            if "metadata" not in data:
                logger.error("Missing 'metadata' key in data")
                return False
            
            # Validate questions structure
            questions = data["questions"]
            if not isinstance(questions, dict):
                logger.error("Questions must be a dictionary")
                return False
            
            # Validate each question
            for question_id, question_data in questions.items():
                if not isinstance(question_data, dict):
                    logger.error(f"Question {question_id} must be a dictionary")
                    return False
                
                # Check required fields
                required_fields = [
                    "question_id", "question_type", "topic", "question_text",
                    "is_enabled", "difficulty_level", "created_at", "modified_at"
                ]
                
                for field in required_fields:
                    if field not in question_data:
                        logger.error(f"Question {question_id} missing required field: {field}")
                        return False
                
                # Validate statistics if present
                if "statistics" in question_data:
                    stats = question_data["statistics"]
                    if not isinstance(stats, dict):
                        logger.error(f"Statistics for question {question_id} must be a dictionary")
                        return False
            
            # Validate metadata structure
            metadata = data["metadata"]
            if not isinstance(metadata, dict):
                logger.error("Metadata must be a dictionary")
                return False
            
            return True
            
        except Exception as e:
            logger.error(f"Error validating data structure: {e}")
            return False
