"""
API key validation and security utilities for the AI-Powered Learning Companion.

This module provides secure validation and handling of API keys with proper
error messages and security best practices.
"""

import os
import re
from typing import Optional, Tuple

from config.logging_config import get_logger

logger = get_logger(__name__)


class APIKeyValidator:
    """Validator for API keys with security best practices."""

    # Patterns for OpenAI API keys (legacy and project-based formats)
    OPENAI_KEY_PATTERNS = [
        re.compile(r"^sk-[a-zA-Z0-9]{48}$"),           # Legacy format
        re.compile(r"^sk-proj-[a-zA-Z0-9_-]{120,}$"),  # Project-based format
    ]

    @classmethod
    def validate_openai_key(cls, api_key: Optional[str]) -> Tuple[bool, str]:
        """
        Validate OpenAI API key format and basic security.

        Args:
            api_key: API key to validate

        Returns:
            Tuple of (is_valid, error_message)
        """
        if not api_key:
            return False, "API key is required"
        
        # Type check - api_key is truthy here so we can safely check type
        if not isinstance(api_key, str):
            return False, "API key must be a string"

        # Check for obvious placeholder values
        placeholder_patterns = [
            "your_api_key_here",
            "your_openai_api_key_here",
            "sk-xxxxxxx",
            "placeholder",
            "test_key",
            "fake_key",
        ]

        if api_key.lower() in placeholder_patterns:
            return False, "API key appears to be a placeholder value"

        # Check basic format
        if not api_key.startswith("sk-"):
            return False, "OpenAI API key must start with 'sk-'"

        # Check length (OpenAI keys are typically 51+ characters)
        if len(api_key) < 50:
            return False, "OpenAI API key appears too short"

        # Check for valid characters using updated patterns
        format_valid = False
        for pattern in cls.OPENAI_KEY_PATTERNS:
            if pattern.match(api_key):
                format_valid = True
                break
                
        if not format_valid:
            return False, "API key format is invalid (expected sk-... or sk-proj-... format)"

        return True, "API key format is valid"

    @classmethod
    def mask_api_key(cls, api_key: Optional[str]) -> str:
        """
        Mask API key for safe logging.

        Args:
            api_key: API key to mask

        Returns:
            Masked API key string
        """
        if not api_key:
            return "None"

        if len(api_key) < 10:
            return "*" * len(api_key)

        # Show first 7 and last 4 characters
        return f"{api_key[:7]}...{api_key[-4:]}"

    @classmethod
    def load_api_key_from_env(
        cls, env_var: str = "OPENAI_API_KEY"
    ) -> Tuple[bool, Optional[str], str]:
        """
        Load and validate API key from environment variable.

        Args:
            env_var: Environment variable name

        Returns:
            Tuple of (success, api_key, message)
        """
        api_key = os.getenv(env_var)

        if not api_key:
            message = f"Environment variable {env_var} is not set"
            logger.warning(message)
            return False, None, message

        is_valid, error_msg = cls.validate_openai_key(api_key)

        if is_valid:
            logger.info(
                f"Valid API key loaded from {env_var}: {cls.mask_api_key(api_key)}"
            )
            return True, api_key, "API key loaded successfully"
        else:
            logger.error(f"Invalid API key in {env_var}: {error_msg}")
            return False, None, f"Invalid API key: {error_msg}"


class SecurityHelper:
    """Security utilities for safe handling of sensitive data."""

    @staticmethod
    def check_env_file_security() -> Tuple[bool, list[str]]:
        """
        Check if .env file has appropriate security settings.

        Returns:
            Tuple of (is_secure, warnings_list)
        """
        warnings = []
        env_file = ".env"

        if not os.path.exists(env_file):
            return True, []  # No file, no security concern

        try:
            # Check file permissions (Unix-like systems)
            import stat

            file_stat = os.stat(env_file)
            file_mode = stat.filemode(file_stat.st_mode)

            # Check if file is readable by group or others
            if file_stat.st_mode & (stat.S_IRGRP | stat.S_IROTH):
                warnings.append(
                    ".env file is readable by group or others - consider chmod 600"
                )

        except Exception as e:
            logger.debug(f"Could not check file permissions: {e}")

        # Check for common security issues in content
        try:
            with open(env_file, "r") as f:
                content = f.read()

            # Check for placeholder values still present
            if "your_api_key_here" in content.lower():
                warnings.append(".env file contains placeholder values")

            # Check for potential accidental commits
            if "sk-" in content and len(content.splitlines()) < 50:
                warnings.append(
                    "Consider adding .env to .gitignore to prevent accidental commits"
                )

        except Exception as e:
            logger.warning(f"Could not read .env file for security check: {e}")

        is_secure = len(warnings) == 0
        return is_secure, warnings

    @staticmethod
    def create_secure_env_template() -> str:
        """
        Create a secure .env template with proper warnings.

        Returns:
            Template content as string
        """
        return """# AI-Powered Learning Companion - Environment Variables
# SECURITY WARNING: Never commit this file to version control!
# Add .env to your .gitignore file

# OpenAI API Configuration
# Get your API key from: https://platform.openai.com/api-keys
OPENAI_API_KEY=your_openai_api_key_here

# Optional: Model configuration (defaults provided)
# OPENAI_MODEL=gpt-4o-mini
# OPENAI_MAX_TOKENS=2000
# OPENAI_TEMPERATURE=0.7

# Application Settings
# LOG_LEVEL=INFO
# AUTO_SAVE=true
# DATA_DIRECTORY=data

# Security note: 
# - Keep this file secure and never share it
# - Set file permissions to 600 on Unix systems: chmod 600 .env
# - Regularly rotate your API keys for security
"""


def validate_environment_setup() -> Tuple[bool, list[str], list[str]]:
    """
    Perform comprehensive validation of environment setup.

    Returns:
        Tuple of (is_ready, errors_list, warnings_list)
    """
    errors = []
    warnings = []

    # Check API key
    success, api_key, message = APIKeyValidator.load_api_key_from_env()
    if not success:
        errors.append(f"API Key: {message}")

    # Check .env file security
    is_secure, security_warnings = SecurityHelper.check_env_file_security()
    warnings.extend(security_warnings)

    # Check .gitignore
    if os.path.exists(".env") and os.path.exists(".gitignore"):
        try:
            with open(".gitignore", "r") as f:
                gitignore_content = f.read()

            if ".env" not in gitignore_content:
                warnings.append("Add .env to .gitignore to prevent accidental commits")
        except Exception:
            pass

    # Check required packages
    try:
        import openai
        import requests
        # Imports are only used for validation check
    except ImportError as e:
        errors.append(f"Missing required package: {e}")

    is_ready = len(errors) == 0

    # Log results
    if is_ready:
        logger.info("Environment validation passed")
    else:
        logger.error(f"Environment validation failed: {len(errors)} errors")

    if warnings:
        logger.warning(f"Environment validation warnings: {len(warnings)}")

    return is_ready, errors, warnings
