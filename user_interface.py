"""
User Interface for the AI-Powered Learning Companion.

This module provides a comprehensive text-based user interface for all
application features including menus, input validation, and formatted output.
"""

import time
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple, Callable
import sys
import os

from models import Question, QuestionType
from quiz_manager import QuizManager
from config.logging_config import get_logger

logger = get_logger(__name__)


class InputValidator:
    """Utility class for input validation and sanitization."""
    
    @staticmethod
    def validate_integer_input(value: str, min_val: int = None, max_val: int = None) -> Tuple[bool, int, str]:
        """
        Validate integer input with optional range checking.
        
        Args:
            value: Input string to validate
            min_val: Minimum allowed value
            max_val: Maximum allowed value
            
        Returns:
            Tuple of (is_valid, parsed_value, error_message)
        """
        try:
            num = int(value.strip())
            
            if min_val is not None and num < min_val:
                return False, 0, f"Value must be at least {min_val}"
            
            if max_val is not None and num > max_val:
                return False, 0, f"Value must be at most {max_val}"
            
            return True, num, ""
        
        except ValueError:
            return False, 0, "Please enter a valid number"
    
    @staticmethod
    def validate_choice_input(value: str, valid_choices: List[str]) -> Tuple[bool, str, str]:
        """
        Validate choice input against list of valid options.
        
        Args:
            value: Input string to validate
            valid_choices: List of valid choice strings
            
        Returns:
            Tuple of (is_valid, normalized_choice, error_message)
        """
        normalized = value.strip().upper()
        valid_normalized = [choice.upper() for choice in valid_choices]
        
        if normalized in valid_normalized:
            # Return the original case version
            index = valid_normalized.index(normalized)
            return True, valid_choices[index], ""
        else:
            return False, "", f"Please choose from: {', '.join(valid_choices)}"
    
    @staticmethod
    def validate_topic_input(topic: str) -> Tuple[bool, str, str]:
        """
        Validate topic input.
        
        Args:
            topic: Topic string to validate
            
        Returns:
            Tuple of (is_valid, cleaned_topic, error_message)
        """
        cleaned = topic.strip()
        
        if len(cleaned) < 2:
            return False, "", "Topic must be at least 2 characters long"
        
        if len(cleaned) > 100:
            return False, "", "Topic must be at most 100 characters long"
        
        return True, cleaned, ""


class UIFormatter:
    """Utility class for consistent text formatting and display."""
    
    @staticmethod
    def print_header(title: str, width: int = 80) -> None:
        """Print a formatted header."""
        print("\n" + "=" * width)
        print(f"{title:^{width}}")
        print("=" * width)
    
    @staticmethod
    def print_section(title: str, width: int = 60) -> None:
        """Print a section header."""
        print(f"\n{'-' * width}")
        print(f"{title}")
        print(f"{'-' * width}")
    
    @staticmethod
    def print_question_summary(question: Question, index: int = None) -> None:
        """Print a formatted question summary."""
        prefix = f"{index}. " if index is not None else ""
        status = "🟢" if question.is_enabled else "🔴"
        
        print(f"\n{prefix}Question ID: {question.question_id[:8]}... {status}")
        print(f"   Type: {question.question_type.value.upper()}")
        print(f"   Topic: {question.topic}")
        print(f"   Question: {question.question_text[:100]}{'...' if len(question.question_text) > 100 else ''}")
        print(f"   Success Rate: {question.statistics.success_rate:.1f}% ({question.statistics.total_attempts} attempts)")
    
    @staticmethod
    def print_statistics_table(stats: Dict[str, Any]) -> None:
        """Print formatted statistics table."""
        print(f"\n{'Statistic':<25} {'Value':<15}")
        print("-" * 40)
        print(f"{'Total Questions':<25} {stats.get('total_questions', 0):<15}")
        print(f"{'Enabled Questions':<25} {stats.get('enabled_questions', 0):<15}")
        print(f"{'Average Success Rate':<25} {stats.get('average_success_rate', 0):.1f}%")
        print(f"{'Total Attempts':<25} {stats.get('total_attempts', 0):<15}")
        print(f"{'Topics':<25} {len(stats.get('topics', [])):<15}")
    
    @staticmethod
    def print_progress_bar(current: int, total: int, width: int = 50) -> None:
        """Print a progress bar."""
        if total == 0:
            percent = 0
        else:
            percent = int((current / total) * 100)
        
        filled = int((current / total) * width) if total > 0 else 0
        bar = "█" * filled + "░" * (width - filled)
        
        print(f"\rProgress: |{bar}| {current}/{total} ({percent}%)", end="", flush=True)


class UserInterface:
    """
    Main user interface class for the AI-Powered Learning Companion.
    
    Provides a comprehensive text-based interface for all application features
    including menu navigation, input handling, and formatted output display.
    """
    
    def __init__(self, quiz_manager: QuizManager):
        """
        Initialize UserInterface.
        
        Args:
            quiz_manager: QuizManager instance for backend operations
        """
        self.quiz_manager = quiz_manager
        self.validator = InputValidator()
        self.formatter = UIFormatter()
        
        # Menu configuration
        self.main_menu_options = {
            "1": ("Generate Questions", self._generate_questions_mode),
            "2": ("Statistics Viewing", self._statistics_viewing_mode),
            "3": ("Practice Mode", self._practice_mode),
            "4": ("Test Mode", self._test_mode),
            "5": ("Manage Questions", self._manage_questions_mode),
            "6": ("System Information", self._system_info_mode),
            "7": ("Export Data", self._export_data_mode),
            "0": ("Exit", self._exit_application)
        }
        
        logger.info("UserInterface initialized")
    
    def run(self) -> None:
        """Start the main application loop."""
        self.formatter.print_header("AI-Powered Learning Companion")
        print("Welcome to your personalized learning assistant!")
        
        while True:
            try:
                self._show_main_menu()
                choice = input("\nEnter your choice: ").strip()
                
                if choice in self.main_menu_options:
                    option_name, handler = self.main_menu_options[choice]
                    logger.info(f"User selected: {option_name}")
                    
                    if choice == "0":  # Exit
                        if handler():  # Returns True if user confirms exit
                            break
                    else:
                        handler()
                else:
                    print("❌ Invalid choice. Please try again.")
                    
            except KeyboardInterrupt:
                print("\n\nExiting application...")
                break
            except Exception as e:
                print(f"\n❌ An unexpected error occurred: {e}")
                logger.error(f"Unexpected error in main loop: {e}")
                input("Press Enter to continue...")
    
    def _show_main_menu(self) -> None:
        """Display the main menu."""
        self.formatter.print_section("Main Menu")
        for key, (name, _) in self.main_menu_options.items():
            print(f"{key}. {name}")
    
    def _get_input(self, prompt: str, validator: Optional[Callable] = None) -> str:
        """
        Get user input with optional validation.
        
        Args:
            prompt: Input prompt to display
            validator: Optional validation function
            
        Returns:
            Validated user input
        """
        while True:
            try:
                value = input(prompt).strip()
                
                if not value and validator:
                    print("❌ Input cannot be empty. Please try again.")
                    continue
                
                if validator:
                    is_valid, result, error_msg = validator(value)
                    if is_valid:
                        return result
                    else:
                        print(f"❌ {error_msg}")
                        continue
                
                return value
                
            except KeyboardInterrupt:
                raise
            except Exception as e:
                print(f"❌ Input error: {e}")
                continue
    
    # Mode Implementation Methods
    
    def _generate_questions_mode(self) -> None:
        """Handle enhanced question generation mode with difficulty and focus areas."""
        self.formatter.print_header("Question Generation Mode")
        
        try:
            # Get topic from user
            topic = self._get_input(
                "Enter a topic for question generation: ",
                self.validator.validate_topic_input
            )
            
            # Get number of questions
            count_str = self._get_input("Enter number of questions to generate (1-10): ")
            is_valid, count, error_msg = self.validator.validate_integer_input(count_str, 1, 10)
            
            if not is_valid:
                print(f"❌ {error_msg}")
                return
            
            # Get difficulty level
            print("\nDifficulty levels:")
            print("1 - Basic (recall and recognition)")
            print("2 - Simple (basic understanding)")  
            print("3 - Moderate (solid understanding)")
            print("4 - Advanced (analysis and synthesis)")
            print("5 - Expert (complex problem-solving)")
            
            difficulty_str = self._get_input("Enter difficulty level (1-5, default=3): ") or "3"
            is_valid, difficulty, error_msg = self.validator.validate_integer_input(difficulty_str, 1, 5)
            
            if not is_valid:
                print(f"❌ {error_msg}")
                return
            
            # Get focus areas (optional)
            focus_areas_input = self._get_input("Enter focus areas (comma-separated, optional): ").strip()
            focus_areas = [area.strip() for area in focus_areas_input.split(",") if area.strip()] if focus_areas_input else None
            
            print(f"\n🤖 Generating {count} questions about '{topic}'...")
            print(f"📊 Difficulty level: {difficulty}/5")
            if focus_areas:
                print(f"🎯 Focus areas: {', '.join(focus_areas)}")
            print("⏳ This may take a moment...")
            
            # Generate questions with enhanced parameters
            success, questions, error = self.quiz_manager.generate_questions(
                topic=topic,
                count=count,
                difficulty=difficulty,
                focus_areas=focus_areas
            )
            
            if not success:
                print(f"❌ Failed to generate questions: {error}")
                return
            
            if not questions:
                print("❌ No valid questions were generated.")
                return
            
            print(f"✅ Generated {len(questions)} questions!")
            
            # Show questions for review and approval
            self._review_and_save_questions(questions)
            
        except Exception as e:
            print(f"❌ Error in question generation: {e}")
            logger.error(f"Error in question generation mode: {e}")
    
    def _review_and_save_questions(self, questions: List[Question]) -> None:
        """Allow user to review and approve generated questions."""
        print("\n📋 Review generated questions:")
        
        approved_questions = []
        
        for i, question in enumerate(questions, 1):
            self.formatter.print_section(f"Question {i}/{len(questions)}")
            
            # Display question details
            print(f"Type: {question.question_type.value.upper()}")
            print(f"Difficulty: {question.difficulty}/5")
            print(f"Topic: {question.topic}")
            print(f"Question: {question.question_text}")
            
            if question.question_type == QuestionType.MCQ:
                print("Options:")
                for option in question.options or []:
                    print(f"  {option}")
                print(f"Correct Answer: {question.correct_answer}")
            else:
                print(f"Reference Answer: {question.reference_answer}")
                if question.key_points:
                    print("Key Points:")
                    for point in question.key_points:
                        print(f"  • {point}")
            
            if question.explanation:
                print(f"Explanation: {question.explanation}")
            
            # Get user decision
            while True:
                choice = input("\nApprove this question? (y/n/e=edit): ").lower().strip()
                
                if choice == 'y':
                    approved_questions.append(question)
                    break
                elif choice == 'n':
                    print("Question discarded.")
                    break
                elif choice == 'e':
                    edited_question = self._edit_question(question)
                    if edited_question:
                        approved_questions.append(edited_question)
                    break
                else:
                    print("Please enter 'y' for yes, 'n' for no, or 'e' to edit.")
        
        # Save approved questions
        if approved_questions:
            print(f"\n💾 Saving {len(approved_questions)} approved questions...")
            
            saved_count = 0
            for question in approved_questions:
                if self.quiz_manager.add_question(question):
                    saved_count += 1
            
            print(f"✅ Successfully saved {saved_count}/{len(approved_questions)} questions!")
            
            if saved_count < len(approved_questions):
                print("❌ Some questions failed to save. Check logs for details.")
        else:
            print("ℹ️  No questions were approved.")
    
    def _edit_question(self, question: Question) -> Optional[Question]:
        """Allow user to edit a question."""
        print("\n✏️  Edit mode - Press Enter to keep current value")
        
        # Edit question text
        new_text = input(f"Question [{question.question_text}]: ").strip()
        if new_text:
            question.question_text = new_text
        
        if question.question_type == QuestionType.MCQ:
            # Edit options
            print("Current options:")
            for i, option in enumerate(question.options or [], 1):
                print(f"  {i}. {option}")
            
            edit_options = input("Edit options? (y/n): ").lower().strip()
            if edit_options == 'y':
                new_options = []
                for i in range(4):
                    current = question.options[i] if question.options and i < len(question.options) else ""
                    new_option = input(f"Option {i+1} [{current}]: ").strip()
                    if new_option:
                        new_options.append(new_option)
                    elif current:
                        new_options.append(current)
                
                if new_options:
                    question.options = new_options
            
            # Edit correct answer
            new_answer = input(f"Correct Answer [{question.correct_answer}]: ").strip()
            if new_answer:
                question.correct_answer = new_answer
        
        else:  # Freeform
            new_ref_answer = input(f"Reference Answer [{question.reference_answer}]: ").strip()
            if new_ref_answer:
                question.reference_answer = new_ref_answer
        
        # Edit explanation
        new_explanation = input(f"Explanation [{question.explanation}]: ").strip()
        if new_explanation:
            question.explanation = new_explanation
        
        try:
            question._validate()
            print("✅ Question edited successfully!")
            return question
        except Exception as e:
            print(f"❌ Invalid question: {e}")
            return None
    
    def _statistics_viewing_mode(self) -> None:
        """Handle comprehensive statistics viewing mode with detailed metadata."""
        self.formatter.print_header("Statistics Viewing")
        
        try:
            # Overall statistics
            stats = self.quiz_manager.get_question_statistics()
            
            print("📊 Overall Statistics:")
            self.formatter.print_statistics_table(stats)
            
            # Difficulty distribution
            print("\n🎚️ Difficulty Distribution:")
            difficulty_stats = stats.get('difficulty_distribution', {})
            for level in range(1, 6):
                count = difficulty_stats.get(str(level), 0)
                print(f"  Level {level}: {count} questions")
            
            # Question type distribution  
            print("\n📝 Question Types:")
            type_stats = stats.get('type_distribution', {})
            for q_type, count in type_stats.items():
                print(f"  {q_type.upper()}: {count} questions")
            
            # Source distribution
            print("\n🔧 Question Sources:")
            source_stats = stats.get('source_distribution', {})
            for source, count in source_stats.items():
                print(f"  {source.upper()}: {count} questions")
            
            # Topic breakdown with performance
            topics = self.quiz_manager.get_all_topics()
            if topics:
                print("\n📚 Topics with Performance:")
                topic_performance = self.quiz_manager.get_topic_performance()
                print(f"{'Topic':<30} {'Questions':<10} {'Success Rate':<15} {'Attempts':<10}")
                print("-" * 65)
                for topic in topics:
                    topic_stats = self.quiz_manager.get_question_statistics(topic)
                    perf = topic_performance.get(topic, {'success_rate': 0, 'total_attempts': 0})
                    print(f"{topic:<30} {topic_stats.get('total_questions', 0):<10} {perf['success_rate']:.1f}%{'':<10} {perf['total_attempts']:<10}")
            
            # Recent performance trends
            print("\n📈 Performance Trends:")
            for days in [7, 30]:
                recent_perf = self.quiz_manager.get_recent_performance(days)
                if recent_perf['questions_attempted'] > 0:
                    print(f"  Last {days} days:")
                    print(f"    Questions attempted: {recent_perf['questions_attempted']}")
                    print(f"    Total attempts: {recent_perf['total_attempts']}")
                    print(f"    Average success rate: {recent_perf['average_success_rate']:.1f}%")
                    print(f"    Topics covered: {recent_perf['topics_covered']}")
            
            # Show options for detailed views
            print("\n📋 Detailed Views Available:")
            print("1. Show all questions with metadata")
            print("2. Show questions by topic")
            print("3. Show questions by difficulty")
            print("4. Show performance by question type")
            print("0. Return to main menu")
            
            choice = input("\nSelect view (0-4): ").strip()
            
            if choice == "1":
                self._show_detailed_question_list()
            elif choice == "2":
                self._show_questions_by_topic()
            elif choice == "3":
                self._show_questions_by_difficulty()
            elif choice == "4":
                self._show_performance_by_type()
                
        except Exception as e:
            print(f"❌ Error displaying statistics: {e}")
            logger.error(f"Error in statistics viewing mode: {e}")
    
    def _show_questions_by_topic(self) -> None:
        """Show questions grouped by topic."""
        topics = self.quiz_manager.get_all_topics()
        
        if not topics:
            print("ℹ️  No topics found.")
            return
        
        print("\n📚 Questions by Topic:")
        for topic in topics:
            questions = self.quiz_manager.get_questions_by_topic(topic)
            print(f"\n🏷️  {topic} ({len(questions)} questions):")
            
            for i, question in enumerate(questions, 1):
                status = "🟢" if question.is_enabled else "🔴"
                print(f"  {i}. [{question.question_type.value}] {question.question_text[:80]}{'...' if len(question.question_text) > 80 else ''} {status}")
    
    def _show_questions_by_difficulty(self) -> None:
        """Show questions grouped by difficulty level."""
        print("\n🎚️ Questions by Difficulty Level:")
        
        for level in range(1, 6):
            questions = [q for q in self.quiz_manager.get_all_questions() if q.difficulty == level]
            if questions:
                print(f"\n📊 Level {level} ({len(questions)} questions):")
                for i, question in enumerate(questions, 1):
                    status = "🟢" if question.is_enabled else "🔴"
                    success_rate = question.statistics.success_rate
                    print(f"  {i}. [{question.question_type.value}] {question.topic} - {success_rate:.1f}% {status}")
    
    def _show_performance_by_type(self) -> None:
        """Show performance statistics by question type."""
        all_questions = self.quiz_manager.get_all_questions()
        
        if not all_questions:
            print("ℹ️  No questions found.")
            return
        
        print("\n📝 Performance by Question Type:")
        
        # Group by type
        mcq_questions = [q for q in all_questions if q.question_type == QuestionType.MCQ]
        freeform_questions = [q for q in all_questions if q.question_type == QuestionType.FREEFORM]
        
        types_data = [
            ("MCQ", mcq_questions),
            ("Freeform", freeform_questions)
        ]
        
        print(f"{'Type':<15} {'Count':<10} {'Avg Success':<15} {'Total Attempts':<15}")
        print("-" * 55)
        
        for type_name, questions in types_data:
            if questions:
                total_attempts = sum(q.statistics.total_attempts for q in questions)
                avg_success = sum(q.statistics.success_rate for q in questions) / len(questions) if questions else 0
                print(f"{type_name:<15} {len(questions):<10} {avg_success:.1f}%{'':<10} {total_attempts:<15}")
            else:
                print(f"{type_name:<15} {0:<10} {0:.1f}%{'':<10} {0:<15}")
    
    def _show_detailed_question_list(self) -> None:
        """Show detailed list of all questions."""
        questions = self.quiz_manager.get_all_questions()
        
        if not questions:
            print("ℹ️  No questions found.")
            return
        
        print(f"\n📋 All Questions ({len(questions)} total):")
        
        for i, question in enumerate(questions, 1):
            self.formatter.print_question_summary(question, i)
    
    def _practice_mode(self) -> None:
        """Handle practice mode."""
        self.formatter.print_header("Practice Mode")
        
        try:
            # Get number of questions for practice
            max_questions = input("Number of questions for practice (default 10): ").strip()
            if max_questions:
                is_valid, count, error_msg = self.validator.validate_integer_input(max_questions, 1, 50)
                if not is_valid:
                    print(f"❌ {error_msg}")
                    return
            else:
                count = 10
            
            # Get practice questions
            questions = self.quiz_manager.get_practice_questions(count)
            
            if not questions:
                print("❌ No questions available for practice. Generate some questions first!")
                return
            
            print(f"\n🎯 Starting practice with {len(questions)} questions")
            print("💡 Tip: Questions you get wrong will appear more frequently")
            
            # Run practice session
            self._run_question_session(questions, is_practice=True)
            
        except Exception as e:
            print(f"❌ Error in practice mode: {e}")
            logger.error(f"Error in practice mode: {e}")
    
    def _test_mode(self) -> None:
        """Handle test mode."""
        self.formatter.print_header("Test Mode")
        
        try:
            # Get number of questions for test
            available_count = len(self.quiz_manager.get_all_questions(enabled_only=True))
            
            if available_count == 0:
                print("❌ No questions available for test. Generate some questions first!")
                return
            
            print(f"Available questions: {available_count}")
            
            count_str = self._get_input(f"Number of questions for test (1-{available_count}): ")
            is_valid, count, error_msg = self.validator.validate_integer_input(count_str, 1, available_count)
            
            if not is_valid:
                print(f"❌ {error_msg}")
                return
            
            # Confirm test start
            confirm = input(f"\n⚠️  Start test with {count} questions? This will be timed. (y/n): ").lower().strip()
            if confirm != 'y':
                print("Test cancelled.")
                return
            
            # Get test questions
            questions = self.quiz_manager.get_test_questions(count)
            
            print(f"\n🏁 Starting test with {len(questions)} questions")
            print("⏰ Your time will be tracked for each question")
            input("Press Enter to begin...")
            
            # Run test session
            score = self._run_question_session(questions, is_practice=False)
            
            # Save and display results
            if self.quiz_manager.save_test_result(score, len(questions)):
                print("\n💾 Test results saved!")
            
            percentage = (score / len(questions)) * 100 if questions else 0
            print(f"\n🎉 Test completed!")
            print(f"Final Score: {score}/{len(questions)} ({percentage:.1f}%)")
            
            # Performance feedback
            if percentage >= 90:
                print("🌟 Excellent work!")
            elif percentage >= 75:
                print("👍 Good job!")
            elif percentage >= 60:
                print("👌 Not bad, keep practicing!")
            else:
                print("💪 Keep studying, you'll improve!")
                
        except Exception as e:
            print(f"❌ Error in test mode: {e}")
            logger.error(f"Error in test mode: {e}")
    
    def _run_question_session(self, questions: List[Question], is_practice: bool = True) -> int:
        """
        Run a session of questions (practice or test).
        
        Args:
            questions: List of questions to ask
            is_practice: Whether this is practice mode
            
        Returns:
            Number of correct answers
        """
        correct_count = 0
        mode_name = "Practice" if is_practice else "Test"
        
        for i, question in enumerate(questions, 1):
            self.formatter.print_section(f"{mode_name} Question {i}/{len(questions)}")
            
            print(f"Topic: {question.topic}")
            print(f"Question: {question.question_text}")
            
            start_time = time.time()
            
            if question.question_type == QuestionType.MCQ:
                # Handle MCQ
                print("\nOptions:")
                for option in question.options or []:
                    print(f"  {option}")
                
                valid_choices = ["A", "B", "C", "D"]
                answer = self._get_input(
                    "\nYour answer (A/B/C/D): ",
                    lambda x: self.validator.validate_choice_input(x, valid_choices)
                )
                
                response_time = time.time() - start_time
                is_correct = self.quiz_manager.evaluate_mcq_answer(question, answer)
                
                if is_correct:
                    print("✅ Correct!")
                    correct_count += 1
                else:
                    print(f"❌ Incorrect. The correct answer was: {question.correct_answer}")
                
                if question.explanation:
                    print(f"💡 Explanation: {question.explanation}")
            
            else:
                # Handle Freeform
                answer = input("\nYour answer: ").strip()
                
                if not answer:
                    print("❌ Empty answer provided.")
                    response_time = time.time() - start_time
                    is_correct = False
                else:
                    print("🤖 Evaluating your answer...")
                    
                    success, evaluation, error = self.quiz_manager.evaluate_freeform_answer(question, answer)
                    response_time = time.time() - start_time
                    
                    if success and evaluation:
                        is_correct = evaluation.get('is_correct', False)
                        score_percentage = evaluation.get('score_percentage', 0)
                        feedback = evaluation.get('feedback', '')
                        
                        if is_correct or score_percentage >= 70:  # Partial credit threshold
                            print(f"✅ Correct! (Score: {score_percentage}%)")
                            correct_count += 1
                            is_correct = True
                        else:
                            print(f"❌ Incorrect (Score: {score_percentage}%)")
                            is_correct = False
                        
                        if feedback:
                            print(f"💬 Feedback: {feedback}")
                        
                        print(f"📚 Reference answer: {question.reference_answer}")
                    else:
                        print(f"❌ Failed to evaluate answer: {error}")
                        print(f"📚 Reference answer: {question.reference_answer}")
                        is_correct = False
            
            # Record the answer
            self.quiz_manager.record_answer(
                question.question_id,
                is_correct,
                response_time,
                is_practice
            )
            
            # Show progress
            if len(questions) > 1:
                self.formatter.print_progress_bar(i, len(questions))
                if i < len(questions):
                    input("\n\nPress Enter for next question...")
        
        return correct_count
    
    def _manage_questions_mode(self) -> None:
        """Handle question management mode."""
        self.formatter.print_header("Question Management")
        
        while True:
            print("\n📋 Question Management Options:")
            print("1. List all questions")
            print("2. Search questions")
            print("3. Enable/Disable question")
            print("4. Delete question")
            print("5. View question details")
            print("0. Back to main menu")
            
            choice = input("\nEnter your choice: ").strip()
            
            try:
                if choice == "1":
                    self._list_all_questions()
                elif choice == "2":
                    self._search_questions()
                elif choice == "3":
                    self._toggle_question_status()
                elif choice == "4":
                    self._delete_question()
                elif choice == "5":
                    self._view_question_details()
                elif choice == "0":
                    break
                else:
                    print("❌ Invalid choice. Please try again.")
            except Exception as e:
                print(f"❌ Error: {e}")
                logger.error(f"Error in question management: {e}")
    
    def _list_all_questions(self) -> None:
        """List all questions with filtering options."""
        print("\n📋 Filter options:")
        print("1. All questions")
        print("2. Enabled only")
        print("3. Disabled only")
        print("4. By topic")
        
        filter_choice = input("Choose filter (1-4): ").strip()
        
        questions = []
        
        if filter_choice == "1":
            questions = self.quiz_manager.get_all_questions()
        elif filter_choice == "2":
            questions = self.quiz_manager.get_all_questions(enabled_only=True)
        elif filter_choice == "3":
            all_questions = self.quiz_manager.get_all_questions()
            questions = [q for q in all_questions if not q.is_enabled]
        elif filter_choice == "4":
            topic = input("Enter topic to filter by: ").strip()
            if topic:
                questions = self.quiz_manager.search_questions(topic, ["topic"])
        else:
            print("❌ Invalid filter choice.")
            return
        
        if not questions:
            print("ℹ️  No questions found matching the criteria.")
            return
        
        print(f"\n📋 Found {len(questions)} questions:")
        
        for i, question in enumerate(questions, 1):
            self.formatter.print_question_summary(question, i)
    
    def _search_questions(self) -> None:
        """Search questions by text query."""
        query = input("Enter search query: ").strip()
        
        if not query:
            print("❌ Search query cannot be empty.")
            return
        
        questions = self.quiz_manager.search_questions(query)
        
        if not questions:
            print(f"ℹ️  No questions found matching '{query}'.")
            return
        
        print(f"\n🔍 Found {len(questions)} questions matching '{query}':")
        
        for i, question in enumerate(questions, 1):
            self.formatter.print_question_summary(question, i)
    
    def _toggle_question_status(self) -> None:
        """Toggle enabled/disabled status of a question."""
        question_id = input("Enter question ID (first 8 characters): ").strip()
        
        if not question_id:
            print("❌ Question ID cannot be empty.")
            return
        
        # Find question by partial ID
        question = self._find_question_by_partial_id(question_id)
        
        if not question:
            print(f"❌ No question found with ID starting with '{question_id}'.")
            return
        
        # Show question details
        print("\n📋 Question details:")
        self.formatter.print_question_summary(question)
        
        current_status = "enabled" if question.is_enabled else "disabled"
        new_status = "disabled" if question.is_enabled else "enabled"
        
        confirm = input(f"\nConfirm {new_status.upper()} this question? Currently {current_status}. (y/n): ").lower().strip()
        
        if confirm == 'y':
            if self.quiz_manager.toggle_question_status(question.question_id):
                print(f"✅ Question {new_status} successfully!")
            else:
                print(f"❌ Failed to {new_status.replace('d', '')} question.")
        else:
            print("Operation cancelled.")
    
    def _delete_question(self) -> None:
        """Delete a question permanently."""
        question_id = input("Enter question ID (first 8 characters): ").strip()
        
        if not question_id:
            print("❌ Question ID cannot be empty.")
            return
        
        # Find question by partial ID
        question = self._find_question_by_partial_id(question_id)
        
        if not question:
            print(f"❌ No question found with ID starting with '{question_id}'.")
            return
        
        # Show question details
        print("\n📋 Question to be deleted:")
        self.formatter.print_question_summary(question)
        
        print("\n⚠️  WARNING: This action cannot be undone!")
        confirm1 = input("Type 'DELETE' to confirm deletion: ").strip()
        
        if confirm1 != "DELETE":
            print("Deletion cancelled.")
            return
        
        confirm2 = input("Are you absolutely sure? (y/n): ").lower().strip()
        
        if confirm2 == 'y':
            if self.quiz_manager.delete_question(question.question_id):
                print("✅ Question deleted successfully!")
            else:
                print("❌ Failed to delete question.")
        else:
            print("Deletion cancelled.")
    
    def _view_question_details(self) -> None:
        """View detailed information about a question."""
        question_id = input("Enter question ID (first 8 characters): ").strip()
        
        if not question_id:
            print("❌ Question ID cannot be empty.")
            return
        
        question = self._find_question_by_partial_id(question_id)
        
        if not question:
            print(f"❌ No question found with ID starting with '{question_id}'.")
            return
        
        # Display comprehensive question details
        print("\n📋 Question Details:")
        print("=" * 60)
        print(f"ID: {question.question_id}")
        print(f"Type: {question.question_type.value.upper()}")
        print(f"Topic: {question.topic}")
        print(f"Source: {question.source.value.upper()}")
        print(f"Difficulty: {question.difficulty_level}/5")
        print(f"Status: {'Enabled' if question.is_enabled else 'Disabled'}")
        print(f"Created: {question.created_at.strftime('%Y-%m-%d %H:%M')}")
        print(f"Modified: {question.modified_at.strftime('%Y-%m-%d %H:%M')}")
        
        print(f"\nQuestion: {question.question_text}")
        
        if question.question_type == QuestionType.MCQ:
            print("\nOptions:")
            for option in question.options or []:
                print(f"  {option}")
            print(f"Correct Answer: {question.correct_answer}")
        else:
            print(f"\nReference Answer: {question.reference_answer}")
            if question.key_points:
                print("Key Points:")
                for point in question.key_points:
                    print(f"  • {point}")
        
        if question.explanation:
            print(f"\nExplanation: {question.explanation}")
        
        # Statistics
        stats = question.statistics
        print(f"\n📊 Statistics:")
        print(f"  Practice attempts: {stats.times_shown_practice}")
        print(f"  Test attempts: {stats.times_shown_test}")
        print(f"  Total attempts: {stats.total_attempts}")
        print(f"  Correct answers: {stats.correct_answers}")
        print(f"  Success rate: {stats.success_rate:.1f}%")
        print(f"  Average response time: {stats.average_response_time:.1f}s")
        print(f"  Selection weight: {stats.weight:.2f}")
        
        if stats.last_shown:
            print(f"  Last shown: {stats.last_shown.strftime('%Y-%m-%d %H:%M')}")
    
    def _find_question_by_partial_id(self, partial_id: str) -> Optional[Question]:
        """Find a question by partial ID match."""
        questions = self.quiz_manager.get_all_questions()
        
        matches = [q for q in questions if q.question_id.startswith(partial_id)]
        
        if len(matches) == 1:
            return matches[0]
        elif len(matches) > 1:
            print(f"❌ Multiple questions found with ID starting '{partial_id}':")
            for q in matches:
                print(f"  {q.question_id[:12]}... - {q.question_text[:50]}...")
            return None
        else:
            return None
    
    def _system_info_mode(self) -> None:
        """Display system information."""
        self.formatter.print_header("System Information")
        
        try:
            info = self.quiz_manager.get_system_info()
            
            print("🖥️  Application Status:")
            print(f"  Questions loaded: {info['questions_loaded']}")
            print(f"  Auto-save: {'Enabled' if info['auto_save_enabled'] else 'Disabled'}")
            print(f"  LLM Provider: {info['llm_provider']}")
            
            data_summary = info.get('data_summary', {})
            print(f"\n💾 Data Files:")
            print(f"  Data directory: {data_summary.get('data_directory', 'Unknown')}")
            print(f"  Total size: {data_summary.get('total_size_bytes', 0)} bytes")
            print(f"  Backups: {data_summary.get('backups_count', 0)}")
            
            files = data_summary.get('files', {})
            for file_type, file_info in files.items():
                if file_info.get('exists', False):
                    size = file_info.get('size_bytes', 0)
                    modified = file_info.get('modified', 'Unknown')
                    print(f"  {file_type.title()}: {size} bytes (modified: {modified[:19]})")
                else:
                    print(f"  {file_type.title()}: Not found")
            
            # Environment check
            print(f"\n🔧 Environment:")
            api_key_set = bool(os.getenv("OPENAI_API_KEY"))
            print(f"  OpenAI API Key: {'✅ Set' if api_key_set else '❌ Not set'}")
            
            if not api_key_set:
                print("  ⚠️  Warning: No API key found. Question generation and evaluation will not work.")
                
        except Exception as e:
            print(f"❌ Error retrieving system information: {e}")
            logger.error(f"Error in system info mode: {e}")
    
    def _export_data_mode(self) -> None:
        """Handle data export."""
        self.formatter.print_header("Export Data")
        
        try:
            print("📤 Export Options:")
            print("1. Export all questions (JSON)")
            print("2. Export all questions (CSV)")
            print("3. Export enabled questions only (JSON)")
            print("4. Export enabled questions only (CSV)")
            
            choice = input("Enter your choice (1-4): ").strip()
            
            if choice not in ["1", "2", "3", "4"]:
                print("❌ Invalid choice.")
                return
            
            # Get file path
            default_filename = f"questions_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            format_type = "json" if choice in ["1", "3"] else "csv"
            default_filename += f".{format_type}"
            
            file_path = input(f"Export file path (default: {default_filename}): ").strip()
            if not file_path:
                file_path = default_filename
            
            # Ensure correct extension
            if not file_path.endswith(f".{format_type}"):
                file_path += f".{format_type}"
            
            print(f"\n📤 Exporting to {file_path}...")
            
            if self.quiz_manager.export_data(file_path, format_type):
                print(f"✅ Data exported successfully to {file_path}")
            else:
                print("❌ Export failed. Check logs for details.")
                
        except Exception as e:
            print(f"❌ Error during export: {e}")
            logger.error(f"Error in export mode: {e}")
    
    def _exit_application(self) -> bool:
        """
        Handle application exit.
        
        Returns:
            True if user confirms exit, False otherwise
        """
        print("\n👋 Thank you for using AI-Powered Learning Companion!")
        
        confirm = input("Are you sure you want to exit? (y/n): ").lower().strip()
        
        if confirm == 'y':
            print("Goodbye! Keep learning! 📚")
            return True
        else:
            print("Returning to main menu...")
            return False