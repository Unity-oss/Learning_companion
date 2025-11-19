#!/usr/bin/env python3
"""
Configuration Management CLI for AI-Powered Learning Companion

Command-line interface for managing application configuration,
running security checks, and validating setup.
"""

import argparse
import sys
from pathlib import Path
from typing import Optional

# Add project root to path for imports
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from config.app_config import get_config, load_config_from_file
from config.security_validator import validate_project_security, quick_security_check
from config.api_security import APIKeyValidator
from scripts.setup_config import ConfigurationSetup


def validate_config_command(args) -> None:
    """Validate configuration files and settings."""
    print("🔍 Validating Configuration...")
    print("-" * 30)
    
    try:
        # Load and validate configuration
        config = get_config(args.config_file)
        
        print("✅ Configuration loaded successfully")
        
        # Show masked configuration
        if args.show_config:
            print("\n📋 Current Configuration:")
            masked_config = config.get_masked_config()
            for section, values in masked_config.items():
                print(f"\n[{section.upper()}]")
                if isinstance(values, dict):
                    for key, value in values.items():
                        print(f"  {key}: {value}")
                else:
                    print(f"  {values}")
                    
        # Validate API key if present
        api_config = config.get_api_config("openai")
        if api_key := api_config.get("api_key"):
            is_valid, message = APIKeyValidator.validate_openai_key(api_key)
            if is_valid:
                print("✅ OpenAI API key format is valid")
            else:
                print(f"❌ OpenAI API key validation failed: {message}")
        else:
            print("⚠️  No OpenAI API key configured")
            
    except Exception as e:
        print(f"❌ Configuration validation failed: {e}")
        sys.exit(1)


def security_check_command(args) -> None:
    """Run security validation checks."""
    print("🔒 Running Security Validation...")
    print("-" * 32)
    
    try:
        issues, report = validate_project_security(str(project_root))
        
        if args.quick:
            # Quick check mode - just show summary
            critical_count = len([i for i in issues if i.level == 'critical'])
            high_count = len([i for i in issues if i.level == 'high'])
            
            if critical_count > 0:
                print(f"❌ Found {critical_count} critical security issues")
                sys.exit(1)
            elif high_count > 0:
                print(f"⚠️  Found {high_count} high-priority issues")
                sys.exit(2)
            else:
                print("✅ No critical security issues found")
                sys.exit(0)
        else:
            # Full report mode
            if args.output:
                with open(args.output, 'w', encoding='utf-8') as f:
                    f.write(report)
                print(f"📊 Security report saved to: {args.output}")
            else:
                print(report)
                
            # Set exit code based on issues found
            critical_count = len([i for i in issues if i.level == 'critical'])
            if critical_count > 0:
                sys.exit(1)
                
    except Exception as e:
        print(f"❌ Security validation failed: {e}")
        sys.exit(1)


def setup_command(args) -> None:
    """Run interactive configuration setup."""
    setup = ConfigurationSetup(str(project_root))
    
    if args.force:
        print("🔄 Force setup mode - will overwrite existing configuration")
        
    success = setup.run_interactive_setup()
    sys.exit(0 if success else 1)


def info_command(args) -> None:
    """Show configuration and environment information."""
    print("ℹ️  AI-Powered Learning Companion - Configuration Info")
    print("=" * 54)
    
    try:
        config = get_config(args.config_file)
        
        print(f"\n📁 Project Root: {project_root}")
        print(f"📄 Data Directory: {config.app['data_directory']}")
        print(f"🔧 Debug Mode: {config.app['debug']}")
        print(f"📊 Log Level: {config.app['log_level']}")
        
        # API configuration (masked)
        api_config = config.get_api_config("openai")
        print(f"\n🤖 OpenAI Configuration:")
        print(f"  Model: {api_config.get('model', 'Not set')}")
        print(f"  Max Tokens: {api_config.get('max_tokens', 'Not set')}")
        print(f"  Temperature: {api_config.get('temperature', 'Not set')}")
        
        if api_config.get("api_key"):
            masked_key = APIKeyValidator.mask_api_key(api_config["api_key"])
            print(f"  API Key: {masked_key}")
        else:
            print("  API Key: Not configured")
            
        # Security settings
        print(f"\n🔒 Security Configuration:")
        print(f"  API Key Validation: {config.security.require_api_key_validation}")
        print(f"  Rate Limiting: {config.security.max_api_calls_per_minute} calls/minute")
        print(f"  Session Timeout: {config.security.session_timeout_minutes} minutes")
        
        # Database settings
        print(f"\n💾 Database Configuration:")
        print(f"  Questions File: {config.database.questions_file}")
        print(f"  Results File: {config.database.results_file}")
        print(f"  Auto Backup: {config.database.auto_backup}")
        print(f"  Backup Retention: {config.database.backup_retention_days} days")
        
        # File status
        print(f"\n📄 Configuration Files:")
        config_files = [
            ('.env', 'Environment variables'),
            ('.env.example', 'Environment template'),
            ('config.yaml', 'YAML configuration (optional)'),
            ('.gitignore', 'Git ignore rules'),
        ]
        
        for filename, description in config_files:
            file_path = project_root / filename
            status = "✅ Exists" if file_path.exists() else "❌ Missing"
            print(f"  {filename}: {status} - {description}")
            
    except Exception as e:
        print(f"❌ Failed to load configuration info: {e}")
        sys.exit(1)


def export_command(args) -> None:
    """Export configuration to file."""
    try:
        config = get_config(args.config_file)
        
        if args.format == 'yaml':
            output_file = args.output or 'exported_config.yaml'
        else:
            output_file = args.output or 'exported_config.json'
            
        success = config.save_to_file(output_file)
        
        if success:
            print(f"✅ Configuration exported to: {output_file}")
        else:
            print(f"❌ Failed to export configuration")
            sys.exit(1)
            
    except Exception as e:
        print(f"❌ Export failed: {e}")
        sys.exit(1)


def main():
    """Main CLI function."""
    parser = argparse.ArgumentParser(
        description="AI-Powered Learning Companion Configuration Management",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s validate                    # Validate current configuration
  %(prog)s validate --show-config     # Show configuration details
  %(prog)s security                   # Run security validation
  %(prog)s security --quick           # Quick security check
  %(prog)s setup                      # Interactive configuration setup
  %(prog)s info                       # Show configuration information
  %(prog)s export --format yaml       # Export configuration to YAML
        """
    )
    
    # Global options
    parser.add_argument(
        '--config-file', '-c',
        help='Path to configuration file (YAML/JSON)'
    )
    
    # Subcommands
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Validate command
    validate_parser = subparsers.add_parser(
        'validate', help='Validate configuration'
    )
    validate_parser.add_argument(
        '--show-config', action='store_true',
        help='Show current configuration (with masked secrets)'
    )
    validate_parser.set_defaults(func=validate_config_command)
    
    # Security command
    security_parser = subparsers.add_parser(
        'security', help='Run security validation'
    )
    security_parser.add_argument(
        '--quick', action='store_true',
        help='Quick security check (exit codes: 0=ok, 1=critical, 2=high-priority issues)'
    )
    security_parser.add_argument(
        '--output', '-o',
        help='Output file for security report'
    )
    security_parser.set_defaults(func=security_check_command)
    
    # Setup command
    setup_parser = subparsers.add_parser(
        'setup', help='Interactive configuration setup'
    )
    setup_parser.add_argument(
        '--force', action='store_true',
        help='Force setup, overwriting existing configuration'
    )
    setup_parser.set_defaults(func=setup_command)
    
    # Info command
    info_parser = subparsers.add_parser(
        'info', help='Show configuration information'
    )
    info_parser.set_defaults(func=info_command)
    
    # Export command
    export_parser = subparsers.add_parser(
        'export', help='Export configuration to file'
    )
    export_parser.add_argument(
        '--format', choices=['json', 'yaml'], default='yaml',
        help='Export format (default: yaml)'
    )
    export_parser.add_argument(
        '--output', '-o',
        help='Output file path (auto-generated if not specified)'
    )
    export_parser.set_defaults(func=export_command)
    
    # Parse arguments
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
        
    # Execute command
    args.func(args)


if __name__ == "__main__":
    main()