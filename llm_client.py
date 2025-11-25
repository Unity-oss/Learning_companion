"""
LLM Client for AI-Powered Learning Companion.

This module handles all interactions with Large Language Models (LLMs)
including OpenAI GPT models and other compatible APIs for question generation
and answer evaluation.
"""

import json
import time
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from abc import ABC, abstractmethod

# Optional imports for production dependencies
try:
    import openai
    from openai import OpenAI
    OPENAI_AVAILABLE = True
except ImportError:
    OPENAI_AVAILABLE = False
    openai = None  # type: ignore
    OpenAI = None  # type: ignore

from config.logging_config import get_logger
from config.app_config import get_api_config, APIConfig
from Prompts.prompts import (
    get_question_generation_prompt,
    get_answer_evaluation_prompt,
    get_content_validation_prompt,
    get_enhanced_question_generation_prompt,
    get_contextual_evaluation_prompt,
    get_retry_prompt,
    validate_question_format,
    RETRY_PROMPTS,
)

logger = get_logger(__name__)


@dataclass
class LLMResponse:
    """
    Standardized response from LLM API calls.

    Attributes:
        success: Whether the API call was successful
        content: The response content from the LLM
        tokens_used: Number of tokens consumed
        response_time: Time taken for the API call in seconds
        error_message: Error message if the call failed
        model_used: The model that was used for the request
    """

    success: bool
    content: Optional[str] = None
    tokens_used: int = 0
    response_time: float = 0.0
    error_message: Optional[str] = None
    model_used: Optional[str] = None


class BaseLLMClient(ABC):
    """Abstract base class for LLM clients."""

    @abstractmethod
    def generate_questions(
        self, 
        topic: str, 
        difficulty: int = 3, 
        question_count: int = 5, 
        focus_areas: Optional[List[str]] = None
    ) -> LLMResponse:
        """Generate questions for a given topic."""
        pass

    @abstractmethod
    def evaluate_answer(
        self, 
        question: str, 
        reference_answer: str, 
        student_answer: str,
        context: Optional[Dict[str, Any]] = None
    ) -> LLMResponse:
        """Evaluate a student's freeform answer."""
        pass

    @abstractmethod
    def validate_content(
        self, question: str, answer_content: str, topic: str
    ) -> LLMResponse:
        """Validate question and answer content."""
        pass


class OpenAIClient(BaseLLMClient):
    """
    OpenAI API client for question generation and answer evaluation.

    Handles all interactions with OpenAI's GPT models including error handling,
    rate limiting, retries, and response parsing.
    """

    def __init__(
        self,
        api_config: Optional[APIConfig] = None,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        max_retries: Optional[int] = None,
        retry_delay: Optional[float] = None,
        timeout: Optional[int] = None,
        **kwargs: Any,  # Accept and ignore extra keyword arguments
    ):
        """
        Initialize OpenAI client.

        Args:
            api_config: APIConfig instance (if None, loads from environment)
            api_key: OpenAI API key (overrides config)
            model: Model to use (overrides config)
            max_retries: Maximum retry attempts (overrides config)
            retry_delay: Delay between retries (overrides config)
            timeout: Request timeout (overrides config)
        """
        # Check if OpenAI is available
        if not OPENAI_AVAILABLE:
            raise ImportError(
                "OpenAI library is not installed. Install with: pip install openai"
            )
            
        # Load configuration
        if api_config is None:
            api_config = get_api_config()

        # Use provided values or fall back to config
        self.api_key = api_key or api_config.api_key
        self.model = model or api_config.model
        self.max_retries = (
            max_retries if max_retries is not None else api_config.max_retries
        )
        self.retry_delay = (
            retry_delay if retry_delay is not None else api_config.retry_delay
        )
        self.timeout = timeout if timeout is not None else api_config.timeout

        if not self.api_key:
            raise ValueError(
                "OpenAI API key is required. Set OPENAI_API_KEY environment variable or pass api_key parameter."
            )

        # Validate API key format
        if not self.api_key.startswith("sk-"):
            raise ValueError(
                "OpenAI API key appears to be invalid (should start with 'sk-')."
            )

        # Initialize OpenAI client
        self.client = OpenAI(api_key=self.api_key)

        logger.info(f"Initialized OpenAI client with model: {self.model}")
        logger.debug(
            f"Configuration: retries={self.max_retries}, timeout={self.timeout}s"
        )

    def _make_api_call(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 1500,
    ) -> LLMResponse:
        """
        Make an API call to OpenAI with retry logic and error handling.

        Args:
            system_prompt: System message to set context
            user_prompt: User message with the actual request
            temperature: Sampling temperature (0-2)
            max_tokens: Maximum tokens in response

        Returns:
            LLMResponse with success status and content
        """
        start_time = time.time()

        for attempt in range(self.max_retries + 1):
            try:
                logger.debug(
                    f"Making OpenAI API call (attempt {attempt + 1}/{self.max_retries + 1})"
                )

                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                    temperature=temperature,
                    max_tokens=max_tokens,
                    timeout=self.timeout,
                )

                response_time = time.time() - start_time
                content = response.choices[0].message.content
                tokens_used = response.usage.total_tokens if response.usage else 0

                logger.info(
                    f"OpenAI API call successful. Tokens used: {tokens_used}, Response time: {response_time:.2f}s"
                )

                return LLMResponse(
                    success=True,
                    content=content,
                    tokens_used=tokens_used,
                    response_time=response_time,
                    model_used=self.model,
                )

            except openai.RateLimitError as e:
                logger.warning(f"Rate limit exceeded (attempt {attempt + 1}): {e}")
                if attempt < self.max_retries:
                    wait_time = self.retry_delay * (2**attempt)  # Exponential backoff
                    logger.info(f"Waiting {wait_time}s before retry...")
                    time.sleep(wait_time)
                    continue
                else:
                    return LLMResponse(
                        success=False,
                        error_message=f"Rate limit exceeded after {self.max_retries} retries",
                        response_time=time.time() - start_time,
                    )

            except openai.APIError as e:
                logger.error(f"OpenAI API error (attempt {attempt + 1}): {e}")
                if attempt < self.max_retries:
                    time.sleep(self.retry_delay)
                    continue
                else:
                    return LLMResponse(
                        success=False,
                        error_message=f"API error: {str(e)}",
                        response_time=time.time() - start_time,
                    )

            except Exception as e:
                logger.error(
                    f"Unexpected error during API call (attempt {attempt + 1}): {e}"
                )
                if attempt < self.max_retries:
                    time.sleep(self.retry_delay)
                    continue
                else:
                    return LLMResponse(
                        success=False,
                        error_message=f"Unexpected error: {str(e)}",
                        response_time=time.time() - start_time,
                    )

        return LLMResponse(
            success=False,
            error_message="Max retries exceeded",
            response_time=time.time() - start_time,
        )

    def generate_questions(
        self,
        topic: str,
        difficulty: int = 3,
        question_count: int = 5,
        focus_areas: Optional[List[str]] = None,
    ) -> LLMResponse:
        """
        Generate educational questions for a given topic with enhanced error handling.

        Args:
            topic: The topic to generate questions about
            difficulty: Difficulty level (1-5)
            question_count: Number of questions to generate
            focus_areas: Specific areas to focus on

        Returns:
            LLMResponse containing generated questions in JSON format
        """
        logger.info(
            f"Generating {question_count} questions for topic: {topic}, difficulty: {difficulty}"
        )

        # Use enhanced prompts
        prompts = get_enhanced_question_generation_prompt(
            topic=topic,
            difficulty=difficulty,
            question_count=question_count,
            focus_areas=focus_areas or [],
        )

        # Initial attempt
        response = self._make_api_call(
            system_prompt=prompts["system"],
            user_prompt=prompts["user"],
            temperature=0.8,  # Higher creativity for question generation
            max_tokens=2000,
        )

        if not response.success:
            return response

        # Validate and potentially retry with better prompts
        validation_errors = []
        try:
            questions_data = json.loads(response.content or "[]")
            # Check if it's the expected format
            if "questions" not in questions_data:
                validation_errors.append("invalid_json")
            else:
                questions = questions_data["questions"]

                # Check question count
                if len(questions) != question_count:
                    validation_errors.append("insufficient_questions")

                # Validate each question
                for i, question in enumerate(questions):
                    is_valid, errors = validate_question_format(question)
                    if not is_valid:
                        validation_errors.append("missing_fields")
                        logger.warning(f"Question {i+1} validation errors: {errors}")
                        break

        except json.JSONDecodeError:
            validation_errors.append("invalid_json")

        # If validation failed, try retry with enhanced prompt
        if validation_errors:
            logger.warning(
                f"Question generation validation failed: {validation_errors}"
            )

            # Use retry prompt for the most critical error
            primary_error = validation_errors[0]
            retry_prompts = get_retry_prompt(prompts, primary_error)

            logger.info("Retrying question generation with enhanced prompt")
            retry_response = self._make_api_call(
                system_prompt=retry_prompts["system"],
                user_prompt=retry_prompts["user"],
                temperature=0.7,  # Slightly lower temperature for retry
                max_tokens=2000,
            )

            # If retry successful, validate again
            if retry_response.success:
                try:
                    json.loads(retry_response.content or "{}")
                    logger.info("Questions generated successfully on retry")
                    return retry_response
                except json.JSONDecodeError:
                    logger.error("Retry also produced invalid JSON")

            # If retry failed, return original response with additional error info
            response.error_message = (
                f"Question generation failed validation: {', '.join(validation_errors)}"
            )
            if retry_response.error_message:
                response.error_message += (
                    f". Retry failed: {retry_response.error_message}"
                )
        else:
            logger.info("Questions generated successfully")

        return response

    def evaluate_answer(
        self,
        question: str,
        reference_answer: str,
        student_answer: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> LLMResponse:
        """
        Evaluate a student's freeform answer against a reference answer with enhanced context.

        Args:
            question: The original question
            reference_answer: The reference/correct answer
            student_answer: The student's submitted answer
            context: Additional context (difficulty, topic, etc.)

        Returns:
            LLMResponse containing evaluation results in JSON format
        """
        logger.info("Evaluating student answer")

        # Use contextual evaluation prompts if context is provided
        if context:
            prompts = get_contextual_evaluation_prompt(
                question, reference_answer, student_answer, context
            )
        else:
            prompts = get_answer_evaluation_prompt(
                question, reference_answer, student_answer
            )

        response = self._make_api_call(
            system_prompt=prompts["system"],
            user_prompt=prompts["user"],
            temperature=0.3,  # Lower temperature for consistent evaluation
            max_tokens=800,
        )

        if response.success and response.content:
            # Enhanced validation
            try:
                eval_data = json.loads(response.content)

                # Validate required fields
                required_fields = ["is_correct", "score_percentage", "feedback"]
                missing_fields = [
                    field for field in required_fields if field not in eval_data
                ]

                if missing_fields:
                    raise ValueError(f"Missing required fields: {missing_fields}")

                # Validate data types and ranges
                if not isinstance(eval_data["is_correct"], bool):
                    raise ValueError("is_correct must be a boolean")

                score = eval_data["score_percentage"]
                if not isinstance(score, (int, float)) or not (0 <= score <= 100):
                    raise ValueError(
                        "score_percentage must be a number between 0 and 100"
                    )

                if (
                    not isinstance(eval_data["feedback"], str)
                    or not eval_data["feedback"].strip()
                ):
                    raise ValueError("feedback must be a non-empty string")

                logger.info("Answer evaluation completed successfully")

            except (json.JSONDecodeError, ValueError) as e:
                logger.error(f"Invalid evaluation response: {e}")
                response.success = False
                response.error_message = f"Invalid evaluation format: {str(e)}"

        return response

    def validate_content(
        self, question: str, answer_content: str, topic: str
    ) -> LLMResponse:
        """
        Validate question and answer content for accuracy and appropriateness.

        Args:
            question: The question to validate
            answer_content: The answer or options to validate
            topic: The topic context

        Returns:
            LLMResponse containing validation results
        """
        logger.info("Validating content")

        prompts = get_content_validation_prompt(question, answer_content, topic)
        response = self._make_api_call(
            system_prompt=prompts["system"],
            user_prompt=prompts["user"],
            temperature=0.2,  # Very low temperature for consistent validation
            max_tokens=1000,
        )

        if response.success and response.content:
            try:
                json.loads(response.content)
                logger.info("Content validation completed successfully")
            except json.JSONDecodeError as e:
                logger.error(f"Invalid validation response: {e}")
                response.success = False
                response.error_message = "Invalid validation response format"

        return response


class LLMClientFactory:
    """Factory class for creating LLM clients."""

    @staticmethod
    def create_client(
        provider: str = "openai", api_config: Optional[APIConfig] = None, **kwargs: Any
    ) -> BaseLLMClient:
        """
        Create an LLM client for the specified provider.

        Args:
            provider: LLM provider name ("openai")
            api_config: APIConfig instance for configuration
            **kwargs: Additional configuration options

        Returns:
            Configured LLM client

        Raises:
            ValueError: If provider is not supported
        """
        if provider.lower() == "openai":
            return OpenAIClient(api_config=api_config, **kwargs)
        else:
            raise ValueError(f"Unsupported LLM provider: {provider}")


class LLMManager:
    """
    High-level manager for LLM operations.

    Provides a simplified interface for all LLM-related operations
    with built-in error handling and logging.
    """

    def __init__(
        self,
        provider: str = "openai",
        api_config: Optional[APIConfig] = None,
        **client_kwargs: Any,
    ) -> None:
        """
        Initialize LLM manager.

        Args:
            provider: LLM provider to use
            api_config: APIConfig instance for configuration
            **client_kwargs: Arguments to pass to the client
        """
        self.client = LLMClientFactory.create_client(
            provider, api_config, **client_kwargs
        )
        self.provider = provider
        logger.info(f"Initialized LLM manager with provider: {provider}")

    def generate_questions(
        self,
        topic: str,
        difficulty: int = 3,
        question_count: int = 5,
        focus_areas: Optional[List[str]] = None,
    ) -> Tuple[bool, Optional[List[Dict[str, Any]]], Optional[str]]:
        """
        Generate questions for a topic with enhanced parameters.

        Args:
            topic: Topic to generate questions about
            difficulty: Difficulty level (1-5)
            question_count: Number of questions to generate
            focus_areas: Specific areas to focus on

        Returns:
            Tuple of (success, questions_list, error_message)
        """
        response = self.client.generate_questions(
            topic=topic,
            difficulty=difficulty,
            question_count=question_count,
            focus_areas=focus_areas,
        )

        if response.success and response.content:
            try:
                data = json.loads(response.content)
                questions = data.get("questions", [])

                # Additional validation
                if len(questions) != question_count:
                    logger.warning(
                        f"Expected {question_count} questions, got {len(questions)}"
                    )

                return True, questions, None
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse LLM response: {e}")
                return False, None, f"Failed to parse LLM response: {str(e)}"
        else:
            return False, None, response.error_message or "Unknown error occurred"

    def evaluate_answer(
        self,
        question: str,
        reference_answer: str,
        student_answer: str,
        context: Optional[Dict[str, Any]] = None,
    ) -> Tuple[bool, Optional[Dict[str, Any]], Optional[str]]:
        """
        Evaluate a student's answer with optional context.

        Args:
            question: The question
            reference_answer: Reference answer
            student_answer: Student's answer
            context: Additional context (difficulty, topic, etc.)

        Returns:
            Tuple of (success, evaluation_dict, error_message)
        """
        response = self.client.evaluate_answer(
            question, reference_answer, student_answer, context
        )

        if response.success and response.content:
            try:
                evaluation = json.loads(response.content)

                # Additional validation for critical evaluation fields
                required_fields = ["is_correct", "score_percentage", "feedback"]
                missing_fields = [
                    field for field in required_fields if field not in evaluation
                ]

                if missing_fields:
                    logger.error(
                        f"Evaluation missing required fields: {missing_fields}"
                    )
                    return (
                        False,
                        None,
                        f"Invalid evaluation: missing {', '.join(missing_fields)}",
                    )

                return True, evaluation, None
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse evaluation response: {e}")
                return False, None, f"Failed to parse evaluation response: {str(e)}"
        else:
            return False, None, response.error_message or "Unknown error occurred"

    def validate_content(
        self, question: str, answer_content: str, topic: str
    ) -> Tuple[bool, Optional[Dict[str, Any]], Optional[str]]:
        """
        Validate question content.

        Args:
            question: Question to validate
            answer_content: Answer content to validate
            topic: Topic context

        Returns:
            Tuple of (success, validation_dict, error_message)
        """
        response = self.client.validate_content(question, answer_content, topic)

        if response.success and response.content:
            try:
                validation = json.loads(response.content)
                return True, validation, None
            except json.JSONDecodeError as e:
                return False, None, f"Failed to parse validation response: {str(e)}"
        else:
            return False, None, response.error_message or "Unknown error occurred"

    def get_client_info(self) -> Dict[str, Any]:
        """
        Get information about the current LLM client configuration.

        Returns:
            Dictionary with client information
        """
        info = {
            "provider": self.provider,
            "model": getattr(self.client, "model", "unknown"),
            "max_retries": getattr(self.client, "max_retries", "unknown"),
            "timeout": getattr(self.client, "timeout", "unknown"),
        }
        return info

    def test_connection(self) -> Tuple[bool, Optional[str]]:
        """
        Test the connection to the LLM service.

        Returns:
            Tuple of (success, error_message)
        """
        logger.info("Testing LLM connection")

        try:
            # Try a simple question generation as a connectivity test
            response = self.client.generate_questions(
                topic="mathematics", difficulty=1, question_count=1
            )

            if response.success:
                logger.info("LLM connection test successful")
                return True, None
            else:
                logger.warning(f"LLM connection test failed: {response.error_message}")
                return False, response.error_message

        except Exception as e:
            logger.error(f"LLM connection test error: {e}")
            return False, f"Connection test failed: {str(e)}"


class MockLLMClient(BaseLLMClient):
    """
    Mock LLM client for testing and development.
    
    Provides realistic mock responses without making actual API calls.
    Useful for testing and when API keys are not available.
    """
    
    def __init__(self) -> None:
        """Initialize mock LLM client."""
        logger.info("Initialized Mock LLM client")
        
    def generate_questions(
        self, 
        topic: str, 
        difficulty: int = 3, 
        question_count: int = 5, 
        focus_areas: Optional[List[str]] = None
    ) -> LLMResponse:
        """Generate mock questions for testing."""
        import time
        
        # Simulate API delay
        time.sleep(0.5)
        
        # Create mock questions in JSON format
        mock_questions = []
        
        # For simplicity, generate both types when possible
        if question_count >= 2:
            # Generate MCQ questions (half of requested count)
            mcq_count = max(1, question_count // 2)
            for i in range(min(mcq_count, 3)):
                mock_questions.append({
                    "id": f"mock_mcq_{i+1}",
                    "question": f"What is a fundamental concept {i+1} in {topic}?",
                    "type": "mcq",
                    "topic": topic,
                    "difficulty_level": difficulty,
                    "options": [
                        f"A) Basic principle A for {topic}",
                        f"B) Basic principle B for {topic}",
                        f"C) Basic principle C for {topic}",
                        f"D) Basic principle D for {topic}"
                    ],
                    "correct_answer": "A",
                    "explanation": f"This is the correct answer for {topic} concept {i+1}."
                })
            
            # Generate freeform questions (remaining count)
            freeform_count = question_count - len(mock_questions)
            for i in range(min(freeform_count, 2)):
                mock_questions.append({
                    "id": f"mock_freeform_{i+1}",
                    "question": f"Explain the importance of {topic} in application {i+1}.",
                    "type": "freeform",
                    "topic": topic,
                    "difficulty_level": difficulty,
                    "reference_answer": f"{topic} is important because it provides fundamental understanding and practical applications in various fields.",
                    "key_points": [f"concept_{i+1}", "application", "importance"]
                })
        else:
            # For single question, alternate based on topic
            if topic.lower() in ["history", "literature", "philosophy"]:
                # Generate freeform for subjects that typically have essay questions
                mock_questions.append({
                    "id": f"mock_freeform_1",
                    "question": f"Explain the importance of {topic} in modern context.",
                    "type": "freeform",
                    "topic": topic,
                    "difficulty_level": difficulty,
                    "reference_answer": f"{topic} is important because it provides fundamental understanding and practical applications in various fields.",
                    "key_points": ["concept", "application", "importance"]
                })
            else:
                # Generate MCQ for other subjects
                mock_questions.append({
                    "id": f"mock_mcq_1",
                    "question": f"What is a fundamental concept in {topic}?",
                    "type": "mcq",
                    "topic": topic,
                    "difficulty_level": difficulty,
                    "options": [
                        f"A) Basic principle A for {topic}",
                        f"B) Basic principle B for {topic}",
                        f"C) Basic principle C for {topic}",
                        f"D) Basic principle D for {topic}"
                    ],
                    "correct_answer": "A",
                    "explanation": f"This is the correct answer for {topic} concept."
                })
        
        mock_content = json.dumps({
            "questions": mock_questions,
            "topic": topic,
            "difficulty": difficulty,
            "total_generated": len(mock_questions)
        }, indent=2)
        
        return LLMResponse(
            success=True,
            content=mock_content,
            tokens_used=250,
            response_time=0.5,
            model_used="mock-gpt-4o-mini"
        )
        
    def evaluate_answer(
        self, 
        question: str, 
        reference_answer: str, 
        student_answer: str,
        context: Optional[Dict[str, Any]] = None
    ) -> LLMResponse:
        """Evaluate student answer with mock response."""
        import time
        
        # Simulate API delay
        time.sleep(0.3)
        
        # Simple mock evaluation based on similarity
        similarity_score = 0.8  # Mock score
        
        mock_result = {
            "score": similarity_score,
            "feedback": "Your answer demonstrates good understanding of the concept. You've covered the main points from the reference answer.",
            "areas_for_improvement": [
                "Add more specific examples",
                "Include technical details where appropriate",
                "Connect to broader concepts"
            ],
            "strengths": [
                "Clear understanding of core concepts",
                "Good structure and organization"
            ],
            "is_correct": similarity_score >= 0.7
        }
        
        mock_content = json.dumps(mock_result, indent=2)
        
        
        return LLMResponse(
            success=True,
            content=mock_content,
            tokens_used=150,
            response_time=0.3,
            model_used="mock-gpt-4o-mini"
        )
        
    def validate_content(
        self, question: str, answer_content: str, topic: str
    ) -> LLMResponse:
        """Validate content with mock response."""
        import time
        
        # Simulate API delay
        time.sleep(0.2)
        
        mock_result = {
            "status": "VALID",
            "quality_score": 85,
            "assessment": [
                "Question is well-structured and appropriate for the topic",
                "Answer content is accurate and comprehensive",
                "Difficulty level is suitable",
                "Language is clear and professional"
            ],
            "suggestions": [
                "Question structure is good",
                "Answer provides adequate detail",
                "Content is factually accurate"
            ],
            "is_valid": True
        }
        
        mock_content = json.dumps(mock_result, indent=2)
        
        return LLMResponse(
            success=True,
            content=mock_content,
            tokens_used=100,
            response_time=0.2,
            model_used="mock-gpt-4o-mini"
        )
