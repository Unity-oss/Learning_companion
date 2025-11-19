"""
LLM Client for AI-Powered Learning Companion.

This module handles all interactions with Large Language Models (LLMs)
including OpenAI GPT models and other compatible APIs for question generation
and answer evaluation.
"""

import json
import os
import time
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from abc import ABC, abstractmethod

import openai
from openai import OpenAI
import requests
from requests.exceptions import RequestException, HTTPError, Timeout

from config.logging_config import get_logger
from Prompts.prompts import (
    get_question_generation_prompt,
    get_answer_evaluation_prompt,
    get_content_validation_prompt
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
    def generate_questions(self, topic: str) -> LLMResponse:
        """Generate questions for a given topic."""
        pass
    
    @abstractmethod
    def evaluate_answer(self, question: str, reference_answer: str, student_answer: str) -> LLMResponse:
        """Evaluate a student's freeform answer."""
        pass
    
    @abstractmethod
    def validate_content(self, question: str, answer_content: str, topic: str) -> LLMResponse:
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
        api_key: Optional[str] = None,
        model: str = "gpt-4o-mini",
        max_retries: int = 3,
        retry_delay: float = 1.0,
        timeout: int = 30
    ):
        """
        Initialize OpenAI client.
        
        Args:
            api_key: OpenAI API key (if None, reads from environment)
            model: Model to use for requests
            max_retries: Maximum number of retry attempts
            retry_delay: Delay between retries in seconds
            timeout: Request timeout in seconds
        """
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.model = model
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        self.timeout = timeout
        
        if not self.api_key:
            raise ValueError("OpenAI API key is required. Set OPENAI_API_KEY environment variable or pass api_key parameter.")
        
        # Initialize OpenAI client
        self.client = OpenAI(api_key=self.api_key)
        
        logger.info(f"Initialized OpenAI client with model: {self.model}")
    
    def _make_api_call(
        self,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.7,
        max_tokens: int = 1500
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
                logger.debug(f"Making OpenAI API call (attempt {attempt + 1}/{self.max_retries + 1})")
                
                response = self.client.chat.completions.create(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    temperature=temperature,
                    max_tokens=max_tokens,
                    timeout=self.timeout
                )
                
                response_time = time.time() - start_time
                content = response.choices[0].message.content
                tokens_used = response.usage.total_tokens if response.usage else 0
                
                logger.info(f"OpenAI API call successful. Tokens used: {tokens_used}, Response time: {response_time:.2f}s")
                
                return LLMResponse(
                    success=True,
                    content=content,
                    tokens_used=tokens_used,
                    response_time=response_time,
                    model_used=self.model
                )
                
            except openai.RateLimitError as e:
                logger.warning(f"Rate limit exceeded (attempt {attempt + 1}): {e}")
                if attempt < self.max_retries:
                    wait_time = self.retry_delay * (2 ** attempt)  # Exponential backoff
                    logger.info(f"Waiting {wait_time}s before retry...")
                    time.sleep(wait_time)
                    continue
                else:
                    return LLMResponse(
                        success=False,
                        error_message=f"Rate limit exceeded after {self.max_retries} retries",
                        response_time=time.time() - start_time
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
                        response_time=time.time() - start_time
                    )
            
            except Exception as e:
                logger.error(f"Unexpected error during API call (attempt {attempt + 1}): {e}")
                if attempt < self.max_retries:
                    time.sleep(self.retry_delay)
                    continue
                else:
                    return LLMResponse(
                        success=False,
                        error_message=f"Unexpected error: {str(e)}",
                        response_time=time.time() - start_time
                    )
        
        return LLMResponse(
            success=False,
            error_message="Max retries exceeded",
            response_time=time.time() - start_time
        )
    
    def generate_questions(self, topic: str) -> LLMResponse:
        """
        Generate educational questions for a given topic.
        
        Args:
            topic: The topic to generate questions about
            
        Returns:
            LLMResponse containing generated questions in JSON format
        """
        logger.info(f"Generating questions for topic: {topic}")
        
        prompts = get_question_generation_prompt(topic)
        response = self._make_api_call(
            system_prompt=prompts["system"],
            user_prompt=prompts["user"],
            temperature=0.8,  # Higher creativity for question generation
            max_tokens=2000
        )
        
        if response.success and response.content:
            # Validate that the response is valid JSON
            try:
                json.loads(response.content)
                logger.info("Questions generated successfully")
            except json.JSONDecodeError as e:
                logger.error(f"Invalid JSON response from LLM: {e}")
                response.success = False
                response.error_message = "LLM returned invalid JSON format"
        
        return response
    
    def evaluate_answer(self, question: str, reference_answer: str, student_answer: str) -> LLMResponse:
        """
        Evaluate a student's freeform answer against a reference answer.
        
        Args:
            question: The original question
            reference_answer: The reference/correct answer
            student_answer: The student's submitted answer
            
        Returns:
            LLMResponse containing evaluation results in JSON format
        """
        logger.info("Evaluating student answer")
        
        prompts = get_answer_evaluation_prompt(question, reference_answer, student_answer)
        response = self._make_api_call(
            system_prompt=prompts["system"],
            user_prompt=prompts["user"],
            temperature=0.3,  # Lower temperature for consistent evaluation
            max_tokens=800
        )
        
        if response.success and response.content:
            # Validate JSON response
            try:
                eval_data = json.loads(response.content)
                # Validate required fields
                required_fields = ["is_correct", "score_percentage", "feedback"]
                if not all(field in eval_data for field in required_fields):
                    raise ValueError(f"Missing required fields: {required_fields}")
                logger.info("Answer evaluation completed successfully")
            except (json.JSONDecodeError, ValueError) as e:
                logger.error(f"Invalid evaluation response: {e}")
                response.success = False
                response.error_message = f"Invalid evaluation format: {str(e)}"
        
        return response
    
    def validate_content(self, question: str, answer_content: str, topic: str) -> LLMResponse:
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
            max_tokens=1000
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
        provider: str = "openai",
        api_key: Optional[str] = None,
        **kwargs
    ) -> BaseLLMClient:
        """
        Create an LLM client for the specified provider.
        
        Args:
            provider: LLM provider name ("openai")
            api_key: API key for the provider
            **kwargs: Additional configuration options
            
        Returns:
            Configured LLM client
            
        Raises:
            ValueError: If provider is not supported
        """
        if provider.lower() == "openai":
            return OpenAIClient(api_key=api_key, **kwargs)
        else:
            raise ValueError(f"Unsupported LLM provider: {provider}")


class LLMManager:
    """
    High-level manager for LLM operations.
    
    Provides a simplified interface for all LLM-related operations
    with built-in error handling and logging.
    """
    
    def __init__(self, provider: str = "openai", **client_kwargs):
        """
        Initialize LLM manager.
        
        Args:
            provider: LLM provider to use
            **client_kwargs: Arguments to pass to the client
        """
        self.client = LLMClientFactory.create_client(provider, **client_kwargs)
        self.provider = provider
        logger.info(f"Initialized LLM manager with provider: {provider}")
    
    def generate_questions(self, topic: str) -> Tuple[bool, Optional[List[Dict]], Optional[str]]:
        """
        Generate questions for a topic.
        
        Args:
            topic: Topic to generate questions about
            
        Returns:
            Tuple of (success, questions_list, error_message)
        """
        response = self.client.generate_questions(topic)
        
        if response.success and response.content:
            try:
                data = json.loads(response.content)
                questions = data.get("questions", [])
                return True, questions, None
            except json.JSONDecodeError as e:
                return False, None, f"Failed to parse LLM response: {str(e)}"
        else:
            return False, None, response.error_message or "Unknown error occurred"
    
    def evaluate_answer(
        self,
        question: str,
        reference_answer: str,
        student_answer: str
    ) -> Tuple[bool, Optional[Dict], Optional[str]]:
        """
        Evaluate a student's answer.
        
        Args:
            question: The question
            reference_answer: Reference answer
            student_answer: Student's answer
            
        Returns:
            Tuple of (success, evaluation_dict, error_message)
        """
        response = self.client.evaluate_answer(question, reference_answer, student_answer)
        
        if response.success and response.content:
            try:
                evaluation = json.loads(response.content)
                return True, evaluation, None
            except json.JSONDecodeError as e:
                return False, None, f"Failed to parse evaluation response: {str(e)}"
        else:
            return False, None, response.error_message or "Unknown error occurred"
    
    def validate_content(
        self,
        question: str,
        answer_content: str,
        topic: str
    ) -> Tuple[bool, Optional[Dict], Optional[str]]:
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