# API Documentation

This document provides comprehensive API documentation for the AI-Powered Learning Companion classes and methods.

## Table of Contents

1. [Core Models](#core-models)
2. [Quiz Management](#quiz-management)
3. [LLM Client](#llm-client)
4. [File Management](#file-management)
5. [User Interface](#user-interface)
6. [Configuration](#configuration)
7. [Security](#security)

## Core Models

### Question Class

The `Question` class represents a quiz question with metadata and performance statistics.

```python
@dataclass
class Question:
    """
    Represents a quiz question with metadata and statistics.
    
    This class stores all information about a question including its content,
    type, creation metadata, and performance tracking data.
    """
```

#### Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `id` | `str` | Unique identifier for the question |
| `topic` | `str` | Subject area or topic of the question |
| `question_text` | `str` | The actual question text |
| `question_type` | `QuestionType` | Type (MCQ or FREEFORM) |
| `created_at` | `datetime` | Timestamp when question was created |
| `enabled` | `bool` | Whether question is active (default: True) |
| `attempts` | `int` | Number of times question was attempted |
| `correct_answers` | `int` | Number of correct attempts |
| `last_attempted` | `Optional[datetime]` | Last attempt timestamp |
| `options` | `Optional[List[str]]` | MCQ answer choices |
| `correct_answer` | `Optional[str]` | Correct MCQ option |
| `reference_answer` | `Optional[str]` | Expected answer for freeform questions |

#### Methods

##### `success_rate() -> float`
Returns the success rate for this question as a percentage.

**Returns:**
- `float`: Success rate (0.0 to 100.0)

**Example:**
```python
question = Question(id="q1", attempts=10, correct_answers=7, ...)
rate = question.success_rate()  # Returns 70.0
```

##### `get_weight() -> float`
Calculates question difficulty weight for practice mode selection.

**Returns:**
- `float`: Weight factor (higher = more likely to be selected)

**Algorithm:**
- Base weight: 1.0
- No attempts: weight × 2.0 (prioritize new questions)
- Success rate < 50%: weight × 2.0 (focus on difficult questions)
- Success rate 50-80%: weight × 1.5 (moderate practice)
- Success rate > 80%: weight × 0.5 (review occasionally)

##### `is_mcq() -> bool`
Checks if question is multiple choice.

**Returns:**
- `bool`: True if question type is MCQ

##### `is_freeform() -> bool`
Checks if question is free-form text.

**Returns:**
- `bool`: True if question type is FREEFORM

##### `validate_mcq() -> bool`
Validates MCQ question completeness.

**Returns:**
- `bool`: True if MCQ has options and correct answer

**Validation Rules:**
- Must have at least 2 options
- Must have a correct answer
- Correct answer must be one of the options

##### `validate_freeform() -> bool`
Validates freeform question completeness.

**Returns:**
- `bool`: True if freeform has reference answer

### QuestionType Enum

```python
class QuestionType(Enum):
    """Enumeration for different types of questions."""
    MCQ = "multiple_choice"
    FREEFORM = "freeform"
```

## Quiz Management

### QuizManager Class

The `QuizManager` class handles all quiz operations, question generation, and statistics management.

```python
class QuizManager:
    """
    Manages quiz operations and question statistics.
    
    This class coordinates question generation, practice sessions,
    testing modes, and performance analytics.
    """
```

#### Constructor

```python
def __init__(self, file_manager: FileManager, llm_client: LLMClient)
```

**Parameters:**
- `file_manager` (`FileManager`): File persistence handler
- `llm_client` (`LLMClient`): AI client for question generation

#### Methods

##### `generate_questions(topic: str, count: int, question_types: List[QuestionType]) -> List[Question]`
Generates new questions using AI on the specified topic.

**Parameters:**
- `topic` (`str`): Subject area for questions
- `count` (`int`): Number of questions to generate
- `question_types` (`List[QuestionType]`): Types of questions to create

**Returns:**
- `List[Question]`: Generated questions

**Raises:**
- `ValueError`: If count <= 0 or invalid question types
- `LLMError`: If AI generation fails

**Example:**
```python
questions = quiz_manager.generate_questions(
    topic="Python functions",
    count=5,
    question_types=[QuestionType.MCQ, QuestionType.FREEFORM]
)
```

##### `get_practice_questions(count: int) -> List[Question]`
Selects questions for practice mode using weighted selection.

**Parameters:**
- `count` (`int`): Number of questions to select

**Returns:**
- `List[Question]`: Selected questions (weighted by difficulty)

**Selection Algorithm:**
1. Filter enabled questions
2. Calculate weight for each question
3. Use weighted random selection
4. Prioritize questions that need practice

##### `get_test_questions(count: int) -> List[Question]`
Selects random questions for test mode.

**Parameters:**
- `count` (`int`): Number of questions to select

**Returns:**
- `List[Question]`: Randomly selected questions (no repetition)

**Features:**
- Pure random selection
- No weighting by performance
- Questions not repeated within session

##### `evaluate_mcq_answer(question: Question, user_answer: str) -> bool`
Evaluates a multiple choice question answer.

**Parameters:**
- `question` (`Question`): MCQ question to evaluate
- `user_answer` (`str`): User's selected answer

**Returns:**
- `bool`: True if answer is correct

**Validation:**
- Case-insensitive comparison
- Strips whitespace
- Validates user answer is valid option

##### `async evaluate_freeform_answer(question: Question, user_answer: str) -> Tuple[bool, str]`
Evaluates a freeform question using AI.

**Parameters:**
- `question` (`Question`): Freeform question to evaluate
- `user_answer` (`str`): User's text answer

**Returns:**
- `Tuple[bool, str]`: (is_correct, feedback_explanation)

**Features:**
- AI-powered semantic evaluation
- Detailed feedback generation
- Handles partial credit scenarios
- Timeout protection

**Example:**
```python
is_correct, feedback = await quiz_manager.evaluate_freeform_answer(
    question=freeform_question,
    user_answer="Functions are reusable code blocks"
)
print(f"Correct: {is_correct}")
print(f"Feedback: {feedback}")
```

##### `update_question_stats(question_id: str, is_correct: bool) -> None`
Updates question performance statistics.

**Parameters:**
- `question_id` (`str`): ID of the attempted question
- `is_correct` (`bool`): Whether answer was correct

**Updates:**
- Increments attempt count
- Updates correct answer count
- Sets last attempted timestamp
- Saves to persistent storage

##### `get_question_statistics() -> Dict[str, Any]`
Calculates comprehensive question performance statistics.

**Returns:**
- `Dict[str, Any]`: Statistics dictionary

**Statistics Included:**
```python
{
    "total_questions": int,
    "enabled_questions": int,
    "disabled_questions": int,
    "total_attempts": int,
    "total_correct": int,
    "overall_success_rate": float,
    "questions_by_topic": Dict[str, int],
    "questions_by_type": Dict[str, int],
    "performance_distribution": {
        "excellent": int,  # >90% success
        "good": int,       # 70-90% success
        "needs_work": int  # <70% success
    },
    "recent_activity": {
        "last_practice": Optional[str],
        "questions_today": int,
        "current_streak": int
    }
}
```

##### `get_questions() -> List[Question]`
Returns all questions from storage.

**Returns:**
- `List[Question]`: All questions (enabled and disabled)

##### `save_questions() -> None`
Persists current questions to storage.

**Features:**
- Atomic writes
- Backup creation
- Error handling

##### `toggle_question(question_id: str) -> bool`
Toggles enabled/disabled status of a question.

**Parameters:**
- `question_id` (`str`): ID of question to toggle

**Returns:**
- `bool`: New enabled status

**Features:**
- Validates question exists
- Updates storage
- Returns new status

## LLM Client

### LLMClient Class

The `LLMClient` class handles all interactions with AI language models.

```python
class LLMClient:
    """
    Client for interacting with Large Language Models.
    
    Handles question generation and answer evaluation using OpenAI's API.
    """
```

#### Constructor

```python
def __init__(self, api_key: Optional[str] = None, model: str = "gpt-4o-mini")
```

**Parameters:**
- `api_key` (`Optional[str]`): OpenAI API key (uses environment if None)
- `model` (`str`): Model to use (default: "gpt-4o-mini")

#### Methods

##### `async generate_questions(topic: str, count: int, question_types: List[QuestionType]) -> List[Question]`
Generates questions using AI.

**Parameters:**
- `topic` (`str`): Subject for questions
- `count` (`int`): Number of questions
- `question_types` (`List[QuestionType]`): Question types to generate

**Returns:**
- `List[Question]`: Generated questions

**Features:**
- Intelligent prompt engineering
- Response validation
- Error handling with retries
- Rate limiting

##### `async evaluate_freeform_answer(question: Question, user_answer: str) -> Tuple[bool, str]`
Evaluates freeform answers using AI.

**Parameters:**
- `question` (`Question`): Question being answered
- `user_answer` (`str`): User's response

**Returns:**
- `Tuple[bool, str]`: (correctness, detailed_feedback)

**Evaluation Criteria:**
- Semantic accuracy
- Completeness
- Technical correctness
- Partial credit consideration

### MockLLMClient Class

Testing implementation that provides predictable responses.

```python
class MockLLMClient(LLMClient):
    """Mock LLM client for testing purposes."""
```

**Features:**
- Deterministic responses
- No API calls
- Configurable behavior
- Testing utilities

## File Management

### FileManager Class

The `FileManager` class handles all data persistence operations.

```python
class FileManager:
    """
    Manages file I/O operations for question storage and test results.
    
    Handles JSON serialization, backup management, and file validation.
    """
```

#### Constructor

```python
def __init__(self, questions_file: str = "data/questions.json", 
             results_file: str = "data/test_results.txt")
```

**Parameters:**
- `questions_file` (`str`): Path to questions storage file
- `results_file` (`str`): Path to test results file

#### Methods

##### `load_questions() -> List[Question]`
Loads questions from storage file.

**Returns:**
- `List[Question]`: Loaded questions

**Features:**
- JSON deserialization
- Data validation
- Error handling for corrupted files
- Automatic format migration

##### `save_questions(questions: List[Question]) -> None`
Saves questions to storage file.

**Parameters:**
- `questions` (`List[Question]`): Questions to save

**Features:**
- Atomic writes
- Automatic backups
- JSON serialization
- Directory creation

##### `save_test_result(score: float, total: int, timestamp: Optional[datetime] = None) -> None`
Records test results to file.

**Parameters:**
- `score` (`float`): Test score (0.0 to 100.0)
- `total` (`int`): Total questions in test
- `timestamp` (`Optional[datetime]`): Test time (uses current if None)

**Format:**
```
2024-11-19 14:30:15 - Score: 85.0% (17/20 questions)
```

##### `create_backup(questions: List[Question]) -> str`
Creates a backup of questions data.

**Parameters:**
- `questions` (`List[Question]`): Questions to backup

**Returns:**
- `str`: Path to backup file

**Features:**
- Timestamped filenames
- Automatic cleanup of old backups
- Compression support

## User Interface

### UserInterface Class

The `UserInterface` class manages all user interactions and menu systems.

```python
class UserInterface:
    """
    Handles user interface and menu interactions.
    
    Provides console-based menus and user input handling.
    """
```

#### Constructor

```python
def __init__(self, quiz_manager: QuizManager)
```

**Parameters:**
- `quiz_manager` (`QuizManager`): Quiz management instance

#### Methods

##### `run() -> None`
Starts the main application loop.

**Features:**
- Main menu display
- Input validation
- Error handling
- Graceful exit

##### `show_main_menu() -> int`
Displays main menu and gets user choice.

**Returns:**
- `int`: Selected menu option (1-6)

**Menu Options:**
1. Generate Questions
2. Practice Mode
3. Test Mode
4. View Statistics
5. Manage Questions
6. Exit

##### `handle_generate_questions() -> None`
Handles question generation workflow.

**Features:**
- Topic input and validation
- Question type selection
- Count specification
- Review and editing interface
- Save confirmation

##### `handle_practice_mode() -> None`
Manages practice session workflow.

**Features:**
- Question count selection
- Adaptive question presentation
- Immediate feedback
- Progress tracking
- Session statistics

##### `handle_test_mode() -> None`
Manages formal testing workflow.

**Features:**
- Test length selection
- No immediate feedback
- Score calculation
- Results saving
- Performance summary

##### `handle_view_statistics() -> None`
Displays comprehensive statistics.

**Statistics Shown:**
- Overall performance metrics
- Question distribution
- Recent activity
- Performance trends
- Recommendations

##### `handle_manage_questions() -> None`
Manages question bank operations.

**Features:**
- Question listing
- Enable/disable operations
- Question details view
- Bulk operations
- Search and filtering

## Configuration

### ApplicationConfig Class

Comprehensive application configuration management.

```python
class ApplicationConfig:
    """
    Comprehensive application configuration manager.
    
    Loads configuration from environment variables, config files,
    and provides sensible defaults with validation.
    """
```

#### Methods

##### `get_config(config_file: Optional[str] = None, reload: bool = False) -> ApplicationConfig`
Gets global configuration instance.

**Parameters:**
- `config_file` (`Optional[str]`): Optional configuration file path
- `reload` (`bool`): Force reload configuration

**Returns:**
- `ApplicationConfig`: Configuration instance

##### `get_api_config(provider: str = "openai") -> Dict[str, Any]`
Gets API configuration for specified provider.

**Parameters:**
- `provider` (`str`): API provider name

**Returns:**
- `Dict[str, Any]`: API configuration

##### `get_masked_config() -> Dict[str, Any]`
Gets configuration with sensitive values masked.

**Returns:**
- `Dict[str, Any]`: Configuration with masked secrets

### Configuration Sections

#### SecurityConfig
```python
@dataclass
class SecurityConfig:
    require_api_key_validation: bool = True
    api_key_mask_in_logs: bool = True
    allow_mock_client_in_prod: bool = False
    max_api_calls_per_minute: int = 60
    session_timeout_minutes: int = 60
```

#### DatabaseConfig
```python
@dataclass
class DatabaseConfig:
    questions_file: str = "data/questions.json"
    results_file: str = "data/test_results.txt"
    backup_directory: str = "data/backups"
    auto_backup: bool = True
    backup_retention_days: int = 30
```

#### UIConfig
```python
@dataclass
class UIConfig:
    questions_per_page: int = 10
    show_progress_bars: bool = True
    colored_output: bool = True
    confirm_dangerous_actions: bool = True
```

## Security

### APIKeyValidator Class

Validates and secures API key handling.

```python
class APIKeyValidator:
    """Validates API keys and provides security utilities."""
```

#### Methods

##### `validate_openai_key(api_key: Optional[str]) -> Tuple[bool, str]`
Validates OpenAI API key format.

**Parameters:**
- `api_key` (`Optional[str]`): API key to validate

**Returns:**
- `Tuple[bool, str]`: (is_valid, error_message)

**Validation Rules:**
- Must start with 'sk-' or 'sk-proj-'
- Must meet minimum length requirements
- Must contain valid character set

##### `mask_api_key(api_key: Optional[str]) -> str`
Masks API key for safe logging.

**Parameters:**
- `api_key` (`Optional[str]`): API key to mask

**Returns:**
- `str`: Masked key (shows first/last few characters)

**Example:**
```python
masked = APIKeyValidator.mask_api_key("sk-1234567890abcdef")
# Returns: "sk-****...cdef"
```

### SecurityValidator Class

Comprehensive security validation for the project.

```python
class SecurityValidator:
    """Validates security configuration and identifies potential issues."""
```

#### Methods

##### `validate_all() -> List[SecurityIssue]`
Runs comprehensive security validation.

**Returns:**
- `List[SecurityIssue]`: Found security issues

**Checks Performed:**
- Environment file security
- Configuration file exposure
- File permission validation
- Secret detection in code
- GitIgnore validation
- Data directory security

##### `generate_security_report() -> str`
Generates comprehensive security report.

**Returns:**
- `str`: Formatted security report

## Error Handling

### Custom Exceptions

#### LLMError
```python
class LLMError(Exception):
    """Raised when LLM operations fail."""
```

#### ValidationError
```python
class ValidationError(Exception):
    """Raised when data validation fails."""
```

#### ConfigurationError
```python
class ConfigurationError(Exception):
    """Raised when configuration is invalid."""
```

## Usage Examples

### Basic Question Generation
```python
from quiz_manager import QuizManager
from llm_client import LLMClient
from file_manager import FileManager
from models import QuestionType

# Initialize components
file_manager = FileManager()
llm_client = LLMClient()
quiz_manager = QuizManager(file_manager, llm_client)

# Generate questions
questions = quiz_manager.generate_questions(
    topic="Python basics",
    count=5,
    question_types=[QuestionType.MCQ, QuestionType.FREEFORM]
)

# Save questions
quiz_manager.save_questions()
```

### Practice Session
```python
# Get practice questions
practice_questions = quiz_manager.get_practice_questions(count=10)

for question in practice_questions:
    print(f"Question: {question.question_text}")
    
    if question.is_mcq():
        # Handle MCQ
        for i, option in enumerate(question.options):
            print(f"{chr(65+i)}) {option}")
        
        user_answer = input("Your answer: ")
        is_correct = quiz_manager.evaluate_mcq_answer(question, user_answer)
        
    else:
        # Handle freeform
        user_answer = input("Your answer: ")
        is_correct, feedback = await quiz_manager.evaluate_freeform_answer(
            question, user_answer
        )
        print(f"Feedback: {feedback}")
    
    # Update statistics
    quiz_manager.update_question_stats(question.id, is_correct)
    
    print(f"{'Correct!' if is_correct else 'Incorrect.'}")
    print("-" * 50)
```

### Configuration Management
```python
from config.app_config import get_config

# Load configuration
config = get_config()

# Access settings
api_config = config.get_api_config("openai")
model = api_config["model"]
max_tokens = api_config["max_tokens"]

# Security settings
max_calls = config.security.max_api_calls_per_minute
timeout = config.security.session_timeout_minutes
```

### Security Validation
```python
from config.security_validator import validate_project_security

# Run security check
issues, report = validate_project_security(".")

# Check for critical issues
critical_issues = [issue for issue in issues if issue.level == 'critical']
if critical_issues:
    print("Critical security issues found!")
    for issue in critical_issues:
        print(f"- {issue.message}")
        if issue.recommendation:
            print(f"  Fix: {issue.recommendation}")

# Save full report
with open("security_report.txt", "w") as f:
    f.write(report)
```

This API documentation provides comprehensive information about all classes, methods, and their usage patterns in the AI-Powered Learning Companion application.