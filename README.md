# AI-Powered Learning Companion

A comprehensive Python application that leverages artificial intelligence to help users create, manage, and practice with custom learning materials. The application uses OpenAI's GPT models to generate questions and evaluate answers, providing an adaptive learning experience.

## Features

### Core Functionality
- **Question Generation**: AI-powered creation of multiple-choice and free-form questions on any topic
- **Practice Mode**: Adaptive practice sessions with weighted question selection based on performance
- **Test Mode**: Formal testing with scoring and results tracking
- **Question Management**: Enable/disable questions, view statistics, and manage your question bank
- **Performance Analytics**: Detailed statistics on learning progress and question performance

### Technical Features
- **Type-Safe Architecture**: Complete type hints and mypy compatibility
- **Comprehensive Testing**: Full unit and integration test suite
- **Secure Configuration**: Environment-based API key management and validation
- **Logging & Monitoring**: Detailed logging for debugging and monitoring
- **Data Persistence**: JSON-based storage with automatic backups

## Quick Start

### Prerequisites
- Python 3.9 or higher
- OpenAI API key (get one at [OpenAI Platform](https://platform.openai.com/api-keys))
- Git (for cloning the repository)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/TuringCollegeSubmissions/ubusin-SAE.3.5.git
   cd ubusin-SAE.3.5
   ```

2. **Set up virtual environment**
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure the application**
   ```bash
   # Run interactive setup
   python scripts/setup_config.py
   
   # Or manually copy and edit
   cp .env.example .env
   # Edit .env with your OpenAI API key
   ```

5. **Run the application**
   ```bash
   python main.py
   ```

## Configuration

### Environment Variables

The application uses environment variables for configuration. Copy `.env.example` to `.env` and configure:

```env
# Required
OPENAI_API_KEY=your_openai_api_key_here

# Optional - Application Settings
OPENAI_MODEL=gpt-4o-mini
OPENAI_MAX_TOKENS=2000
OPENAI_TEMPERATURE=0.7
DEBUG=false
LOG_LEVEL=INFO
AUTO_BACKUP=true
DATA_DIRECTORY=data
```

### Configuration Files

You can also use YAML configuration files. Copy `config.example.yaml` and customize:

```yaml
app:
  debug: false
  log_level: "INFO"
  max_questions_per_generation: 10

api:
  openai:
    model: "gpt-4o-mini"
    temperature: 0.7
    max_tokens: 2000

security:
  max_api_calls_per_minute: 60
  session_timeout_minutes: 60
```

### Security

- **API Keys**: Never commit API keys to version control
- **Environment Files**: `.env` files are automatically excluded from git
- **Validation**: Built-in API key format validation
- **Rate Limiting**: Configurable API rate limits
- **Security Scanning**: Built-in security validation tools

## Usage Guide

### Main Menu

When you run the application, you'll see the main menu:

```
AI-Powered Learning Companion
=============================

1. Generate Questions
2. Practice Mode
3. Test Mode
4. View Statistics
5. Manage Questions
6. Exit

Choose an option (1-6):
```

### 1. Generate Questions

Create new questions on any topic:

1. Enter your topic (e.g., "Python functions", "World War II", "Calculus")
2. Choose question types (MCQ, freeform, or both)
3. Specify number of questions
4. Review and edit generated questions
5. Save to your question bank

**Example Output:**
```
Topic: Python functions

Generated Question 1 (MCQ):
What is the correct syntax for defining a function in Python?

A) function myFunc():
B) def myFunc():
C) define myFunc():
D) create myFunc():

Correct Answer: B
```

### 2. Practice Mode

Adaptive learning with intelligent question selection:

- Questions are weighted by past performance
- Harder questions appear more frequently
- Immediate feedback and explanations
- Progress tracking and statistics

**Features:**
- Wrong answers increase question weight
- Correct answers decrease question weight
- AI evaluation for freeform answers
- Performance-based question selection

### 3. Test Mode

Formal testing with scoring:

- Random question selection without repetition
- No immediate feedback (test-like environment)
- Final score calculation
- Results saved with timestamp

### 4. View Statistics

Comprehensive performance analytics:

```
Statistics Overview:
==================
Total Questions: 45
Enabled Questions: 42
Total Attempts: 127
Overall Success Rate: 78.5%

Question Performance:
- Excellent (90%+): 15 questions
- Good (70-89%): 18 questions  
- Needs Work (<70%): 9 questions

Recent Activity:
- Last practice: 2024-11-19 14:30
- Questions practiced today: 8
- Current streak: 5 correct answers
```

### 5. Manage Questions

Question bank management:

- List all questions with metadata
- Enable/disable specific questions
- View individual question statistics
- Delete questions (with confirmation)

## CLI Tools

### Configuration Management

```bash
# Validate configuration
python scripts/config_cli.py validate --show-config

# Run security check
python scripts/config_cli.py security

# Show configuration info
python scripts/config_cli.py info

# Interactive setup
python scripts/config_cli.py setup
```

### Security Validation

```bash
# Quick security check
python scripts/config_cli.py security --quick

# Full security report
python scripts/config_cli.py security --output security_report.txt
```

## Development

### Project Structure

```
ubusin-SAE.3.5/
├── main.py                 # Application entry point
├── models.py               # Data models (Question, etc.)
├── quiz_manager.py         # Core quiz logic
├── llm_client.py          # OpenAI API integration
├── user_interface.py      # Menu and user interaction
├── file_manager.py        # Data persistence
├── config/                # Configuration management
│   ├── __init__.py
│   ├── api_security.py    # API key validation
│   ├── app_config.py      # Application configuration
│   ├── logging_config.py  # Logging setup
│   └── security_validator.py # Security scanning
├── scripts/               # Utility scripts
│   ├── setup_config.py    # Interactive setup
│   └── config_cli.py      # Configuration CLI
├── Prompts/               # AI prompts
│   └── prompts.py
├── Tests/                 # Test suite
│   ├── test_models.py
│   ├── test_quiz_manager.py
│   ├── test_file_manager.py
│   ├── test_llm_client.py
│   └── test_integration.py
├── data/                  # Data storage (created automatically)
│   ├── questions.json
│   ├── test_results.txt
│   └── backups/
├── requirements.txt       # Dependencies
├── .env.example          # Environment template
├── config.example.yaml   # Configuration template
└── .gitignore            # Git exclusions
```

### Running Tests

```bash
# Run all tests
python -m pytest

# Run with coverage
python -m pytest --cov=. --cov-report=html

# Run specific test file
python -m pytest Tests/test_models.py

# Run with verbose output
python -m pytest -v
```

### Type Checking

```bash
# Run mypy type checking
mypy .

# Check specific file
mypy models.py
```

### Code Quality

The project follows strict code quality standards:

- **PEP 8**: Code style compliance
- **Type Hints**: Complete type annotations
- **Docstrings**: Google-style documentation
- **Testing**: >95% test coverage
- **Security**: Automated security scanning

## API Reference

### Question Class

```python
@dataclass
class Question:
    """Represents a quiz question with metadata and statistics."""
    
    id: str
    topic: str
    question_text: str
    question_type: QuestionType
    created_at: datetime
    enabled: bool = True
    attempts: int = 0
    correct_answers: int = 0
    last_attempted: Optional[datetime] = None
    
    # MCQ specific fields
    options: Optional[List[str]] = None
    correct_answer: Optional[str] = None
    
    # Freeform specific fields
    reference_answer: Optional[str] = None
```

### QuizManager Class

```python
class QuizManager:
    """Manages quiz operations and question statistics."""
    
    def generate_questions(self, topic: str, count: int) -> List[Question]
    def get_practice_questions(self, count: int) -> List[Question]
    def evaluate_mcq_answer(self, question: Question, user_answer: str) -> bool
    async def evaluate_freeform_answer(self, question: Question, user_answer: str) -> Tuple[bool, str]
    def update_question_stats(self, question_id: str, is_correct: bool) -> None
    def get_question_statistics(self) -> Dict[str, Any]
```

### Configuration

```python
from config.app_config import get_config

# Get configuration instance
config = get_config()

# Access API settings
api_config = config.get_api_config("openai")
model = api_config["model"]

# Access security settings
max_calls = config.security.max_api_calls_per_minute
```

## Troubleshooting

### Common Issues

**1. OpenAI API Key Issues**
```bash
# Validate your API key
python scripts/config_cli.py validate

# Check API key format
Error: Invalid OpenAI API key format
Solution: Ensure key starts with 'sk-' and is the correct length
```

**2. Permission Errors**
```bash
# Fix file permissions (Unix/Linux)
chmod 600 .env

# Windows: Check file is not read-only
```

**3. Import Errors**
```bash
# Ensure virtual environment is activated
source venv/bin/activate  # Unix/Linux
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt
```

**4. Configuration Issues**
```bash
# Run configuration validation
python scripts/config_cli.py validate --show-config

# Reset configuration
python scripts/setup_config.py
```

### Error Messages

| Error | Cause | Solution |
|-------|-------|----------|
| `Invalid API key format` | Malformed OpenAI key | Check key starts with 'sk-' or 'sk-proj-' |
| `Rate limit exceeded` | Too many API calls | Wait or increase rate limits |
| `File not found: .env` | Missing environment file | Copy `.env.example` to `.env` |
| `Configuration validation failed` | Invalid config values | Run `config_cli.py validate` |

### Debug Mode

Enable debug mode for detailed logging:

```bash
# Set in .env file
DEBUG=true
LOG_LEVEL=DEBUG

# Or run with debug
python main.py --debug
```

### Performance Issues

**Slow Question Generation:**
- Check network connection to OpenAI
- Reduce `max_tokens` in configuration
- Enable caching in configuration

**Memory Usage:**
- Limit question cache size
- Reduce concurrent requests
- Enable garbage collection frequency

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes with proper tests
4. Run the test suite (`python -m pytest`)
5. Run type checking (`mypy .`)
6. Run security validation (`python scripts/config_cli.py security`)
7. Commit your changes (`git commit -m 'Add amazing feature'`)
8. Push to the branch (`git push origin feature/amazing-feature`)
9. Open a Pull Request

### Development Guidelines

- **Code Style**: Follow PEP 8
- **Type Hints**: All functions must have type hints
- **Testing**: Maintain >95% test coverage
- **Documentation**: Update docstrings and README
- **Security**: Run security validation before commits

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- **OpenAI**: For providing the GPT API that powers the question generation and evaluation
- **Python Community**: For the excellent libraries and tools
- **Contributors**: Thanks to all contributors who help improve this project

## Support

For support, please:

1. Check this README and documentation
2. Search existing [GitHub Issues](https://github.com/TuringCollegeSubmissions/ubusin-SAE.3.5/issues)
3. Run the built-in diagnostics: `python scripts/config_cli.py validate`
4. Create a new issue with details about your problem

## Changelog

### Version 1.0.0 (Current)
- Initial release with full functionality
- AI-powered question generation and evaluation
- Comprehensive testing suite
- Security validation and configuration management
- CLI tools for administration

---

**Happy Learning! 🚀**
