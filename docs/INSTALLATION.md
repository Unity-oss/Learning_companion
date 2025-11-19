# Installation and Configuration Guide

This guide provides detailed instructions for installing and configuring the AI-Powered Learning Companion application.

## Table of Contents

1. [System Requirements](#system-requirements)
2. [Installation Methods](#installation-methods)
3. [Configuration Setup](#configuration-setup)
4. [Verification](#verification)
5. [Troubleshooting](#troubleshooting)
6. [Advanced Configuration](#advanced-configuration)

## System Requirements

### Minimum Requirements
- **Python**: 3.9 or higher
- **Operating System**: Windows 10+, macOS 10.15+, or Linux
- **Memory**: 512 MB RAM
- **Storage**: 100 MB free disk space
- **Internet**: Required for AI API calls

### Recommended Requirements
- **Python**: 3.11 or higher
- **Memory**: 2 GB RAM
- **Storage**: 1 GB free disk space
- **Internet**: Broadband connection for optimal AI response times

### Dependencies
The application requires several Python packages, all listed in `requirements.txt`:

```
openai>=1.0.0          # OpenAI GPT API integration
pydantic>=2.0.0        # Data validation
python-dotenv>=1.0.0   # Environment variables
PyYAML>=6.0           # Configuration files
requests>=2.31.0       # HTTP requests
pandas>=2.0.0         # Data analysis
numpy>=1.24.0         # Numerical operations
pytest>=7.0.0         # Testing framework
mypy>=1.0.0           # Type checking
```

## Installation Methods

### Method 1: Git Clone (Recommended)

This method is recommended for development and getting the latest features.

```bash
# Clone the repository
git clone https://github.com/TuringCollegeSubmissions/ubusin-SAE.3.5.git
cd ubusin-SAE.3.5

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Method 2: Download ZIP

If you don't have Git installed:

1. Go to [GitHub repository](https://github.com/TuringCollegeSubmissions/ubusin-SAE.3.5)
2. Click "Code" → "Download ZIP"
3. Extract the ZIP file
4. Open terminal/command prompt in extracted folder
5. Follow virtual environment and dependency installation steps from Method 1

### Method 3: Development Installation

For developers who want to make changes:

```bash
# Clone with development branch
git clone -b develop https://github.com/TuringCollegeSubmissions/ubusin-SAE.3.5.git
cd ubusin-SAE.3.5

# Create virtual environment
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Install in development mode with test dependencies
pip install -r requirements.txt
pip install -e .

# Install additional development tools
pip install black isort flake8 pre-commit
```

## Configuration Setup

### Automated Setup (Recommended)

The application includes an interactive setup script:

```bash
python scripts/setup_config.py
```

This script will:
1. Create `.env` file from template
2. Guide you through API key configuration
3. Set up basic application settings
4. Create required directories
5. Run security validation
6. Generate configuration report

### Manual Setup

If you prefer manual configuration:

#### 1. Environment Variables

```bash
# Copy the environment template
cp .env.example .env

# Edit .env file with your settings
# Windows:
notepad .env
# macOS/Linux:
nano .env
```

Required variables in `.env`:
```env
# Required - OpenAI API Key
OPENAI_API_KEY=your_openai_api_key_here

# Optional but recommended
OPENAI_MODEL=gpt-4o-mini
OPENAI_MAX_TOKENS=2000
OPENAI_TEMPERATURE=0.7
DEBUG=false
LOG_LEVEL=INFO
AUTO_BACKUP=true
```

#### 2. OpenAI API Key Setup

**Getting an API Key:**
1. Go to [OpenAI Platform](https://platform.openai.com/)
2. Sign up or log in to your account
3. Navigate to "API Keys" section
4. Click "Create new secret key"
5. Copy the key (starts with `sk-` or `sk-proj-`)
6. Add it to your `.env` file

**Key Formats:**
- Personal keys: `sk-...` (48 characters)
- Project keys: `sk-proj-...` (longer)

#### 3. Configuration File (Optional)

For advanced configuration, create `config.yaml`:

```bash
# Copy configuration template
cp config.example.yaml config.yaml

# Edit configuration
# Windows:
notepad config.yaml
# macOS/Linux:
nano config.yaml
```

Example `config.yaml`:
```yaml
app:
  name: "My Learning Companion"
  debug: false
  log_level: "INFO"
  max_questions_per_generation: 10

api:
  openai:
    model: "gpt-4o-mini"
    temperature: 0.7
    timeout: 30

security:
  max_api_calls_per_minute: 60
  session_timeout_minutes: 60

database:
  auto_backup: true
  backup_retention_days: 30
```

## Verification

### 1. Configuration Validation

```bash
# Validate configuration
python scripts/config_cli.py validate

# Show current configuration (masked)
python scripts/config_cli.py validate --show-config

# Get configuration information
python scripts/config_cli.py info
```

Expected output:
```
✅ Configuration loaded successfully
✅ OpenAI API key format is valid
```

### 2. Security Check

```bash
# Quick security check
python scripts/config_cli.py security --quick

# Full security report
python scripts/config_cli.py security
```

Expected output:
```
✅ No critical security issues found
```

### 3. Test Installation

```bash
# Run basic functionality test
python -c "
from quiz_manager import QuizManager
from file_manager import FileManager
from llm_client import LLMClient

try:
    fm = FileManager()
    llm = LLMClient()
    qm = QuizManager(fm, llm)
    print('✅ Installation successful!')
    print('✅ All modules loaded correctly')
except Exception as e:
    print(f'❌ Installation issue: {e}')
"
```

### 4. Run Application

```bash
# Start the application
python main.py
```

You should see the main menu:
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

### 5. Run Tests

```bash
# Run full test suite
python -m pytest

# Run with coverage
python -m pytest --cov=. --cov-report=html

# Run specific test
python -m pytest Tests/test_models.py -v
```

Expected output:
```
========================= test session starts =========================
collected 21 items

Tests/test_models.py::test_question_creation PASSED
Tests/test_models.py::test_question_validation PASSED
...
========================= 21 passed in 2.34s =========================
```

## Troubleshooting

### Common Installation Issues

#### 1. Python Version Issues

**Problem:** `python` command not found or wrong version
```bash
# Check Python version
python --version
# Should show Python 3.9+ 

# If not found, try:
python3 --version
py --version  # Windows
```

**Solution:**
- Install Python 3.9+ from [python.org](https://python.org)
- On Windows, use `py -3.9` instead of `python`
- On macOS, install via Homebrew: `brew install python@3.11`

#### 2. Virtual Environment Issues

**Problem:** Virtual environment activation fails
```bash
# Windows PowerShell execution policy error
Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

# Alternative activation methods
# Windows:
venv\Scripts\activate.bat  # Command Prompt
venv\Scripts\Activate.ps1  # PowerShell

# macOS/Linux:
source venv/bin/activate
```

#### 3. Dependency Installation Issues

**Problem:** Package installation fails
```bash
# Upgrade pip first
python -m pip install --upgrade pip

# Install with verbose output
pip install -r requirements.txt -v

# If specific package fails, install individually
pip install openai
pip install pydantic
```

**Common Solutions:**
- Ensure you're in activated virtual environment
- Check internet connection
- Try different package index: `pip install -i https://pypi.org/simple/ -r requirements.txt`

#### 4. Permission Issues

**Problem:** Permission denied errors

**Windows:**
```cmd
# Run as Administrator or check antivirus
# Exclude project folder from antivirus scanning
```

**macOS/Linux:**
```bash
# Check file permissions
ls -la

# Fix permissions if needed
chmod 755 scripts/*.py
chmod 600 .env
```

### Configuration Issues

#### 1. API Key Problems

**Problem:** Invalid API key format
```bash
# Validate key format
python scripts/config_cli.py validate
```

**Solutions:**
- Ensure key starts with `sk-` or `sk-proj-`
- Check for extra spaces or characters
- Regenerate key from OpenAI dashboard

#### 2. Environment File Issues

**Problem:** `.env` file not loaded
```bash
# Check if file exists
ls -la .env

# Check file contents (safely)
python -c "
import os
from dotenv import load_dotenv
load_dotenv()
print('API Key configured:', bool(os.getenv('OPENAI_API_KEY')))
"
```

**Solutions:**
- Ensure `.env` file is in project root
- Check file encoding (should be UTF-8)
- Verify no extra extensions (`.env.txt`)

#### 3. Configuration Validation Errors

**Problem:** Configuration validation fails
```bash
# Get detailed error information
python scripts/config_cli.py validate --show-config
```

**Common Issues:**
- Invalid numeric values (negative numbers)
- Missing required fields
- Incorrect file paths
- Invalid model names

### Runtime Issues

#### 1. Network Connection Errors

**Problem:** Cannot connect to OpenAI API
```python
# Test connection
python -c "
import requests
response = requests.get('https://api.openai.com/v1/models', 
                       headers={'Authorization': 'Bearer your_key_here'})
print('Status:', response.status_code)
"
```

**Solutions:**
- Check internet connection
- Verify firewall settings
- Check proxy configuration
- Validate API key is active

#### 2. File Permission Errors

**Problem:** Cannot read/write data files
```bash
# Check data directory permissions
ls -la data/

# Create data directory if missing
mkdir -p data/backups
chmod 755 data
chmod 644 data/*.json
```

#### 3. Memory Issues

**Problem:** Application runs out of memory
```bash
# Monitor memory usage
python -c "
import psutil
print(f'Available memory: {psutil.virtual_memory().available / 1024**3:.1f} GB')
"
```

**Solutions:**
- Reduce `cache_size_mb` in configuration
- Lower `max_concurrent_requests`
- Reduce `max_tokens` for API calls

## Advanced Configuration

### Development Environment

```bash
# Install development dependencies
pip install black isort mypy flake8 pre-commit pytest-cov

# Set up pre-commit hooks
pre-commit install

# Run code formatting
black .
isort .

# Run type checking
mypy .

# Run linting
flake8 .
```

### Production Deployment

```bash
# Create production environment file
cp .env.example .env.production

# Edit production settings
# Set DEBUG=false
# Set LOG_LEVEL=INFO
# Configure secure file permissions

# Set file permissions (Unix/Linux)
chmod 600 .env.production
chmod 755 scripts/*.py
chmod -R 755 data/
```

### Custom Configuration Locations

```bash
# Use custom configuration file
python main.py --config custom_config.yaml

# Use custom data directory
DATA_DIRECTORY=~/learning_data python main.py

# Use different environment file
cp .env.production .env
python main.py
```

### Integration with CI/CD

```yaml
# Example GitHub Actions workflow
name: Test Application
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
    - uses: actions/checkout@v3
    - name: Set up Python
      uses: actions/setup-python@v4
      with:
        python-version: '3.11'
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
    - name: Run tests
      run: |
        python -m pytest --cov=.
    - name: Security check
      run: |
        python scripts/config_cli.py security --quick
```

### Docker Deployment

```dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
RUN python scripts/config_cli.py security --quick

CMD ["python", "main.py"]
```

## Next Steps

After successful installation:

1. **Learn the Interface**: Start with `python main.py` and explore the menus
2. **Generate Your First Questions**: Try the "Generate Questions" option
3. **Practice**: Use Practice Mode to test the adaptive learning
4. **Review Documentation**: Read the [API Documentation](docs/API_DOCUMENTATION.md)
5. **Join Community**: Check GitHub issues for support and features

For additional help:
- Check the [README](README.md) for usage examples
- Review [API Documentation](docs/API_DOCUMENTATION.md) for development
- Search [GitHub Issues](https://github.com/TuringCollegeSubmissions/ubusin-SAE.3.5/issues) for solutions
- Run `python scripts/config_cli.py validate` for configuration help

**Happy Learning! 🚀**