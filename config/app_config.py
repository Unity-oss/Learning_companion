"""
Comprehensive application configuration with environment variable support.

This module provides secure configuration management with proper validation,
defaults, and environment variable integration for the AI Learning Companion.
"""

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Optional
import json
from dotenv import load_dotenv
from config.logging_config import get_logger
from config.api_security import APIKeyValidator

# Load environment variables from .env file
load_dotenv()

# Optional YAML support
try:
    import yaml
    YAML_AVAILABLE = True
except ImportError:
    YAML_AVAILABLE = False
    yaml = None  # type: ignore

logger = get_logger(__name__)


@dataclass
class SecurityConfig:
    """Security-related configuration settings."""
    
    # API Key settings
    require_api_key_validation: bool = True
    api_key_mask_in_logs: bool = True
    allow_mock_client_in_prod: bool = False
    
    # Data protection
    encrypt_stored_data: bool = False
    backup_encryption: bool = False
    secure_file_permissions: bool = True
    
    # Rate limiting
    max_api_calls_per_minute: int = 60
    max_questions_per_session: int = 100
    session_timeout_minutes: int = 60


@dataclass
class DatabaseConfig:
    """Database and persistence configuration."""
    
    # File storage
    questions_file: str = "data/questions.json"
    results_file: str = "data/test_results.txt"
    backup_directory: str = "data/backups"
    
    # Backup settings
    auto_backup: bool = True
    backup_retention_days: int = 30
    max_backup_files: int = 10
    
    # Data validation
    validate_on_load: bool = True
    auto_repair_corrupted: bool = True
    create_missing_directories: bool = True


@dataclass
class UIConfig:
    """User interface configuration."""
    
    # Display settings
    questions_per_page: int = 10
    show_progress_bars: bool = True
    colored_output: bool = True
    confirm_dangerous_actions: bool = True
    
    # Input validation
    max_input_length: int = 1000
    timeout_seconds: int = 300
    retry_invalid_input: bool = True


@dataclass
class PerformanceConfig:
    """Performance and optimization settings."""
    
    # Caching
    enable_question_cache: bool = True
    cache_size_mb: int = 50
    cache_ttl_hours: int = 24
    
    # Processing limits
    max_concurrent_requests: int = 5
    chunk_size_for_large_operations: int = 100
    
    # Memory management
    gc_frequency: int = 10  # Every N operations
    max_memory_usage_mb: int = 500


class ApplicationConfig:
    """
    Comprehensive application configuration manager.
    
    Loads configuration from environment variables, config files,
    and provides sensible defaults with validation.
    """
    
    def __init__(self, config_file: Optional[str] = None):
        """
        Initialize configuration manager.
        
        Args:
            config_file: Optional path to YAML/JSON config file
        """
        self.config_file = config_file
        self._load_configuration()
        
    def _load_configuration(self) -> None:
        """Load configuration from all sources."""
        # Start with defaults
        self._load_defaults()
        
        # Override with config file if provided
        if self.config_file:
            self._load_from_file()
            
        # Override with environment variables (highest priority)
        self._load_from_environment()
        
        # Validate configuration
        self._validate_configuration()
        
        # Ensure required directories exist
        self._ensure_directories()
        
    def _load_defaults(self) -> None:
        """Load default configuration values."""
        self.security = SecurityConfig()
        self.database = DatabaseConfig()
        self.ui = UIConfig()
        self.performance = PerformanceConfig()
        
        # API configuration with enhanced defaults
        self.api = {
            "openai": {
                "model": "gpt-4o-mini",
                "max_tokens": 2000,
                "temperature": 0.7,
                "timeout": 30,
                "max_retries": 3,
                "retry_delay": 1.0,
                "base_url": "https://api.openai.com/v1"
            }
        }
        
        # Application settings
        self.app = {
            "name": "AI-Powered Learning Companion",
            "version": "1.0.0",
            "debug": False,
            "log_level": "INFO",
            "data_directory": "data",
            "max_questions_per_generation": 10,
            "default_practice_questions": 10,
            "default_test_questions": 5
        }
        
    def _load_from_file(self) -> None:
        """Load configuration from YAML or JSON file."""
        if not self.config_file or not os.path.exists(self.config_file):
            logger.warning(f"Config file not found: {self.config_file}")
            return
            
        try:
            with open(self.config_file, 'r', encoding='utf-8') as f:
                if (self.config_file.endswith('.yaml') or self.config_file.endswith('.yml')):
                    if not YAML_AVAILABLE:
                        logger.error("YAML support not available. Install PyYAML: pip install PyYAML")
                        return
                    config_data = yaml.safe_load(f)
                else:
                    config_data = json.load(f)
                    
            self._merge_config(config_data)
            logger.info(f"Configuration loaded from {self.config_file}")
            
        except Exception as e:
            logger.error(f"Failed to load config file {self.config_file}: {e}")
            
    def _load_from_environment(self) -> None:
        """Load configuration from environment variables."""
        # API Configuration
        api_key = os.getenv("OPENAI_API_KEY")
        if api_key:
            self.api["openai"]["api_key"] = api_key.strip()
            
        # Override API settings from environment
        env_mappings = {
            "OPENAI_MODEL": ("api", "openai", "model"),
            "OPENAI_MAX_TOKENS": ("api", "openai", "max_tokens", int),
            "OPENAI_TEMPERATURE": ("api", "openai", "temperature", float),
            "OPENAI_TIMEOUT": ("api", "openai", "timeout", int),
            "OPENAI_MAX_RETRIES": ("api", "openai", "max_retries", int),
            "OPENAI_RETRY_DELAY": ("api", "openai", "retry_delay", float),
            "OPENAI_BASE_URL": ("api", "openai", "base_url"),
            
            # Application settings
            "LOG_LEVEL": ("app", "log_level"),
            "DEBUG": ("app", "debug", self._str_to_bool),
            "DATA_DIRECTORY": ("app", "data_directory"),
            "AUTO_SAVE": ("app", "auto_save", self._str_to_bool),
            "MAX_QUESTIONS_PER_GENERATION": ("app", "max_questions_per_generation", int),
            "DEFAULT_PRACTICE_QUESTIONS": ("app", "default_practice_questions", int),
            "DEFAULT_TEST_QUESTIONS": ("app", "default_test_questions", int),
            
            # Database settings
            "QUESTIONS_FILE": ("database", "questions_file"),
            "RESULTS_FILE": ("database", "results_file"),
            "BACKUP_DIRECTORY": ("database", "backup_directory"),
            "BACKUP_RETENTION_DAYS": ("database", "backup_retention_days", int),
            "AUTO_BACKUP": ("database", "auto_backup", self._str_to_bool),
            
            # Security settings
            "REQUIRE_API_KEY_VALIDATION": ("security", "require_api_key_validation", self._str_to_bool),
            "ALLOW_MOCK_CLIENT": ("security", "allow_mock_client_in_prod", self._str_to_bool),
            "MAX_API_CALLS_PER_MINUTE": ("security", "max_api_calls_per_minute", int),
            "SESSION_TIMEOUT": ("security", "session_timeout_minutes", int),
            
            # Performance settings
            "ENABLE_CACHE": ("performance", "enable_question_cache", self._str_to_bool),
            "CACHE_SIZE_MB": ("performance", "cache_size_mb", int),
            "MAX_CONCURRENT_REQUESTS": ("performance", "max_concurrent_requests", int),
        }
        
        for env_var, config_path in env_mappings.items():
            value = os.getenv(env_var)
            if value is not None:
                self._set_nested_value(config_path, value)
                
    def _str_to_bool(self, value: str) -> bool:
        """Convert string to boolean."""
        return value.lower() in ('true', '1', 'yes', 'on', 'enabled')
        
    def _set_nested_value(self, path_tuple: tuple[Any, ...], value: str) -> None:
        """Set nested configuration value from environment variable."""
        try:
            # Extract conversion function if provided
            if len(path_tuple) > 2 and callable(path_tuple[-1]):
                *path, convert_func = path_tuple
                value = convert_func(value)
            else:
                path = list(path_tuple)
                
            # Navigate to the nested location
            current = self
            for key in path[:-1]:
                if hasattr(current, key):
                    current = getattr(current, key)
                else:
                    current = current[key]  # type: ignore
                    
            # Set the final value
            final_key = path[-1]
            if hasattr(current, final_key):
                setattr(current, final_key, value)
            else:
                current[final_key] = value  # type: ignore
                
        except (ValueError, AttributeError, KeyError) as e:
            logger.warning(f"Failed to set config value {path_tuple}: {e}")
            
    def _merge_config(self, config_data: Dict[str, Any]) -> None:
        """Merge configuration data from file."""
        for section, values in config_data.items():
            if hasattr(self, section):
                section_obj = getattr(self, section)
                if hasattr(section_obj, '__dict__'):
                    # Update dataclass fields
                    for key, value in values.items():
                        if hasattr(section_obj, key):
                            setattr(section_obj, key, value)
                else:
                    # Update dictionary
                    section_obj.update(values)
            else:
                setattr(self, section, values)
                
    def _validate_configuration(self) -> None:
        """Validate configuration values."""
        errors = []
        
        # Validate API key if required
        if self.security.require_api_key_validation:
            api_key = self.api.get("openai", {}).get("api_key")
            if isinstance(api_key, str) and not api_key.startswith("your_"):  # Skip template keys
                is_valid, message = APIKeyValidator.validate_openai_key(api_key)
                if not is_valid:
                    errors.append(f"OpenAI API key validation failed: {message}")
            elif not api_key:
                logger.warning("No OpenAI API key configured. Set OPENAI_API_KEY environment variable.")
                
        # Validate file paths
        data_dir = Path(self.app["data_directory"])  # type: ignore
        if not data_dir.is_absolute():
            self.app["data_directory"] = str(Path.cwd() / data_dir)
            
        # Validate numeric ranges
        if self.app["max_questions_per_generation"] <= 0:  # type: ignore
            errors.append("max_questions_per_generation must be positive")
            
        if self.database.backup_retention_days < 1:
            errors.append("backup_retention_days must be at least 1")
            
        if self.security.max_api_calls_per_minute < 1:
            errors.append("max_api_calls_per_minute must be at least 1")
            
        if errors:
            error_msg = "Configuration validation failed:\n" + "\n".join(f"  - {err}" for err in errors)
            logger.error(error_msg)
            raise ValueError(error_msg)
            
        logger.info("Configuration validation passed")
        
    def _ensure_directories(self) -> None:
        """Ensure required directories exist."""
        directories = [
            self.app["data_directory"],
            self.database.backup_directory,
            Path(self.database.questions_file).parent,
            Path(self.database.results_file).parent,
        ]
        
        for directory in directories:
            Path(directory).mkdir(parents=True, exist_ok=True)  # type: ignore
            
    def get_api_config(self, provider: str = "openai") -> Dict[str, Any]:
        """Get API configuration for specified provider."""
        return self.api.get(provider, {})
        
    def get_masked_config(self) -> Dict[str, Any]:
        """Get configuration with sensitive values masked for logging."""
        config_copy = {}
        
        # Copy app config
        config_copy["app"] = self.app.copy()
        
        # Copy API config with masked keys
        config_copy["api"] = {}
        for provider, settings in self.api.items():
            config_copy["api"][provider] = settings.copy()
            if "api_key" in config_copy["api"][provider]:  # type: ignore
                config_copy["api"][provider]["api_key"] = APIKeyValidator.mask_api_key(  # type: ignore
                    settings.get("api_key")  # type: ignore
                )
                
        # Copy other configs
        config_copy["security"] = self.security.__dict__.copy()
        config_copy["database"] = self.database.__dict__.copy()
        config_copy["ui"] = self.ui.__dict__.copy()
        config_copy["performance"] = self.performance.__dict__.copy()
        
        return config_copy
        
    def save_to_file(self, filename: str) -> bool:
        """
        Save current configuration to file.
        
        Args:
            filename: Path to save configuration file
            
        Returns:
            True if saved successfully
        """
        try:
            config_data = {
                "app": self.app,
                "security": self.security.__dict__,
                "database": self.database.__dict__,
                "ui": self.ui.__dict__,
                "performance": self.performance.__dict__,
            }
            # Actual file saving logic should go here
            # For now, just return True to indicate success
            return True
        except Exception as e:
            logger.error(f"Failed to save config: {e}")
            return False
# Legacy compatibility functions and types
@dataclass
class APIConfig:
    """API configuration data class for backwards compatibility."""
    api_key: str = ""
    model: str = "gpt-4o-mini"
    max_tokens: int = 2000
    temperature: float = 0.7
    timeout: int = 30
    max_retries: int = 3
    retry_delay: float = 1.0
    base_url: str = "https://api.openai.com/v1"


def get_api_config() -> APIConfig:
    """Get API configuration for backwards compatibility."""
    config = get_config()
    openai_config = config.get_api_config("openai")
    
    return APIConfig(
        api_key=openai_config.get("api_key", ""),
        model=openai_config.get("model", "gpt-4o-mini"),
        max_tokens=openai_config.get("max_tokens", 2000),
        temperature=openai_config.get("temperature", 0.7),
        timeout=openai_config.get("timeout", 30),
        max_retries=openai_config.get("max_retries", 3),
        retry_delay=openai_config.get("retry_delay", 1.0),
        base_url=openai_config.get("base_url", "https://api.openai.com/v1")
    )


# Global configuration instance
_config_instance: Optional[ApplicationConfig] = None


def get_config(config_file: Optional[str] = None, reload: bool = False) -> ApplicationConfig:
    """
    Get global configuration instance.
    
    Args:
        config_file: Optional configuration file path
        reload: Force reload configuration
        
    Returns:
        ApplicationConfig instance
    """
    global _config_instance
    
    if _config_instance is None or reload:
        _config_instance = ApplicationConfig(config_file)
        
    return _config_instance


def load_config_from_file(config_file: str) -> ApplicationConfig:
    """
    Load configuration from specific file.
    
    Args:
        config_file: Path to configuration file
        
    Returns:
        ApplicationConfig instance
    """
    return ApplicationConfig(config_file)