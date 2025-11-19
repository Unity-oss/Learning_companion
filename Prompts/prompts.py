"""
System and user prompts for the AI-Powered Learning Companion.

This module contains all the prompts used to interact with the LLM for:
- Question generation based on topics
- Answer evaluation for freeform questions
- Content validation and formatting
"""

from typing import Dict, Any, List, Tuple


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


# Advanced Question Generation Prompts for specific difficulty levels
DIFFICULTY_SPECIFIC_PROMPTS = {
    1: "Focus on basic recall and fundamental concepts. Questions should test memory and recognition.",
    2: "Include simple application of concepts. Questions should test basic understanding.",
    3: "Mix recall, comprehension, and application. Questions should test solid understanding.",
    4: "Emphasize analysis and synthesis. Questions should challenge deeper thinking.",
    5: "Focus on evaluation, creation, and complex problem-solving. Questions should be challenging."
}

# Topic-specific prompt modifiers
TOPIC_MODIFIERS = {
    "programming": "Include practical coding examples and real-world scenarios.",
    "mathematics": "Include step-by-step problem solving and formula application.",
    "science": "Include experimental thinking and scientific method application.",
    "history": "Include cause-and-effect relationships and historical analysis.",
    "language": "Include grammar rules, vocabulary, and communication skills.",
}


def get_enhanced_question_generation_prompt(
    topic: str, 
    difficulty: int = 3, 
    question_count: int = 5,
    focus_areas: list = None
) -> Dict[str, str]:
    """
    Get enhanced prompts for question generation with difficulty and focus control.
    
    Args:
        topic: The topic to generate questions about
        difficulty: Difficulty level (1-5)
        question_count: Number of questions to generate
        focus_areas: Specific areas to focus on
        
    Returns:
        Dictionary with system and user prompts
    """
    difficulty_instruction = DIFFICULTY_SPECIFIC_PROMPTS.get(difficulty, DIFFICULTY_SPECIFIC_PROMPTS[3])
    
    # Detect topic type for specific modifiers
    topic_modifier = ""
    for topic_type, modifier in TOPIC_MODIFIERS.items():
        if topic_type.lower() in topic.lower():
            topic_modifier = f"\n\nSpecial Instructions: {modifier}"
            break
    
    focus_instruction = ""
    if focus_areas:
        focus_instruction = f"\n\nFocus Areas: Pay special attention to these aspects: {', '.join(focus_areas)}"
    
    enhanced_system_prompt = f"""{QUESTION_GENERATION_SYSTEM_PROMPT}

Difficulty Level Instructions (Level {difficulty}/5):
{difficulty_instruction}{topic_modifier}{focus_instruction}

Generate exactly {question_count} questions with appropriate difficulty distribution.
"""
    
    enhanced_user_prompt = f"""{QUESTION_GENERATION_USER_PROMPT.format(topic=topic)}

Target difficulty: {difficulty}/5
Question count: {question_count}
"""
    
    return {
        "system": enhanced_system_prompt,
        "user": enhanced_user_prompt
    }


def get_contextual_evaluation_prompt(
    question: str,
    reference_answer: str,
    student_answer: str,
    context: Dict[str, Any] = None
) -> Dict[str, str]:
    """
    Get evaluation prompts with additional context for more accurate assessment.
    
    Args:
        question: The original question
        reference_answer: The correct/reference answer
        student_answer: The student's submitted answer
        context: Additional context (difficulty level, topic, etc.)
        
    Returns:
        Dictionary with system and user prompts
    """
    context_info = ""
    if context:
        if 'difficulty' in context:
            context_info += f"\nQuestion Difficulty: {context['difficulty']}/5"
        if 'topic' in context:
            context_info += f"\nTopic Area: {context['topic']}"
        if 'key_points' in context:
            context_info += f"\nKey Points to Look For: {', '.join(context['key_points'])}"
    
    enhanced_system_prompt = f"""{ANSWER_EVALUATION_SYSTEM_PROMPT}
{context_info}

Adjust evaluation strictness based on difficulty level and topic complexity.
"""
    
    return {
        "system": enhanced_system_prompt,
        "user": ANSWER_EVALUATION_USER_PROMPT.format(
            question=question,
            reference_answer=reference_answer,
            student_answer=student_answer
        )
    }


# Error handling and retry prompts
RETRY_PROMPTS = {
    "invalid_json": """
Your previous response was not valid JSON. Please ensure your response is ONLY valid JSON format with no additional text.
Use this exact structure:
{
  "questions": [...]
}
""",
    
    "insufficient_questions": """
You provided fewer questions than requested. Please generate the exact number of questions specified.
""",
    
    "missing_fields": """
Your response was missing required fields. Ensure each question has all necessary properties:
- For MCQ: type, question, options (4 items), correct_answer, explanation
- For freeform: type, question, reference_answer, key_points
"""
}


def get_retry_prompt(original_prompt: Dict[str, str], error_type: str) -> Dict[str, str]:
    """
    Get a retry prompt with additional instructions based on the error.
    
    Args:
        original_prompt: The original prompt that failed
        error_type: Type of error encountered
        
    Returns:
        Enhanced prompt with retry instructions
    """
    retry_instruction = RETRY_PROMPTS.get(error_type, "Please try again with correct format.")
    
    enhanced_system_prompt = f"""{original_prompt['system']}

IMPORTANT RETRY INSTRUCTION:
{retry_instruction}
"""
    
    return {
        "system": enhanced_system_prompt,
        "user": original_prompt['user']
    }


# Validation prompts for different question types
def validate_question_format(question_data: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """
    Validate question data format and completeness.
    
    Args:
        question_data: Question data to validate
        
    Returns:
        Tuple of (is_valid, error_messages)
    """
    errors = []
    
    # Check required fields
    if 'type' not in question_data:
        errors.append("Missing 'type' field")
    
    if 'question' not in question_data or not question_data['question'].strip():
        errors.append("Missing or empty 'question' field")
    
    question_type = question_data.get('type', '').lower()
    
    if question_type == 'mcq':
        if 'options' not in question_data:
            errors.append("MCQ questions must have 'options' field")
        elif not isinstance(question_data['options'], list) or len(question_data['options']) != 4:
            errors.append("MCQ questions must have exactly 4 options")
        
        if 'correct_answer' not in question_data:
            errors.append("MCQ questions must have 'correct_answer' field")
    
    elif question_type == 'freeform':
        if 'reference_answer' not in question_data or not question_data['reference_answer'].strip():
            errors.append("Freeform questions must have 'reference_answer' field")
    
    else:
        errors.append(f"Invalid question type: {question_type}. Must be 'mcq' or 'freeform'")
    
    return len(errors) == 0, errors