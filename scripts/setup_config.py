#!/usr/bin/env python3
"""
Configuration Setup Script for AI-Powered Learning Companion

This script helps users initialize their configuration files and environment
variables for the AI Learning Companion application.
"""

import os
import shutil
from pathlib import Path
from typing import Dict, List, Optional
import sys

# Add project root to path for imports
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from config.logging_config import get_logger
from config.api_security import APIKeyValidator
from config.security_validator import validate_project_security

logger = get_logger(__name__)


class ConfigurationSetup:
    """Setup and initialize application configuration."""
    
    def __init__(self, project_root: str):
        """Initialize configuration setup."""
        self.project_root = Path(project_root)
        self.env_file = self.project_root / '.env'
        self.env_example = self.project_root / '.env.example'
        
    def run_interactive_setup(self) -> bool:
        """
        Run interactive configuration setup.
        
        Returns:
            True if setup completed successfully
        """
        print("🤖 AI-Powered Learning Companion - Configuration Setup")
        print("=" * 55)
        print()
        
        try:
            # Check if .env already exists
            if self.env_file.exists():
                response = input("⚠️  .env file already exists. Overwrite? (y/N): ").strip().lower()
                if response not in ['y', 'yes']:
                    print("Setup cancelled.")
                    return False
                    
            # Create .env from template
            self._create_env_file()
            
            # Get API key
            api_key = self._get_api_key()
            if api_key:
                self._update_env_file('OPENAI_API_KEY', api_key)
                
            # Configure basic settings
            self._configure_basic_settings()
            
            # Create required directories
            self._create_directories()
            
            # Run security validation
            self._run_security_check()
            
            print("\n✅ Configuration setup completed successfully!")
            print("\nNext steps:")
            print("1. Review your .env file and adjust settings as needed")
            print("2. Run the application: python main.py")
            print("3. Check the security report for any additional recommendations")
            
            return True
            
        except KeyboardInterrupt:
            print("\n\n❌ Setup cancelled by user.")
            return False
        except Exception as e:
            print(f"\n❌ Setup failed: {e}")
            logger.error(f"Configuration setup failed: {e}")
            return False
            
    def _create_env_file(self) -> None:
        """Create .env file from .env.example template."""
        if not self.env_example.exists():
            print("❌ .env.example template not found!")
            raise FileNotFoundError(".env.example template is missing")
            
        shutil.copy2(self.env_example, self.env_file)
        print("📝 Created .env file from template")
        
    def _get_api_key(self) -> Optional[str]:
        """Get and validate OpenAI API key from user."""
        print("\n🔑 OpenAI API Key Configuration")
        print("-" * 32)
        
        # Check if API key is already in environment
        existing_key = os.getenv('OPENAI_API_KEY')
        if existing_key:
            print("Found existing API key in environment variables")
            is_valid, message = APIKeyValidator.validate_openai_key(existing_key)
            if is_valid:
                use_existing = input("Use existing API key? (Y/n): ").strip().lower()
                if use_existing in ['', 'y', 'yes']:
                    return existing_key
                    
        print("\nTo use the AI features, you need an OpenAI API key.")
        print("You can get one from: https://platform.openai.com/api-keys")
        print("\nPress Enter to skip API key setup (you can add it later to .env file)")
        
        while True:
            api_key = input("Enter your OpenAI API key: ").strip()
            
            if not api_key:
                print("⚠️  Skipping API key setup. Add OPENAI_API_KEY to .env later.")
                return None
                
            # Validate the API key format
            is_valid, message = APIKeyValidator.validate_openai_key(api_key)
            if is_valid:
                print("✅ API key format is valid")
                return api_key
            else:
                print(f"❌ {message}")
                retry = input("Try again? (Y/n): ").strip().lower()
                if retry in ['n', 'no']:
                    return None
                    
    def _configure_basic_settings(self) -> None:
        """Configure basic application settings."""
        print("\n⚙️  Basic Configuration")
        print("-" * 20)
        
        settings = {}
        
        # Debug mode
        debug = input("Enable debug mode? (y/N): ").strip().lower()
        if debug in ['y', 'yes']:
            settings['DEBUG'] = 'true'
            settings['LOG_LEVEL'] = 'DEBUG'
            
        # Data directory
        data_dir = input("Data directory (default: data): ").strip()
        if data_dir:
            settings['DATA_DIRECTORY'] = data_dir
            
        # Auto backup
        backup = input("Enable automatic backups? (Y/n): ").strip().lower()
        if backup in ['n', 'no']:
            settings['AUTO_BACKUP'] = 'false'
            
        # Update .env file with settings
        for key, value in settings.items():
            self._update_env_file(key, value)
            
        if settings:
            print(f"✅ Updated {len(settings)} configuration settings")
            
    def _update_env_file(self, key: str, value: str) -> None:
        """Update a specific key in the .env file."""
        try:
            # Read current content
            lines = []
            if self.env_file.exists():
                with open(self.env_file, 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                    
            # Update or add the key
            updated = False
            for i, line in enumerate(lines):
                if line.startswith(f"{key}="):
                    lines[i] = f"{key}={value}\n"
                    updated = True
                    break
                    
            if not updated:
                lines.append(f"{key}={value}\n")
                
            # Write back to file
            with open(self.env_file, 'w', encoding='utf-8') as f:
                f.writelines(lines)
                
        except Exception as e:
            logger.warning(f"Failed to update .env file: {e}")
            
    def _create_directories(self) -> None:
        """Create required application directories."""
        directories = [
            self.project_root / 'data',
            self.project_root / 'data' / 'backups',
            self.project_root / 'logs',
        ]
        
        created = []
        for directory in directories:
            if not directory.exists():
                directory.mkdir(parents=True, exist_ok=True)
                created.append(directory.name)
                
        if created:
            print(f"📁 Created directories: {', '.join(created)}")
            
    def _run_security_check(self) -> None:
        """Run security validation and show results."""
        print("\n🔒 Running Security Validation")
        print("-" * 30)
        
        try:
            issues, report = validate_project_security(str(self.project_root))
            
            critical_issues = [issue for issue in issues if issue.level == 'critical']
            high_issues = [issue for issue in issues if issue.level == 'high']
            
            if critical_issues:
                print(f"❌ Found {len(critical_issues)} critical security issues!")
                for issue in critical_issues:
                    print(f"   • {issue.message}")
                    if issue.recommendation:
                        print(f"     Fix: {issue.recommendation}")
            elif high_issues:
                print(f"⚠️  Found {len(high_issues)} high-priority security issues")
            else:
                print("✅ No critical security issues found")
                
            # Save full report
            report_file = self.project_root / 'security_report.txt'
            with open(report_file, 'w', encoding='utf-8') as f:
                f.write(report)
            print(f"📊 Full security report saved to: {report_file}")
            
        except Exception as e:
            print(f"⚠️  Security validation failed: {e}")
            logger.warning(f"Security validation failed: {e}")


def main():
    """Main setup function."""
    project_root = Path(__file__).parent.parent
    
    setup = ConfigurationSetup(str(project_root))
    success = setup.run_interactive_setup()
    
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()