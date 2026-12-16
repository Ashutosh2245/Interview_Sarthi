import json
import logging
import os
import random
import shutil
import tempfile
from typing import Any, Dict, List, Optional
from groq import Groq

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

_BASE_DIR = os.path.dirname(os.path.abspath(__file__))
QUESTIONS_FILE = os.path.join(_BASE_DIR, "questions.json")
CODING_PROBLEMS_FILE = os.path.join(_BASE_DIR, "coding_problems.json")


def _writable_json_path(base_path: str, filename: str) -> str:
    if not os.getenv("VERCEL") and os.access(_BASE_DIR, os.W_OK):
        return base_path
    tmp_path = os.path.join(tempfile.gettempdir(), f"sarthi_{filename}")
    if not os.path.exists(tmp_path) and os.path.exists(base_path):
        shutil.copy2(base_path, tmp_path)
    return tmp_path


def load_questions_db() -> Dict[str, List[str]]:
    """Loads curated and custom verbal/DSA/domain questions from questions.json."""
    target = _writable_json_path(QUESTIONS_FILE, "questions.json")
    try:
        with open(target, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as exc:
        logger.error(f"Failed loading questions.json: {exc}")
        return {}


def save_questions_db(db: Dict[str, List[str]]) -> bool:
    """Persists question bank updates to questions.json (or /tmp on read-only serverless)."""
    target = _writable_json_path(QUESTIONS_FILE, "questions.json")
    try:
        with open(target, "w", encoding="utf-8") as f:
            json.dump(db, f, indent=2, ensure_ascii=False)
        return True
    except Exception as exc:
        logger.error(f"Failed saving questions.json: {exc}")
        return False


def get_question_bank_stats() -> Dict[str, Any]:
    """Returns counts across DSA, Domain, and Coding problem banks."""
    db = load_questions_db()
    dsa_cats = [k for k in db.keys() if k.startswith("DSA:")]
    domain_cats = [k for k in db.keys() if not k.startswith("DSA:")]
    dsa_count = sum(len(db[k]) for k in dsa_cats)
    domain_count = sum(len(db[k]) for k in domain_cats)
    coding_count = len([p for p in load_coding_problems() if p.get("id") != "free_sandbox"])
    return {
        "total_questions": dsa_count + domain_count,
        "dsa_count": dsa_count,
        "domain_count": domain_count,
        "coding_count": coding_count,
        "dsa_categories": sorted(dsa_cats),
        "domain_categories": sorted(domain_cats),
        "all_categories": sorted(db.keys()),
    }


def get_random_questions(
    scope: str = "All 500+ Mix",
    category: Optional[str] = None,
    count: int = 5,
    include_category_tag: bool = True,
) -> List[str]:
    """Draws random non-duplicate questions across DSA, Domain, or specific categories."""
    db = load_questions_db()
    pool: List[str] = []

    if scope == "DSA Only":
        cats = [k for k in db if k.startswith("DSA:")]
    elif scope == "Domain Only":
        cats = [k for k in db if not k.startswith("DSA:")]
    elif scope == "Specific Category" and category and category in db:
        cats = [category]
    else:
        cats = list(db.keys())

    for cat in cats:
        for q in db.get(cat, []):
            label = f"[{cat}] {q}" if include_category_tag else q
            pool.append(label)

    if not pool:
        return []
    return random.sample(pool, min(count, len(pool)))


def add_custom_question(role: str, question_text: str) -> bool:
    """Adds a new question under a role or DSA category in questions.json."""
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
    target = _writable_json_path(CODING_PROBLEMS_FILE, "coding_problems.json")
    try:
        with open(target, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception as exc:
        logger.error(f"Failed loading coding_problems.json: {exc}")
        return []


def save_custom_coding_problem(problem: Dict[str, Any]) -> bool:
    """Appends a custom coding problem to coding_problems.json."""
    problems = load_coding_problems()
    problems.append(problem)
    target = _writable_json_path(CODING_PROBLEMS_FILE, "coding_problems.json")
    try:
        with open(target, "w", encoding="utf-8") as f:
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
                1. Include a sharp mix of DSA logic and domain-specific technical depth.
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

        # Phase 2: Match from 500+ bank in questions.json
        db = load_questions_db()
        for bank_role, qs in db.items():
            if any(tok in bank_role.lower() for tok in role_lower.split() if len(tok) > 2):
                return random.sample(qs, min(count, len(qs)))

        # Phase 3: Random sample across all questions
        random_pool = get_random_questions("All 500+ Mix", count=count, include_category_tag=True)
        if random_pool:
            return random_pool

        base = self.fallback_questions["software engineer"]
        return (base * ((count // len(base)) + 1))[:count]


def get_questions(
    role: str,
    resume_text: str = "",
    client_key: str = "",
    count: int = 5,
    difficulty: str = "Mixed",
    source_mode: str = "Random 500+ Mix (DSA + Domain)",
    bank_role: Optional[str] = None,
    custom_questions: Optional[List[str]] = None,
) -> List[str]:
    """Resolves interview questions from 500+ Random Mix, DSA, Domain, AI, or Custom selection."""
    custom_list = [q.strip() for q in (custom_questions or []) if q and q.strip()]
    remaining = max(0, count - len(custom_list))

    if source_mode == "Custom Selection Only" and custom_list:
        return custom_list[:count]

    if source_mode == "Random 500+ Mix (DSA + Domain)":
        picked = get_random_questions("All 500+ Mix", count=remaining, include_category_tag=True) if remaining else []
        return (custom_list + picked)[:count]

    if source_mode == "Random DSA Questions":
        picked = get_random_questions("DSA Only", count=remaining, include_category_tag=True) if remaining else []
        return (custom_list + picked)[:count]

    if source_mode == "Random Domain Questions":
        if bank_role and bank_role != "All Domains (Random)":
            picked = get_random_questions("Specific Category", category=bank_role, count=remaining, include_category_tag=True)
        else:
            picked = get_random_questions("Domain Only", count=remaining, include_category_tag=True)
        return (custom_list + picked)[:count]

    if source_mode == "Curated Question Bank":
        db = load_questions_db()
        pool = db.get(bank_role or "", [])
        if not pool and db:
            pool = next(iter(db.values()))
        selected = random.sample(pool, min(count, len(pool))) if pool else []
        combined = custom_list + [q for q in selected if q not in custom_list]
        return combined[:count] if combined else QuestionGenerator(client_key).generate(role, resume_text, count, difficulty)

    # AI Personalized
    gen = QuestionGenerator(client_key)
    ai_qs = gen.generate(role, resume_text, count=max(1, remaining), difficulty=difficulty) if remaining else []
    combined = custom_list + [q for q in ai_qs if q not in custom_list]
    return combined[:count]
