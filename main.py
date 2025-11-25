#!/usr/bin/env python3
"""
AI-Powered Learning Companion - Main Application Entry Point

This module contains the main application class that orchestrates all components
of the AI-powered learning companion system.
"""

import sys
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Add the current directory to Python path for imports
current_dir = Path(__file__).parent
sys.path.insert(0, str(current_dir))

from user_interface import UserInterface
from quiz_manager import QuizManager
from file_manager import FileManager
from llm_client import MockLLMClient, LLMManager
from config.logging_config import get_logger
from config.app_config import get_config

logger = get_logger(__name__)


class AILearningCompanion:
    """
    Main application class that coordinates all components.
    
    This class serves as the entry point and orchestrator for the AI-powered
    learning companion, managing the interaction between the user interface,
    quiz management, file operations, and LLM integration.
    """
    
    def __init__(self, use_mock_client: bool = False):
        """
        Initialize the AI Learning Companion.
        
        Args:
            use_mock_client: If True, use mock LLM client for testing
        """
        self.config = get_config()
        
        # Initialize components
        self.file_manager = FileManager()
        
        # Initialize LLM client based on configuration and parameters
        if use_mock_client or (not self._has_valid_api_key() and self.config.security.allow_mock_client_in_prod):
            logger.info("Using mock LLM client")
            self.llm_client = MockLLMClient()
            # Create a simple LLMManager wrapper for the mock client
            self.llm_manager = type('MockLLMManager', (), {
                'client': self.llm_client,
                'generate_questions': lambda self, *args, **kwargs: self.client.generate_questions(*args, **kwargs),
                'evaluate_answer': lambda self, *args, **kwargs: self.client.evaluate_answer(*args, **kwargs)
            })()
        else:
            logger.info("Using OpenAI LLM client") 
            from config.app_config import get_api_config
            api_config = get_api_config()  # This returns APIConfig object
            try:
                self.llm_manager = LLMManager(provider="openai", api_config=api_config)  # type: ignore
                self.llm_client = self.llm_manager.client  # type: ignore
            except Exception as e:
                logger.error(f"Failed to create OpenAI LLM manager: {e}")
                logger.info("Falling back to mock LLM client")
                self.llm_client = MockLLMClient()
                self.llm_manager = type('MockLLMManager', (), {
                    'client': self.llm_client,
                    'generate_questions': lambda self, *args, **kwargs: self.client.generate_questions(*args, **kwargs),
                    'evaluate_answer': lambda self, *args, **kwargs: self.client.evaluate_answer(*args, **kwargs)
                })()
        
        self.quiz_manager = QuizManager(
            file_manager=self.file_manager,
            llm_manager=self.llm_manager
        )
        
        self.user_interface = UserInterface(
            quiz_manager=self.quiz_manager
        )
        
        logger.info("AI Learning Companion initialized successfully")
    
    def _has_valid_api_key(self) -> bool:
        """Check if a valid API key is configured."""
        try:
            api_config = self.config.get_api_config("openai")
            api_key = api_config.get("api_key")
            
            if not api_key:
                return False
                
            # Check if it's a placeholder
            if api_key.startswith("your_") or "placeholder" in api_key.lower():
                return False
                
            return True
            
        except Exception as e:
            logger.warning(f"Error checking API key validity: {e}")
            return False
    
    def run(self) -> None:
        """
        Run the main application loop.
        
        This method starts the user interface and handles the main application
        workflow, including error handling and graceful shutdown.
        """
        try:
            logger.info("Starting AI Learning Companion")
            
            # Display welcome message
            print("Welcome to AI-Powered Learning Companion!")
            print("=" * 45)
            
            # Show configuration info
            if isinstance(self.llm_client, MockLLMClient):
                print("WARNING: Running in MOCK mode (no real API calls)")
            else:
                print("Connected to OpenAI API")
                print(f"Data directory: {self.config.app['data_directory']}")
            print()
            
            # Start the main interface
            self.user_interface.run()
            
        except KeyboardInterrupt:
            print("\n\nGoodbye! Thanks for using AI Learning Companion.")
            logger.info("Application terminated by user")
            
        except Exception as e:
            print(f"\nERROR: An unexpected error occurred: {e}")
            logger.error(f"Unexpected error in main application: {e}", exc_info=True)
            
        finally:
            # Cleanup operations
            self._cleanup()
    
    def _cleanup(self) -> None:
        """Perform cleanup operations before shutdown."""
        try:
            # Save any pending data
            if hasattr(self.quiz_manager, 'save_questions'):
                self.quiz_manager.file_manager.save_questions(self.quiz_manager.questions)
            
            logger.info("Application cleanup completed")
            
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")


def main() -> None:
    """
    Main entry point for the application.
    
    Handles command-line arguments and starts the application.
    """
    import argparse
    
    parser = argparse.ArgumentParser(
        description="AI-Powered Learning Companion",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        "--mock", 
        action="store_true",
        help="Use mock LLM client instead of real API calls"
    )
    
    parser.add_argument(
        "--config",
        help="Path to configuration file"
    )
    
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Enable debug logging"
    )
    
    args = parser.parse_args()
    
    # Set up debug logging if requested
    if args.debug:
        import logging
        logging.getLogger().setLevel(logging.DEBUG)
        logger.debug("Debug logging enabled")
    
    # Initialize and run the application
    try:
        app = AILearningCompanion(use_mock_client=args.mock)
        app.run()
        
    except Exception as e:
        logger.error(f"Failed to start application: {e}", exc_info=True)
        print(f"ERROR: Failed to start application: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
