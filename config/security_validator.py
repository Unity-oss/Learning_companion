"""
Security utilities for configuration validation and protection.

This module provides additional security utilities for the AI Learning Companion,
including configuration validation, secret detection, and security recommendations.
"""

import os
import re
import stat
from pathlib import Path
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
from config.logging_config import get_logger

logger = get_logger(__name__)


@dataclass
class SecurityIssue:
    """Represents a security issue found during validation."""
    
    level: str  # 'critical', 'high', 'medium', 'low', 'info'
    category: str  # 'api_key', 'file_permissions', 'configuration', etc.
    message: str
    file_path: Optional[str] = None
    recommendation: Optional[str] = None


class SecurityValidator:
    """
    Validates security configuration and identifies potential issues.
    """
    
    # Patterns for detecting various types of secrets/keys
    SECRET_PATTERNS = {
        'openai_api_key': r'sk-[A-Za-z0-9]{48}',
        'generic_api_key': r'[aA][pP][iI][_-]?[kK][eE][yY]\s*[=:]\s*[\'"]?[A-Za-z0-9+/]{32,}[\'"]?',
        'aws_access_key': r'AKIA[0-9A-Z]{16}',
        'github_token': r'gh[ps]_[A-Za-z0-9]{36}',
        'jwt_token': r'eyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}',
        'password_in_code': r'[pP][aA][sS][sS][wW][oO][rR][dD]\s*[=:]\s*[\'"][^\'"\s]{8,}[\'"]',
    }
    
    # File extensions that should not contain secrets
    SAFE_EXTENSIONS = {'.md', '.txt', '.rst', '.py', '.yml', '.yaml', '.json', '.toml'}
    
    # File extensions that might contain secrets
    RISKY_EXTENSIONS = {'.env', '.config', '.ini', '.cfg', '.conf'}
    
    def __init__(self, project_root: str):
        """
        Initialize security validator.
        
        Args:
            project_root: Path to project root directory
        """
        self.project_root = Path(project_root)
        self.issues: List[SecurityIssue] = []
        
    def validate_all(self) -> List[SecurityIssue]:
        """
        Run comprehensive security validation.
        
        Returns:
            List of security issues found
        """
        self.issues.clear()
        
        self._check_environment_files()
        self._check_configuration_files()
        self._check_file_permissions()
        self._scan_for_secrets()
        self._validate_gitignore()
        self._check_data_directory_security()
        
        return self.issues
        
    def _check_environment_files(self) -> None:
        """Check environment files for security issues."""
        env_files = ['.env', '.env.local', '.env.production', '.env.development']
        
        for env_file in env_files:
            file_path = self.project_root / env_file
            
            if file_path.exists():
                # Check file permissions
                self._check_file_permissions_specific(file_path, 'environment')
                
                # Check for actual API keys in environment files
                try:
                    content = file_path.read_text(encoding='utf-8')
                    if 'sk-' in content and not content.strip().startswith('#'):
                        # Look for actual OpenAI keys (not examples)
                        if re.search(self.SECRET_PATTERNS['openai_api_key'], content):
                            self.issues.append(SecurityIssue(
                                level='critical',
                                category='api_key',
                                message=f'Real OpenAI API key detected in {env_file}',
                                file_path=str(file_path),
                                recommendation='Move API key to secure environment variables or encrypted storage'
                            ))
                            
                except Exception as e:
                    logger.warning(f"Could not read {env_file}: {e}")
                    
            else:
                # Check if .env.example exists but .env doesn't
                if env_file == '.env' and (self.project_root / '.env.example').exists():
                    self.issues.append(SecurityIssue(
                        level='info',
                        category='configuration',
                        message='.env file not found but .env.example exists',
                        recommendation='Copy .env.example to .env and configure with your actual values'
                    ))
                    
    def _check_configuration_files(self) -> None:
        """Check configuration files for security issues."""
        config_files = ['config.yaml', 'config.yml', 'config.json', 'secrets.json']
        
        for config_file in config_files:
            file_path = self.project_root / config_file
            
            if file_path.exists():
                self.issues.append(SecurityIssue(
                    level='medium',
                    category='configuration',
                    message=f'Configuration file {config_file} found in repository',
                    file_path=str(file_path),
                    recommendation='Ensure no secrets are stored in version-controlled config files'
                ))
                
                # Check file permissions
                self._check_file_permissions_specific(file_path, 'configuration')
                
    def _check_file_permissions(self) -> None:
        """Check file permissions for sensitive files."""
        if os.name == 'nt':  # Windows
            # Windows doesn't have Unix-style permissions, but we can check if files are read-only
            return
            
        sensitive_files = ['.env', '.env.local', 'config.yaml', 'config.yml']
        
        for file_name in sensitive_files:
            file_path = self.project_root / file_name
            if file_path.exists():
                self._check_file_permissions_specific(file_path, 'sensitive')
                
    def _check_file_permissions_specific(self, file_path: Path, file_type: str) -> None:
        """Check permissions for a specific file."""
        if os.name == 'nt':  # Windows
            return
            
        try:
            file_stat = file_path.stat()
            file_mode = file_stat.st_mode
            
            # Check if file is readable by others
            if file_mode & stat.S_IROTH:
                self.issues.append(SecurityIssue(
                    level='high',
                    category='file_permissions',
                    message=f'{file_type.title()} file {file_path.name} is readable by others',
                    file_path=str(file_path),
                    recommendation='Run: chmod 600 ' + str(file_path)
                ))
                
            # Check if file is writable by group or others
            if file_mode & (stat.S_IWGRP | stat.S_IWOTH):
                self.issues.append(SecurityIssue(
                    level='high',
                    category='file_permissions',
                    message=f'{file_type.title()} file {file_path.name} is writable by group/others',
                    file_path=str(file_path),
                    recommendation='Run: chmod 600 ' + str(file_path)
                ))
                
        except Exception as e:
            logger.warning(f"Could not check permissions for {file_path}: {e}")
            
    def _scan_for_secrets(self) -> None:
        """Scan source code files for potential secrets."""
        # Only scan certain file types
        patterns = ['*.py', '*.yaml', '*.yml', '*.json', '*.txt', '*.md']
        
        for pattern in patterns:
            for file_path in self.project_root.rglob(pattern):
                if self._should_skip_file(file_path):
                    continue
                    
                self._scan_file_for_secrets(file_path)
                
    def _should_skip_file(self, file_path: Path) -> bool:
        """Check if file should be skipped during secret scanning."""
        # Skip directories that typically don't contain secrets
        skip_dirs = {
            '.git', '__pycache__', '.pytest_cache', 'node_modules', 
            '.venv', 'venv', '.mypy_cache', '.tox', 'htmlcov',
            'dist', 'build', '.eggs', 'coverage'
        }
        
        for part in file_path.parts:
            if part in skip_dirs:
                return True
                
        # Skip binary files and certain extensions
        skip_extensions = {
            '.pyc', '.pyo', '.pyd', '.so', '.exe', '.dll',
            '.meta.json', '.data.json'  # mypy cache files
        }
        if file_path.suffix in skip_extensions:
            return True
            
        # Skip any file with 'meta' in the name (mypy cache)
        if 'meta' in file_path.name.lower() and file_path.suffix == '.json':
            return True
            
        # Skip test files (they might have mock secrets)
        if 'test' in file_path.name.lower():
            return True
            
        # Skip documentation and example files
        if any(keyword in file_path.name.lower() for keyword in [
            'example', 'sample', 'template', 'demo', 'readme'
        ]):
            return True
            
        return False
        
    def _scan_file_for_secrets(self, file_path: Path) -> None:
        """Scan a specific file for potential secrets."""
        try:
            content = file_path.read_text(encoding='utf-8')
            
            for secret_type, pattern in self.SECRET_PATTERNS.items():
                matches = re.finditer(pattern, content, re.IGNORECASE)
                
                for match in matches:
                    # Skip if it's in a comment and looks like an example
                    line_start = content.rfind('\n', 0, match.start()) + 1
                    line_end = content.find('\n', match.end())
                    line = content[line_start:line_end if line_end != -1 else len(content)]
                    
                    # Skip examples and templates
                    if any(keyword in line.lower() for keyword in [
                        'example', 'template', 'your_', 'placeholder', 'dummy',
                        'fake', 'test', 'sample', 'demo', 'mock'
                    ]):
                        continue
                        
                    # Skip comments
                    if line.strip().startswith('#'):
                        continue
                        
                    self.issues.append(SecurityIssue(
                        level='critical',
                        category='secret_exposure',
                        message=f'Potential {secret_type} found in {file_path.name}',
                        file_path=str(file_path),
                        recommendation='Remove secret from code and use environment variables'
                    ))
                    
        except Exception as e:
            logger.warning(f"Could not scan {file_path} for secrets: {e}")
            
    def _validate_gitignore(self) -> None:
        """Validate .gitignore file for security patterns."""
        gitignore_path = self.project_root / '.gitignore'
        
        if not gitignore_path.exists():
            self.issues.append(SecurityIssue(
                level='high',
                category='configuration',
                message='.gitignore file not found',
                recommendation='Create .gitignore to prevent committing sensitive files'
            ))
            return
            
        try:
            content = gitignore_path.read_text(encoding='utf-8')
            
            # Check for essential patterns
            essential_patterns = [
                ('.env', 'Environment files'),
                ('*.key', 'Private key files'),
                ('__pycache__', 'Python cache'),
                ('.venv', 'Virtual environment'),
            ]
            
            for pattern, description in essential_patterns:
                if pattern not in content:
                    self.issues.append(SecurityIssue(
                        level='medium',
                        category='configuration',
                        message=f'{description} not excluded in .gitignore',
                        recommendation=f'Add {pattern} to .gitignore'
                    ))
                    
        except Exception as e:
            logger.warning(f"Could not read .gitignore: {e}")
            
    def _check_data_directory_security(self) -> None:
        """Check data directory for security issues."""
        data_dir = self.project_root / 'data'
        
        if data_dir.exists():
            # Check if data directory is properly protected
            if not self._is_directory_in_gitignore('data/'):
                self.issues.append(SecurityIssue(
                    level='medium',
                    category='data_protection',
                    message='Data directory may contain sensitive information',
                    recommendation='Ensure data/ directory is in .gitignore'
                ))
                
            # Check for large files that might contain sensitive data
            for file_path in data_dir.rglob('*'):
                if file_path.is_file() and file_path.stat().st_size > 10 * 1024 * 1024:  # 10MB
                    self.issues.append(SecurityIssue(
                        level='info',
                        category='data_protection',
                        message=f'Large data file detected: {file_path.name}',
                        file_path=str(file_path),
                        recommendation='Ensure large files don\'t contain sensitive data'
                    ))
                    
    def _is_directory_in_gitignore(self, directory: str) -> bool:
        """Check if a directory is listed in .gitignore."""
        gitignore_path = self.project_root / '.gitignore'
        
        if not gitignore_path.exists():
            return False
            
        try:
            content = gitignore_path.read_text(encoding='utf-8')
            return directory in content or directory.rstrip('/') in content
        except Exception:
            return False
            
    def get_summary(self) -> Dict[str, Any]:
        """
        Get summary of security validation results.
        
        Returns:
            Dictionary with validation summary
        """
        summary: Dict[str, Any] = {
            'total_issues': len(self.issues),
            'by_level': {},
            'by_category': {},
            'critical_issues': [],
            'recommendations': []
        }
        
        for issue in self.issues:
            # Count by level
            summary['by_level'][issue.level] = summary['by_level'].get(issue.level, 0) + 1
            
            # Count by category
            summary['by_category'][issue.category] = summary['by_category'].get(issue.category, 0) + 1
            
            # Collect critical issues
            if issue.level == 'critical':
                summary['critical_issues'].append(issue.message)
                
            # Collect unique recommendations
            if issue.recommendation and issue.recommendation not in summary['recommendations']:
                summary['recommendations'].append(issue.recommendation)
                
        return summary
        
    def generate_security_report(self) -> str:
        """
        Generate a comprehensive security report.
        
        Returns:
            Formatted security report
        """
        summary = self.get_summary()
        
        report = []
        report.append("AI Learning Companion - Security Validation Report")
        report.append("=" * 55)
        report.append("")
        
        # Summary
        report.append(f"Total Issues Found: {summary['total_issues']}")
        if summary['by_level']:
            report.append("Issues by Severity:")
            for level, count in sorted(summary['by_level'].items()):
                report.append(f"  {level.upper()}: {count}")
        report.append("")
        
        # Critical issues
        if summary['critical_issues']:
            report.append("CRITICAL ISSUES (Immediate Action Required):")
            report.append("-" * 45)
            for issue in summary['critical_issues']:
                report.append(f"❌ {issue}")
            report.append("")
            
        # All issues by category
        if self.issues:
            report.append("Detailed Issues:")
            report.append("-" * 16)
            
            for category in sorted(set(issue.category for issue in self.issues)):
                category_issues = [issue for issue in self.issues if issue.category == category]
                report.append(f"\n{category.upper().replace('_', ' ')}:")
                
                for issue in category_issues:
                    icon = {"critical": "❌", "high": "⚠️", "medium": "🔸", "low": "💡", "info": "ℹ️"}.get(issue.level, "•")
                    report.append(f"  {icon} [{issue.level.upper()}] {issue.message}")
                    
                    if issue.file_path:
                        report.append(f"      File: {issue.file_path}")
                        
                    if issue.recommendation:
                        report.append(f"      Fix: {issue.recommendation}")
                        
        # Recommendations
        if summary['recommendations']:
            report.append("\nSecurity Recommendations:")
            report.append("-" * 25)
            for i, rec in enumerate(summary['recommendations'], 1):
                report.append(f"{i}. {rec}")
                
        # Security best practices
        report.append("\nGeneral Security Best Practices:")
        report.append("-" * 34)
        report.append("1. Never commit API keys or secrets to version control")
        report.append("2. Use environment variables for sensitive configuration")
        report.append("3. Regularly rotate API keys and access tokens")
        report.append("4. Keep dependencies updated to latest secure versions")
        report.append("5. Use HTTPS for all API communications")
        report.append("6. Implement proper error handling to avoid information leakage")
        report.append("7. Regularly audit and review security configurations")
        
        return "\n".join(report)


def validate_project_security(project_root: str) -> Tuple[List[SecurityIssue], str]:
    """
    Validate project security and return issues with report.
    
    Args:
        project_root: Path to project root directory
        
    Returns:
        Tuple of (issues_list, security_report)
    """
    validator = SecurityValidator(project_root)
    issues = validator.validate_all()
    report = validator.generate_security_report()
    
    return issues, report


def quick_security_check(project_root: str) -> bool:
    """
    Quick security check that returns True if no critical issues found.
    
    Args:
        project_root: Path to project root directory
        
    Returns:
        True if no critical security issues found
    """
    validator = SecurityValidator(project_root)
    issues = validator.validate_all()
    
    critical_issues = [issue for issue in issues if issue.level == 'critical']
    
    if critical_issues:
        logger.warning(f"Found {len(critical_issues)} critical security issues")
        for issue in critical_issues:
            logger.error(f"CRITICAL: {issue.message}")
            
    return len(critical_issues) == 0