# Usage Examples and Screenshots

This document provides comprehensive usage examples and visual guides for the AI-Powered Learning Companion application.

## Table of Contents

1. [Getting Started](#getting-started)
2. [Question Generation Examples](#question-generation-examples)
3. [Practice Mode Examples](#practice-mode-examples)
4. [Test Mode Examples](#test-mode-examples)
5. [Statistics and Analytics](#statistics-and-analytics)
6. [Question Management](#question-management)
7. [CLI Tools Usage](#cli-tools-usage)
8. [Advanced Workflows](#advanced-workflows)

## Getting Started

### First Launch

When you first run the application with `python main.py`, you'll see:

```
AI-Powered Learning Companion
=============================

Welcome! This is your first time using the application.
Let's set up your learning environment.

1. Generate Questions
2. Practice Mode
3. Test Mode
4. View Statistics
5. Manage Questions
6. Exit

Choose an option (1-6): 
```

### Initial Setup Workflow

1. **Start with Question Generation** (Option 1)
2. **Create some practice questions** on topics you're learning
3. **Use Practice Mode** (Option 2) to test your knowledge
4. **Review Statistics** (Option 4) to track progress

## Question Generation Examples

### Example 1: Programming Questions

```
Choose an option (1-6): 1

=== Generate Questions ===

Enter the topic for questions: Python functions

How many questions would you like to generate? (1-10): 5

Select question types:
1. Multiple Choice Questions (MCQ)
2. Free-form Questions
3. Both types
Choose (1-3): 3

Generating 5 questions on "Python functions"...
⏳ Please wait while AI generates your questions...

✅ Successfully generated 5 questions!

--- Generated Questions Preview ---

Question 1 (MCQ):
What is the correct syntax for defining a function in Python?

A) function myFunc():
B) def myFunc():
C) define myFunc():
D) create myFunc():

Correct Answer: B) def myFunc():

Question 2 (Freeform):
Explain what *args and **kwargs are used for in Python function definitions.

Reference Answer: *args allows a function to accept any number of positional arguments, while **kwargs allows it to accept any number of keyword arguments. This provides flexibility in function calls.

Question 3 (MCQ):
Which keyword is used to return a value from a function?
A) yield
B) return
C) output
D) give

Correct Answer: B) return

Would you like to:
1. Save all questions
2. Edit questions before saving
3. Regenerate questions
4. Discard and return to main menu

Choose (1-4): 1

✅ All 5 questions saved successfully!
📊 You now have 5 questions in your database.

Press Enter to return to main menu...
```

### Example 2: History Questions

```
Enter the topic for questions: World War II causes

How many questions would you like to generate? (1-10): 3

Select question types:
1. Multiple Choice Questions (MCQ)
2. Free-form Questions
3. Both types
Choose (1-3): 2

Generating 3 questions on "World War II causes"...

--- Generated Questions Preview ---

Question 1 (Freeform):
Analyze the role of the Treaty of Versailles in contributing to the outbreak of World War II.

Reference Answer: The Treaty of Versailles created harsh conditions for Germany including territorial losses, military restrictions, and war reparations. This fostered resentment and economic instability that Hitler exploited to gain power and justify aggressive expansion.

Question 2 (Freeform):
Explain how appeasement policies contributed to the start of World War II.

Reference Answer: Appeasement, particularly Britain and France allowing Hitler to occupy the Rhineland, annex Austria, and take the Sudetenland, emboldened Nazi aggression. This policy failed to stop Hitler early when resistance might have been effective.

Question 3 (Freeform):
Describe the immediate trigger that led to the declaration of war in September 1939.

Reference Answer: Germany's invasion of Poland on September 1, 1939, triggered Britain and France to declare war on Germany on September 3, 1939, as they had guaranteed Poland's independence.

Would you like to:
1. Save all questions
2. Edit questions before saving
3. Regenerate questions
4. Discard and return to main menu

Choose (1-4): 2
```

### Question Editing Interface

```
--- Edit Questions ---

Question 1: Analyze the role of the Treaty of Versailles...

1. Edit question text
2. Edit reference answer
3. Mark as acceptable
4. Delete this question
5. Next question

Choose (1-5): 1

Current question text:
"Analyze the role of the Treaty of Versailles in contributing to the outbreak of World War II."

Enter new question text (or press Enter to keep current):
How did the Treaty of Versailles contribute to conditions that led to World War II?

✅ Question text updated!

1. Edit question text
2. Edit reference answer
3. Mark as acceptable
4. Delete this question
5. Next question

Choose (1-5): 3

✅ Question marked as acceptable!

Moving to next question...
```

## Practice Mode Examples

### Adaptive Practice Session

```
Choose an option (1-6): 2

=== Practice Mode ===

You have 8 enabled questions available for practice.

How many questions for this practice session? (1-10): 5

Starting adaptive practice session...
Questions will be selected based on your performance.

📊 Session Progress: 0/5 completed

--- Question 1/5 ---
Topic: Python functions
Difficulty: ⭐⭐ (You've answered this incorrectly before)

What is the correct syntax for defining a function in Python?

A) function myFunc():
B) def myFunc():
C) define myFunc():
D) create myFunc():

Your answer (A-D): B

✅ Correct! Well done!

💡 Explanation: In Python, functions are defined using the 'def' keyword followed by the function name and parentheses.

📊 Session Progress: 1/5 completed (100% so far)

--- Question 2/5 ---
Topic: World War II causes  
Difficulty: ⭐⭐⭐ (Never attempted - new question)

How did the Treaty of Versailles contribute to conditions that led to World War II?

Your answer: The Treaty of Versailles imposed harsh penalties on Germany including massive reparations and territory losses. This created economic hardship and national resentment that Hitler used to gain support and justify his aggressive policies.

⏳ Evaluating your answer using AI...

✅ Excellent answer! 

🤖 AI Feedback: Your response correctly identifies the key elements - harsh penalties, economic impact, and political consequences. You demonstrate good understanding of the cause-and-effect relationship between the treaty and later events.

📊 Session Progress: 2/5 completed (100% so far)

--- Question 3/5 ---
Topic: Python functions
Difficulty: ⭐ (You usually get this right)

Which keyword is used to return a value from a function?

A) yield
B) return
C) output  
D) give

Your answer (A-D): B

✅ Correct!

📊 Session Progress: 3/5 completed (100% so far)

--- Question 4/5 ---
Topic: World War II causes
Difficulty: ⭐⭐⭐ (Previous attempts: 1/3 correct)

Describe the immediate trigger that led to the declaration of war in September 1939.

Your answer: Germany invaded Poland

⏳ Evaluating your answer using AI...

⚠️ Partially correct, but could be more complete.

🤖 AI Feedback: You correctly identified Germany's invasion of Poland as the trigger. However, a complete answer would mention the specific date (September 1, 1939) and that Britain and France declared war on September 3, 1939, fulfilling their guarantee of Poland's independence.

📊 Session Progress: 4/5 completed (75% so far)

--- Question 5/5 ---
Topic: Python functions  
Difficulty: ⭐⭐⭐ (Recent mistakes on this topic)

Explain what *args and **kwargs are used for in Python function definitions.

Your answer: *args lets you pass a variable number of arguments to a function, while **kwargs lets you pass keyword arguments with names.

⏳ Evaluating your answer using AI...

✅ Good answer!

🤖 AI Feedback: You correctly understand the basic concept. *args handles variable positional arguments and **kwargs handles variable keyword arguments. Your explanation covers the essential functionality.

📊 Session Progress: 5/5 completed (80% overall)

=== Practice Session Complete! ===

📊 Session Summary:
- Questions answered: 5
- Correct answers: 4
- Session score: 80%
- Topics practiced: Python functions (3), World War II causes (2)

🎯 Performance Analysis:
- Strong areas: Python syntax, basic concepts
- Improvement areas: Historical details and completeness

📈 Progress Updates:
- 2 questions improved in difficulty ranking
- 1 question needs more practice
- Overall success rate increased by 3%

🎉 Great job! Keep practicing to master these topics.

Press Enter to return to main menu...
```

## Test Mode Examples

### Formal Test Session

```
Choose an option (1-6): 3

=== Test Mode ===

You have 8 enabled questions available for testing.

How many questions for this test? (1-10): 5

📝 Starting formal test session...

⚠️ Test Rules:
- No immediate feedback during the test
- No hints or explanations
- Final score will be calculated at the end
- Results will be saved to your test history

Ready to begin? (Y/n): Y

🕐 Test started at: 2024-11-19 15:30:45

--- Question 1/5 ---
Topic: Python functions

What is the correct syntax for defining a function in Python?

A) function myFunc():
B) def myFunc():  
C) define myFunc():
D) create myFunc():

Your answer (A-D): B

--- Question 2/5 ---  
Topic: World War II causes

How did the Treaty of Versailles contribute to conditions that led to World War II?

Your answer: The treaty imposed harsh reparations and territorial losses on Germany, creating economic hardship and resentment that Hitler exploited to gain power and justify aggression.

--- Question 3/5 ---
Topic: Python functions

Which keyword is used to return a value from a function?

A) yield
B) return
C) output
D) give

Your answer (A-D): B

--- Question 4/5 ---
Topic: World War II causes

Describe the immediate trigger that led to the declaration of war in September 1939.

Your answer: Germany invaded Poland on September 1, 1939, causing Britain and France to declare war on September 3, 1939.

--- Question 5/5 ---
Topic: Python functions

Explain what *args and **kwargs are used for in Python function definitions.

Your answer: *args allows functions to accept variable positional arguments, **kwargs allows variable keyword arguments with names.

🕐 Test completed at: 2024-11-19 15:35:12
⏱️ Test duration: 4 minutes 27 seconds

⏳ Evaluating test responses...

=== TEST RESULTS ===

📊 Final Score: 90% (4.5/5 questions correct)

📝 Question-by-Question Results:

✅ Question 1 (MCQ): Correct
   Topic: Python functions
   
✅ Question 2 (Freeform): Excellent  
   Topic: World War II causes
   AI Score: 95% - Comprehensive and accurate answer
   
✅ Question 3 (MCQ): Correct
   Topic: Python functions
   
✅ Question 4 (Freeform): Excellent
   Topic: World War II causes  
   AI Score: 100% - Complete answer with specific dates
   
⚠️ Question 5 (Freeform): Good
   Topic: Python functions
   AI Score: 75% - Correct but could be more detailed

📈 Performance by Topic:
- Python functions: 88% (2.75/3 correct)
- World War II causes: 98% (1.95/2 correct)

🎯 Comparison to Previous Tests:
- Previous best: 75% (Test on 2024-11-18)
- Improvement: +15 percentage points
- Current streak: 2 improving tests

💾 Test results saved to: data/test_results.txt

🎉 Excellent performance! You're showing strong improvement.

Press Enter to return to main menu...
```

## Statistics and Analytics

### Comprehensive Statistics View

```
Choose an option (1-6): 4

=== Learning Statistics ===

📊 Overview
=============
Total Questions: 15
Enabled Questions: 12
Disabled Questions: 3
Database created: 2024-11-15

📈 Performance Summary
======================
Total Practice Attempts: 127
Total Correct Answers: 98
Overall Success Rate: 77.2%
Current Learning Streak: 8 correct answers

🎯 Test Performance
===================
Tests Taken: 5
Best Test Score: 95% (2024-11-19)
Average Test Score: 78.4%
Recent Test Trend: ↗️ Improving

📚 Questions by Topic
=====================
Python functions: 8 questions (53%)
├─ Success rate: 82.5%
├─ Attempts: 45
└─ Last practiced: 2024-11-19

World War II causes: 4 questions (27%)  
├─ Success rate: 68.8%
├─ Attempts: 32
└─ Last practiced: 2024-11-19

Calculus derivatives: 3 questions (20%)
├─ Success rate: 71.4%
├─ Attempts: 14  
└─ Last practiced: 2024-11-18

📊 Question Performance Distribution
====================================
🟢 Excellent (90%+ success): 5 questions
   - Function syntax basics
   - Return statement usage  
   - Variable arguments (*args)
   - WWII timeline events
   - Basic derivative rules

🟡 Good (70-89% success): 4 questions  
   - Function documentation
   - Keyword arguments (**kwargs)
   - Treaty of Versailles impact
   - Chain rule applications

🔴 Needs Work (<70% success): 3 questions
   - Advanced function decorators
   - Appeasement policies analysis  
   - Implicit differentiation

⭐ Recent Activity
==================
📅 Today (2024-11-19):
- Practice sessions: 2
- Questions practiced: 10
- Test sessions: 1  
- New questions added: 5

📅 This Week:
- Practice sessions: 8
- Total practice time: ~45 minutes
- Questions practiced: 42
- Success rate: 81.0%
- Topics covered: 3

🎯 Personalized Recommendations
===============================
1. 🔴 Focus on "Advanced function decorators" - only 45% success rate
2. 📚 Practice more "Appeasement policies analysis" - attempted only 3 times
3. ⭐ Great progress on "Python functions" - keep it up!
4. 📈 Your test scores are improving - consider taking longer tests
5. 🕒 Try practicing in the morning - your success rate is 12% higher then

🏆 Achievements Unlocked
========================
✅ First Steps: Generated your first question
✅ Dedicated Learner: 7-day practice streak
✅ Improving Student: Test score increased by 15%
✅ Topic Explorer: Practiced 3+ different topics
🔒 Question Master: Generate 50+ questions (Progress: 15/50)
🔒 Perfect Score: Score 100% on a 10-question test

📊 Detailed Question Statistics
===============================
Would you like to see detailed statistics for specific questions?
1. List all questions with individual stats
2. Show questions that need practice
3. Show your best-performing questions
4. Export statistics to file
5. Return to main menu

Choose (1-5): 2

=== Questions That Need Practice ===

🔴 Question ID: q003
Topic: Python functions
Question: "Explain how decorators work in Python..."
Success Rate: 45% (5/11 attempts)
Last Attempted: 2024-11-18
Weight: 2.5 (high priority for practice)

🔴 Question ID: q007  
Topic: World War II causes
Question: "Analyze the effectiveness of appeasement policies..."
Success Rate: 33% (1/3 attempts)
Last Attempted: 2024-11-17
Weight: 3.0 (highest priority)

🔴 Question ID: q012
Topic: Calculus derivatives
Question: "Use implicit differentiation to find dy/dx..."
Success Rate: 57% (4/7 attempts)  
Last Attempted: 2024-11-18
Weight: 1.8 (moderate priority)

💡 Recommendations:
- Focus on question q007 first (highest weight)
- Consider reviewing reference materials for decorators
- Practice implicit differentiation with simpler examples first

Press Enter to return to statistics menu...
```

## Question Management

### Question Management Interface

```
Choose an option (1-6): 5

=== Manage Questions ===

📊 Quick Stats: 15 total, 12 enabled, 3 disabled

1. List all questions
2. Enable/disable questions  
3. View question details
4. Delete questions
5. Bulk operations
6. Search questions
7. Return to main menu

Choose (1-7): 1

=== All Questions ===

🟢 q001 | MCQ | Python functions | 85% success (17/20)
   "What is the correct syntax for defining a function in Python?"
   Created: 2024-11-15 | Last attempted: 2024-11-19

🟢 q002 | Freeform | Python functions | 78% success (14/18)
   "Explain what *args and **kwargs are used for..."
   Created: 2024-11-15 | Last attempted: 2024-11-19

🔴 q003 | Freeform | Python functions | 45% success (5/11)
   "Explain how decorators work in Python..."
   Created: 2024-11-15 | Last attempted: 2024-11-18

🟢 q004 | MCQ | Python functions | 92% success (11/12)
   "Which keyword is used to return a value from a function?"
   Created: 2024-11-15 | Last attempted: 2024-11-19

🔴 q005 | MCQ | World War II causes | 67% success (8/12)
   "Which event is considered the immediate cause of WWII?"
   Created: 2024-11-16 | Last attempted: 2024-11-18

⚪ q006 | Freeform | World War II causes | DISABLED
   "Describe the political climate in 1930s Europe..."
   Created: 2024-11-16 | Never attempted

🔴 q007 | Freeform | World War II causes | 33% success (1/3)
   "Analyze the effectiveness of appeasement policies..."
   Created: 2024-11-16 | Last attempted: 2024-11-17

[... more questions ...]

Legend: 🟢 Good performance | 🔴 Needs practice | ⚪ Disabled

Page 1 of 2 | Use 'n' for next, 'p' for previous, or select option

Choose question ID to view details, or option (1-7): q003

=== Question Details ===

ID: q003
Topic: Python functions  
Type: Freeform
Status: ✅ Enabled
Created: 2024-11-15 14:22:33
Last Modified: 2024-11-15 14:22:33

Question Text:
"Explain how decorators work in Python and provide a simple example."

Reference Answer:
"Decorators are functions that modify or extend the functionality of other functions. They use the @decorator_name syntax. Example:

def my_decorator(func):
    def wrapper():
        print('Before function')
        func()
        print('After function')
    return wrapper

@my_decorator
def say_hello():
    print('Hello!')

When called, say_hello() prints: Before function, Hello!, After function"

📊 Performance Statistics:
- Total Attempts: 11
- Correct Answers: 5  
- Success Rate: 45.5%
- Current Weight: 2.5 (high practice priority)
- Average Response Time: 2.3 minutes

📈 Attempt History:
2024-11-18 15:30: ❌ Incorrect - "Decorators add functionality" (too brief)
2024-11-18 10:15: ✅ Correct - Provided good example
2024-11-17 16:45: ❌ Incorrect - Confused with class decorators
2024-11-17 09:20: ✅ Correct - Excellent explanation
[... more history ...]

Actions:
1. Edit question text
2. Edit reference answer  
3. Toggle enable/disable
4. Delete question
5. Reset statistics
6. View full attempt history
7. Return to question list

Choose (1-7): 3

❓ Currently enabled. Disable this question? (y/N): n

Question remains enabled.

Press Enter to return to question details...
```

## CLI Tools Usage

### Configuration Management CLI

```bash
# Check configuration status
$ python scripts/config_cli.py info

ℹ️  AI-Powered Learning Companion - Configuration Info
====================================================

📁 Project Root: /home/user/ubusin-SAE.3.5
📄 Data Directory: data
🔧 Debug Mode: false
📊 Log Level: INFO

🤖 OpenAI Configuration:
  Model: gpt-4o-mini
  Max Tokens: 2000
  Temperature: 0.7
  API Key: sk-****...abc123

🔒 Security Configuration:
  API Key Validation: true
  Rate Limiting: 60 calls/minute
  Session Timeout: 60 minutes

💾 Database Configuration:
  Questions File: data/questions.json
  Results File: data/test_results.txt
  Auto Backup: true
  Backup Retention: 30 days

📄 Configuration Files:
  .env: ✅ Exists - Environment variables
  .env.example: ✅ Exists - Environment template
  config.yaml: ❌ Missing - YAML configuration (optional)
  .gitignore: ✅ Exists - Git ignore rules
```

### Security Validation

```bash
# Quick security check
$ python scripts/config_cli.py security --quick

🔒 Running Security Validation...
✅ No critical security issues found

# Full security report
$ python scripts/config_cli.py security

AI Learning Companion - Security Validation Report
=================================================

Total Issues Found: 2
Issues by Severity:
  MEDIUM: 1
  INFO: 1

Detailed Issues:
----------------

CONFIGURATION:
  ℹ️ [INFO] .env file not found but .env.example exists
      Fix: Copy .env.example to .env and configure with your actual values

  🔸 [MEDIUM] Private key files not excluded in .gitignore  
      Fix: Add *.key to .gitignore

Security Recommendations:
-------------------------
1. Copy .env.example to .env and configure with your actual values
2. Add *.key to .gitignore

General Security Best Practices:
--------------------------------
1. Never commit API keys or secrets to version control
2. Use environment variables for sensitive configuration
3. Regularly rotate API keys and access tokens
4. Keep dependencies updated to latest secure versions
5. Use HTTPS for all API communications
6. Implement proper error handling to avoid information leakage
7. Regularly audit and review security configurations
```

### Interactive Setup

```bash
$ python scripts/setup_config.py

🤖 AI-Powered Learning Companion - Configuration Setup
=====================================================

📝 Created .env file from template

🔑 OpenAI API Key Configuration
------------------------------

To use the AI features, you need an OpenAI API key.
You can get one from: https://platform.openai.com/api-keys

Press Enter to skip API key setup (you can add it later to .env file)

Enter your OpenAI API key: sk-proj-abc123...

✅ API key format is valid

⚙️ Basic Configuration
--------------------

Enable debug mode? (y/N): n
Data directory (default: data): 
Enable automatic backups? (Y/n): y

✅ Updated 1 configuration settings

📁 Created directories: backups

🔒 Running Security Validation
-----------------------------
✅ No critical security issues found
📊 Full security report saved to: security_report.txt

✅ Configuration setup completed successfully!

Next steps:
1. Review your .env file and adjust settings as needed
2. Run the application: python main.py
3. Check the security report for any additional recommendations
```

## Advanced Workflows

### Creating a Learning Curriculum

```python
# Example: Automated curriculum creation script
from quiz_manager import QuizManager
from file_manager import FileManager  
from llm_client import LLMClient
from models import QuestionType

# Initialize
fm = FileManager()
llm = LLMClient()  
qm = QuizManager(fm, llm)

# Define curriculum
curriculum = [
    ("Python Basics", 5, [QuestionType.MCQ]),
    ("Python Functions", 8, [QuestionType.MCQ, QuestionType.FREEFORM]),
    ("Python Classes", 6, [QuestionType.FREEFORM]),
    ("Python Advanced", 4, [QuestionType.FREEFORM])
]

# Generate questions for each topic
for topic, count, types in curriculum:
    print(f"Generating {count} questions on {topic}...")
    questions = qm.generate_questions(topic, count, types)
    print(f"✅ Generated {len(questions)} questions")

print(f"\n🎉 Curriculum complete! Total questions: {len(qm.get_questions())}")
```

### Automated Practice Sessions

```python
# Example: Scheduled practice script
import asyncio
from datetime import datetime, timedelta

async def daily_practice_session():
    """Run a daily practice session."""
    
    # Get practice questions (adaptive selection)
    practice_questions = qm.get_practice_questions(10)
    
    correct_answers = 0
    total_questions = len(practice_questions)
    
    print(f"🎯 Daily Practice Session - {datetime.now().strftime('%Y-%m-%d')}")
    print(f"📚 {total_questions} questions selected based on your performance\n")
    
    for i, question in enumerate(practice_questions, 1):
        print(f"--- Question {i}/{total_questions} ---")
        print(f"Topic: {question.topic}")
        print(f"Difficulty: {'⭐' * min(3, int(question.get_weight()))}")
        print(f"{question.question_text}\n")
        
        if question.is_mcq():
            for j, option in enumerate(question.options):
                print(f"{chr(65+j)}) {option}")
            
            user_answer = input("\nYour answer (A-D): ").strip().upper()
            is_correct = qm.evaluate_mcq_answer(question, user_answer)
        else:
            user_answer = input("Your answer: ").strip()
            is_correct, feedback = await qm.evaluate_freeform_answer(question, user_answer)
            print(f"\n🤖 AI Feedback: {feedback}")
        
        if is_correct:
            print("✅ Correct!")
            correct_answers += 1
        else:
            print("❌ Incorrect.")
            
        # Update statistics
        qm.update_question_stats(question.id, is_correct)
        print("-" * 50)
    
    # Session summary
    score = (correct_answers / total_questions) * 100
    print(f"\n📊 Session Complete!")
    print(f"Score: {score:.1f}% ({correct_answers}/{total_questions})")
    
    if score >= 80:
        print("🎉 Excellent work! You're mastering these topics.")
    elif score >= 60:
        print("👍 Good progress! Keep practicing to improve.")
    else:
        print("💪 Keep working! Focus on the topics you missed.")

# Run daily practice
if __name__ == "__main__":
    asyncio.run(daily_practice_session())
```

### Batch Question Import

```python
# Example: Import questions from CSV
import csv
from models import Question, QuestionType
from datetime import datetime
import uuid

def import_questions_from_csv(filename):
    """Import questions from CSV file."""
    
    questions = []
    
    with open(filename, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        
        for row in reader:
            # Create question from CSV data
            question = Question(
                id=str(uuid.uuid4())[:8],
                topic=row['topic'],
                question_text=row['question'],
                question_type=QuestionType(row['type']),
                created_at=datetime.now(),
                
                # MCQ fields
                options=row.get('options', '').split('|') if row['type'] == 'multiple_choice' else None,
                correct_answer=row.get('correct_answer') if row['type'] == 'multiple_choice' else None,
                
                # Freeform fields  
                reference_answer=row.get('reference_answer') if row['type'] == 'freeform' else None
            )
            
            # Validate question
            if question.is_mcq() and question.validate_mcq():
                questions.append(question)
            elif question.is_freeform() and question.validate_freeform():
                questions.append(question)
            else:
                print(f"⚠️ Invalid question skipped: {question.question_text[:50]}...")
    
    print(f"📥 Imported {len(questions)} valid questions from {filename}")
    return questions

# Example CSV format:
"""
topic,type,question,options,correct_answer,reference_answer
Python,multiple_choice,"What is Python?","Programming language|Snake|Movie|Book","Programming language",
History,freeform,"Explain WWII causes",,,Economic instability and political tensions after WWI led to...
"""
```

This comprehensive guide provides practical examples and visual representations of all major features in the AI-Powered Learning Companion. Users can refer to these examples to understand the application's capabilities and workflows.