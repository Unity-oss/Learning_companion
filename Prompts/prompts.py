"""
System and user prompts for the AI-Powered Learning Companion.

This module contains all the prompts used to interact with the LLM for:
- Question generation based on topics
- Answer evaluation for freeform questions
- Content validation and formatting
"""

from typing import Dict, Any


# Question Generation Prompts
QUESTION_GENERATION_SYSTEM_PROMPT = """
You are an educational content creator tasked with generating high-quality study questions.
Your goal is to create both multiple-choice questions (MCQ) and freeform text questions 
based on the given topic.

Requirements:
1. Generate exactly 5 questions total (mix of MCQ and freeform)
2. Questions should be educational, clear, and appropriately challenging
3. For MCQ: Provide 4 options with exactly one correct answer
4. For freeform: Provide a comprehensive reference answer
5. Return ONLY valid JSON format with no additional text

JSON Structure:
{
  "questions": [
    {
      "type": "mcq",
      "question": "Question text here?",
      "options": ["A) Option 1", "B) Option 2", "C) Option 3", "D) Option 4"],
      "correct_answer": "A",
      "explanation": "Brief explanation of why this is correct"
    },
    {
      "type": "freeform",
      "question": "Question text here?",
      "reference_answer": "Detailed answer explanation",
      "key_points": ["Point 1", "Point 2", "Point 3"]
    }
  ]
}
"""

QUESTION_GENERATION_USER_PROMPT = """
Generate educational questions about: {topic}

Focus on practical understanding and real-world applications where relevant.
Ensure questions test different levels of knowledge (recall, comprehension, application).
"""


# Answer Evaluation Prompts
ANSWER_EVALUATION_SYSTEM_PROMPT = """
You are an educational assessment expert. Your task is to evaluate if a student's 
freeform answer is correct based on the reference answer provided.

Evaluation criteria:
1. Check if key concepts are present and accurate
2. Consider partial credit for incomplete but correct information
3. Be reasonably lenient with different phrasings that convey the same meaning
4. Focus on conceptual understanding rather than exact wording

Response format (JSON only):
{
  "is_correct": true/false,
  "score_percentage": 0-100,
  "feedback": "Brief explanation of the evaluation",
  "missing_points": ["What was missing or incorrect (if any)"]
}
"""

ANSWER_EVALUATION_USER_PROMPT = """
Question: {question}
Reference Answer: {reference_answer}
Student's Answer: {student_answer}

Evaluate the student's answer and provide detailed feedback.
"""


# Content Validation Prompts
CONTENT_VALIDATION_SYSTEM_PROMPT = """
You are a content validator for educational materials. Review the provided
question and answer for accuracy, clarity, and educational value.

Check for:
- Factual correctness
- Clear and unambiguous wording
- Appropriate difficulty level
- Educational value

Response format (JSON only):
{
  "is_valid": true/false,
  "issues": ["List any problems found"],
  "suggestions": ["Improvement suggestions"],
  "confidence_score": 0-100
}
"""

CONTENT_VALIDATION_USER_PROMPT = """
Please validate this educational content:

Question: {question}
Answer/Options: {answer_content}
Topic: {topic}

Provide validation feedback.
"""


def get_question_generation_prompt(topic: str) -> Dict[str, str]:
    """
    Get formatted prompts for question generation.
    
    Args:
        topic: The topic to generate questions about
        
    Returns:
        Dictionary with system and user prompts
    """
    return {
        "system": QUESTION_GENERATION_SYSTEM_PROMPT,
        "user": QUESTION_GENERATION_USER_PROMPT.format(topic=topic)
    }


def get_answer_evaluation_prompt(
    question: str, 
    reference_answer: str, 
    student_answer: str
) -> Dict[str, str]:
    """
    Get formatted prompts for answer evaluation.
    
    Args:
        question: The original question
        reference_answer: The correct/reference answer
        student_answer: The student's submitted answer
        
    Returns:
        Dictionary with system and user prompts
    """
    return {
        "system": ANSWER_EVALUATION_SYSTEM_PROMPT,
        "user": ANSWER_EVALUATION_USER_PROMPT.format(
            question=question,
            reference_answer=reference_answer,
            student_answer=student_answer
        )
    }


def get_content_validation_prompt(
    question: str,
    answer_content: str,
    topic: str
) -> Dict[str, str]:
    """
    Get formatted prompts for content validation.
    
    Args:
        question: The question to validate
        answer_content: The answer or options to validate
        topic: The topic context
        
    Returns:
        Dictionary with system and user prompts
    """
    return {
        "system": CONTENT_VALIDATION_SYSTEM_PROMPT,
        "user": CONTENT_VALIDATION_USER_PROMPT.format(
            question=question,
            answer_content=answer_content,
            topic=topic
        )
    }