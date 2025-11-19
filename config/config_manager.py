"""
Configuration management for the AI-Powered Learning Companion.

This module handles secure loading of environment variables and application settings
with proper validation and defaults.
"""

import os
from pathlib import Path
from typing import Any, Dict, Optional
from dataclasses import dataclass

from config.logging_config import get_logger

logger = get_logger(__name__)


@dataclass
class APIConfig:
    """Configuration for LLM API settings."""
    api_key: Optional[str]
    model: str
    max_tokens: int
    temperature: float
    timeout: int
    max_retries: int
    retry_delay: float


@dataclass
class AppConfig:
    """Configuration for application settings."""
    log_level: str
    auto_save: bool
    data_directory: str
    backup_retention_days: int
    max_questions_per_generation: int
    default_practice_questions: int
    default_test_questions: int


class ConfigManager:
    """
    Manages application configuration from environment variables and defaults.
    
    Provides secure access to API keys and other sensitive configuration
    while ensuring proper defaults are available.
    """
    
    def __init__(self, env_file: str = ".env"):
        """
        Initialize configuration manager.
        
        Args:
            env_file: Path to environment file (optional)
        """
        self.env_file = Path(env_file)
        self._load_env_file()
        
        # Load and validate configuration
        self.api_config = self._load_api_config()
        self.app_config = self._load_app_config()
        
        logger.info("Configuration loaded successfully")
        
        # Log configuration status (without sensitive data)
        self._log_config_status()
    
    def _load_env_file(self) -> None:
        """Load environment variables from .env file if it exists."""
        if not self.env_file.exists():
            logger.info(f"Environment file {self.env_file} not found, using system environment variables")
            return
        
        try:
            with open(self.env_file, 'r', encoding='utf-8') as f:
                for line_num, line in enumerate(f, 1):
                    line = line.strip()
                    
                    # Skip empty lines and comments
                    if not line or line.startswith('#'):
                        continue
                    
                    # Parse key=value pairs
                    if '=' in line:
                        key, value = line.split('=', 1)
                        key = key.strip()
                        value = value.strip()
                        
                        # Remove quotes if present
                        if value.startswith('"') and value.endswith('"'):
                            value = value[1:-1]
                        elif value.startswith("'") and value.endswith("'"):
                            value = value[1:-1]
                        
                        # Set environment variable if not already set
                        if key not in os.environ:
                            os.environ[key] = value
                    else:
                        logger.warning(f"Invalid line {line_num} in {self.env_file}: {line}")
            
            logger.info(f"Loaded environment variables from {self.env_file}")
            
        except Exception as e:
            logger.error(f"Failed to load environment file {self.env_file}: {e}")
    
    def _load_api_config(self) -> APIConfig:
        """Load and validate API configuration."""
        return APIConfig(
            api_key=os.getenv("OPENAI_API_KEY"),
            model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"),
            max_tokens=self._get_int_env("OPENAI_MAX_TOKENS", 2000),
            temperature=self._get_float_env("OPENAI_TEMPERATURE", 0.7),
            timeout=self._get_int_env("API_TIMEOUT", 30),
            max_retries=self._get_int_env("MAX_RETRIES", 3),
            retry_delay=self._get_float_env("RETRY_DELAY", 1.0)
        )
    
    def _load_app_config(self) -> AppConfig:
        """Load and validate application configuration."""
        return AppConfig(
            log_level=os.getenv("LOG_LEVEL", "INFO"),
            auto_save=self._get_bool_env("AUTO_SAVE", True),
            data_directory=os.getenv("DATA_DIRECTORY", "data"),
            backup_retention_days=self._get_int_env("BACKUP_RETENTION_DAYS", 30),
            max_questions_per_generation=self._get_int_env("MAX_QUESTIONS_PER_GENERATION", 10),
            default_practice_questions=self._get_int_env("DEFAULT_PRACTICE_QUESTIONS", 10),
            default_test_questions=self._get_int_env("DEFAULT_TEST_QUESTIONS", 5)
        )
    
    def _get_int_env(self, key: str, default: int) -> int:
        """Get integer value from environment with fallback to default."""
        try:
            value = os.getenv(key)
            return int(value) if value is not None else default
        except ValueError:
            logger.warning(f"Invalid integer value for {key}, using default: {default}")
            return default
    
    def _get_float_env(self, key: str, default: float) -> float:
        """Get float value from environment with fallback to default."""
        try:
            value = os.getenv(key)
            return float(value) if value is not None else default
        except ValueError:
            logger.warning(f"Invalid float value for {key}, using default: {default}")
            return default
    
    def _get_bool_env(self, key: str, default: bool) -> bool:
        """Get boolean value from environment with fallback to default."""
        value = os.getenv(key)
        if value is None:
            return default
        
        return value.lower() in ('true', '1', 'yes', 'on')
    
    def _log_config_status(self) -> None:
        """Log configuration status without sensitive information."""
        logger.info("Configuration Status:")
        logger.info(f"  API Key: {'✓ Set' if self.api_config.api_key else '✗ Not set'}")
        logger.info(f"  Model: {self.api_config.model}")
        logger.info(f"  Data Directory: {self.app_config.data_directory}")
        logger.info(f"  Auto Save: {self.app_config.auto_save}")
        logger.info(f"  Log Level: {self.app_config.log_level}")
        
        if not self.api_config.api_key:
            logger.warning("No API key found! Set OPENAI_API_KEY environment variable or create .env file")
    
    def validate_api_config(self) -> tuple[bool, str]:
        """
        Validate API configuration for completeness.
        
        Returns:
            Tuple of (is_valid, error_message)
        """
        if not self.api_config.api_key:
            return False, "OpenAI API key is not set. Set OPENAI_API_KEY environment variable."
        
        if not self.api_config.api_key.startswith('sk-'):
            return False, "OpenAI API key appears to be invalid (should start with 'sk-')."
        
        if self.api_config.max_tokens < 100:
            return False, "max_tokens must be at least 100."
        
        if not (0.0 <= self.api_config.temperature <= 2.0):
            return False, "temperature must be between 0.0 and 2.0."
        
        if self.api_config.timeout < 5:
            return False, "API timeout must be at least 5 seconds."
        
        return True, "API configuration is valid."
    
    def get_api_config_dict(self) -> Dict[str, Any]:
        """
        Get API configuration as dictionary for LLM client initialization.
        
        Returns:
            Dictionary with API configuration parameters
        """
        return {
            'api_key': self.api_config.api_key,
            'model': self.api_config.model,
            'max_retries': self.api_config.max_retries,
            'retry_delay': self.api_config.retry_delay,
            'timeout': self.api_config.timeout
        }
    
    def get_app_config_dict(self) -> Dict[str, Any]:
        """
        Get application configuration as dictionary.
        
        Returns:
            Dictionary with application configuration
        """
        return {
            'auto_save': self.app_config.auto_save,
            'data_directory': self.app_config.data_directory,
            'backup_retention_days': self.app_config.backup_retention_days,
            'max_questions_per_generation': self.app_config.max_questions_per_generation,
            'default_practice_questions': self.app_config.default_practice_questions,
            'default_test_questions': self.app_config.default_test_questions
        }
    
    def create_sample_env_file(self, force: bool = False) -> bool:
        """
        Create a sample .env file with current configuration.
        
        Args:
            force: Overwrite existing file if True
            
        Returns:
            True if file created successfully, False otherwise
        """
        target_file = Path(".env.sample")
        
        if target_file.exists() and not force:
            logger.warning(f"File {target_file} already exists. Use force=True to overwrite.")
            return False
        
        try:
            sample_content = f"""# AI-Powered Learning Companion - Environment Variables
# Copy this file to .env and fill in your actual values

# OpenAI API Configuration
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL={self.api_config.model}
OPENAI_MAX_TOKENS={self.api_config.max_tokens}
OPENAI_TEMPERATURE={self.api_config.temperature}

# Application Configuration
LOG_LEVEL={self.app_config.log_level}
AUTO_SAVE={str(self.app_config.auto_save).lower()}
MAX_QUESTIONS_PER_GENERATION={self.app_config.max_questions_per_generation}
DEFAULT_PRACTICE_QUESTIONS={self.app_config.default_practice_questions}
DEFAULT_TEST_QUESTIONS={self.app_config.default_test_questions}

# File Paths
DATA_DIRECTORY={self.app_config.data_directory}
BACKUP_RETENTION_DAYS={self.app_config.backup_retention_days}

# Security Settings
API_TIMEOUT={self.api_config.timeout}
MAX_RETRIES={self.api_config.max_retries}
RETRY_DELAY={self.api_config.retry_delay}
"""
            
            with open(target_file, 'w', encoding='utf-8') as f:
                f.write(sample_content)
            
            logger.info(f"Created sample environment file: {target_file}")
            return True
            
        except Exception as e:
            logger.error(f"Failed to create sample environment file: {e}")
            return False


# Global configuration instance
config_manager = ConfigManager()


def get_config() -> ConfigManager:
    """Get the global configuration manager instance."""
    return config_manager


def get_api_config() -> APIConfig:
    """Get API configuration."""
    return config_manager.api_config


def get_app_config() -> AppConfig:
    """Get application configuration."""
    return config_manager.app_config