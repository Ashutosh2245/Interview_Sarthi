import json
import logging
import os
import random
from typing import Any, Dict, List, Optional
from groq import Groq

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

QUESTIONS_FILE = os.path.join(os.path.dirname(__file__), "questions.json")
CODING_PROBLEMS_FILE = os.path.join(os.path.dirname(__file__), "coding_problems.json")


def load_questions_db() -> Dict[str, List[str]]:
    """Loads curated and custom verbal/technical questions from questions.json."""
    try:
        with open(QUESTIONS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as exc:
        logger.error(f"Failed loading questions.json: {exc}")
        return {}


def save_questions_db(db: Dict[str, List[str]]) -> bool:
    """Persists question bank updates to questions.json."""
    try:
        with open(QUESTIONS_FILE, "w", encoding="utf-8") as f:
            json.dump(db, f, indent=2, ensure_ascii=False)
        return True
    except Exception as exc:
        logger.error(f"Failed saving questions.json: {exc}")
        return False


def add_custom_question(role: str, question_text: str) -> bool:
    """Adds a new question under a role (creating the role if needed) in questions.json."""
    role_clean = role.strip()
    q_clean = question_text.strip()
    if not role_clean or not q_clean:
        return False

    db = load_questions_db()
    if role_clean not in db:
        db[role_clean] = []
    if q_clean not in db[role_clean]:
        db[role_clean].append(q_clean)
        return save_questions_db(db)
    return True


def delete_custom_question(role: str, question_text: str) -> bool:
    """Removes a specific question from questions.json."""
    db = load_questions_db()
    if role in db and question_text in db[role]:
        db[role].remove(question_text)
        return save_questions_db(db)
    return False


def load_coding_problems() -> List[Dict[str, Any]]:
    """Loads coding and SQL problems from coding_problems.json."""
    try:
        with open(CODING_PROBLEMS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as exc:
        logger.error(f"Failed loading coding_problems.json: {exc}")
        return []


def save_custom_coding_problem(problem: Dict[str, Any]) -> bool:
    """Appends a custom coding problem to coding_problems.json."""
    problems = load_coding_problems()
    problems.append(problem)
    try:
        with open(CODING_PROBLEMS_FILE, "w", encoding="utf-8") as f:
            json.dump(problems, f, indent=2, ensure_ascii=False)
        return True
    except Exception as exc:
        logger.error(f"Failed saving coding_problems.json: {exc}")
        return False


class QuestionGenerator:
    def __init__(self, api_key: Optional[str]):
        self.api_key = api_key
        if api_key:
            try:
                self.client = Groq(api_key=api_key)
            except Exception as e:
                logger.error(f"Failed to initialize Groq Client: {e}")
                self.client = None
        else:
            self.client = None

        self.fallback_questions = {
            "software engineer": [
                "Explain the difference between a Process and a Thread in a distributed system.",
                "How do you handle memory leaks in a large-scale application?",
                "Explain the CAP theorem and its importance in System Design.",
                "Describe a situation where you had to refactor a complex piece of code.",
                "How do you ensure your code is secure against SQL Injection and XSS?",
            ],
            "data scientist": [
                "How do you handle imbalanced datasets in a classification problem?",
                "Explain the bias-variance tradeoff with a real-world example.",
                "What is the difference between L1 and L2 regularization?",
                "Describe a time you had to explain a complex ML model to a non-technical stakeholder.",
                "How do you validate the performance of a recommendation system?",
            ],
            "java": [
                "Explain the internal working of ConcurrentHashMap in Java.",
                "What are the new features introduced in Java 17 or 21 that you have used?",
                "How does the JVM handle Garbage Collection for Short-lived vs Long-lived objects?",
                "Difference between optimistic and pessimistic locking in JPA/Hibernate.",
                "How would you implement a custom ThreadPool in a Spring Boot application?",
            ],
            "python": [
                "What are Python Decorators and how do they modify function behavior at runtime?",
                "Explain the Global Interpreter Lock (GIL) and its impact on multi-threading.",
                "How does Python's 'Memory Management' handle reference counting and cycles?",
                "What is the difference between @staticmethod and @classmethod?",
                "How do you optimize a slow Python script using profiling tools?",
            ],
            "frontend": [
                "Explain the reconciliation process and Virtual DOM in React.",
                "How do you optimize the First Contentful Paint (FCP) of a web application?",
                "What is the difference between Redux Thunk and Redux Saga for side-effect management?",
                "How do you handle Cross-Browser compatibility issues in modern CSS?",
                "Explain the concept of Code Splitting and Lazy Loading.",
            ],
        }

    def generate(
        self,
        role: str,
        resume_text: str = "",
        count: int = 5,
        difficulty: str = "Mixed",
    ) -> List[str]:
        logger.info(f"Generating {count} {difficulty} questions for: {role}")
        role_lower = role.lower()

        if self.client:
            try:
                prompt = f"""
                You are Interview Sarthi, an Elite Technical Interviewer at a top tech company.
                Generate {count} distinct, high-impact interview questions for a {role} position.
                Difficulty Level: {difficulty}.

                CONTEXT:
                Candidate's resume highlights: {resume_text[:1500] if resume_text else "General technical screening"}

                REQUIREMENTS:
                1. Majority of questions should be deeply technical based on the role and resume.
                2. Include at least 1 System Design / Architecture challenge if count >= 3.
                3. Include 1 behavioral/leadership scenario if count >= 4.
                4. NO numbering. NO introduction. NO extra commentary.
                5. Separate questions ONLY with a pipe symbol '|'.
                """

                response = self.client.chat.completions.create(
                    model="llama-3.3-70b-versatile",
                    messages=[
                        {"role": "system", "content": "You are Interview Sarthi, a senior technical recruiter."},
                        {"role": "user", "content": prompt},
                    ],
                    temperature=0.6,
                    max_tokens=900,
                )

                raw_content = response.choices[0].message.content
                questions = [q.strip() for q in raw_content.split("|") if len(q.strip()) > 15]
                if len(questions) >= count:
                    return questions[:count]
                if questions:
                    return questions
            except Exception as e:
                logger.warning(f"AI Generation failed, switching to Curated Fallback: {e}")

        # Phase 2: Match from questions.json first
        db = load_questions_db()
        for bank_role, qs in db.items():
            if any(tok in bank_role.lower() for tok in role_lower.split() if len(tok) > 2):
                sampled = random.sample(qs, min(count, len(qs)))
                return sampled

        # Phase 3: Built-in fallback keywords
        for key, qs in self.fallback_questions.items():
            if key in role_lower:
                return qs[:count]

        base = self.fallback_questions["software engineer"]
        return (base * ((count // len(base)) + 1))[:count]


def get_questions(
    role: str,
    resume_text: str = "",
    client_key: str = "",
    count: int = 5,
    difficulty: str = "Mixed",
    source_mode: str = "AI Personalized",
    bank_role: Optional[str] = None,
    custom_questions: Optional[List[str]] = None,
) -> List[str]:
    """Resolves interview questions from AI, Curated Bank, Custom selection, or Mixed."""
    custom_list = [q.strip() for q in (custom_questions or []) if q and q.strip()]

    if source_mode == "Custom Selection Only" and custom_list:
        return custom_list[:count]

    if source_mode == "Curated Question Bank":
        db = load_questions_db()
        pool = db.get(bank_role or "", [])
        if not pool and db:
            pool = next(iter(db.values()))
        selected = random.sample(pool, min(count, len(pool))) if pool else []
        combined = custom_list + [q for q in selected if q not in custom_list]
        return combined[:count] if combined else QuestionGenerator(client_key).generate(role, resume_text, count, difficulty)

    # AI Personalized or Hybrid Mix (prepend custom questions if user added any)
    remaining = max(1, count - len(custom_list))
    gen = QuestionGenerator(client_key)
    ai_qs = gen.generate(role, resume_text, count=remaining, difficulty=difficulty)
    combined = custom_list + [q for q in ai_qs if q not in custom_list]
    return combined[:count]
