import json
import os
import re
import time
import urllib.parse
import urllib.request
from typing import Any, Dict, List, Optional

from fastapi import FastAPI, File, Form, Header, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

import ai_eval as eval_mod
import auth as auth_mod
import compiler as comp_mod
import feedback as fb_mod
import fluency
import llm_client
import questions as q_gen
import resume as res_mod

APP_NAME = "Interview Sarthi"
APP_VERSION = "6.0.0"

app = FastAPI(title=APP_NAME, version=APP_VERSION)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

auth_mod.init_auth_db()


def _resolve_api_key(header_key: Optional[str] = None) -> str:
    if header_key and header_key.strip():
        return header_key.strip()
    env_key = os.getenv("GROQ_API_KEY", "").strip()
    if env_key:
        return env_key
    env_file = os.path.join(os.path.dirname(__file__), ".env")
    if os.path.exists(env_file):
        try:
            with open(env_file, "r", encoding="utf-8") as f:
                m = re.search(r'^\s*GROQ_API_KEY\s*=\s*["\']?([^"\'\r\n]+)["\']?', f.read(), re.MULTILINE)
                if m:
                    return m.group(1).strip()
        except Exception:
            pass
    # Optional fallback to local secrets.toml if already configured
    secrets_file = os.path.join(os.path.dirname(__file__), ".streamlit", "secrets.toml")
    if os.path.exists(secrets_file):
        try:
            with open(secrets_file, "r", encoding="utf-8") as f:
                m = re.search(r'GROQ_API_KEY\s*=\s*"([^"]+)"', f.read())
                if m:
                    return m.group(1)
        except Exception:
            pass
    return ""


def _resolve_google_client_id() -> str:
    env_cid = os.getenv("GOOGLE_CLIENT_ID", "").strip()
    if env_cid:
        return env_cid
    env_file = os.path.join(os.path.dirname(__file__), ".env")
    if os.path.exists(env_file):
        try:
            with open(env_file, "r", encoding="utf-8") as f:
                m = re.search(r'^\s*GOOGLE_CLIENT_ID\s*=\s*["\']?([^"\'\r\n]+)["\']?', f.read(), re.MULTILINE)
                if m:
                    return m.group(1).strip()
        except Exception:
            pass
    return ""


# --- Pydantic Schemas ---
class RegisterPayload(BaseModel):
    full_name: str
    username: str
    email: str
    password: str
    target_role: str = "Software Engineer"
    experience_level: str = "Fresher / Student"


class LoginPayload(BaseModel):
    identifier: str
    password: str


class GoogleAuthPayload(BaseModel):
    credential: Optional[str] = None
    access_token: Optional[str] = None
    client_id: Optional[str] = None


class HistoryRecordPayload(BaseModel):
    user_id: int
    target_role: str
    track: str
    rounds_count: int
    tech_score: float
    focus_score: float
    fluency_score: float
    ats_score: float
    integrity_score: float


class QuestionGeneratePayload(BaseModel):
    role: str = "Software Engineer"
    resume_text: str = ""
    count: int = 5
    difficulty: str = "Mixed"
    source_mode: str = "Random 500+ Mix (DSA + Domain)"
    bank_role: Optional[str] = None
    custom_questions: List[str] = []


class RandomDrillPayload(BaseModel):
    scope: str = "All 500+ Mix"
    category: Optional[str] = None
    count: int = 5


class CustomQuestionPayload(BaseModel):
    role: str
    question_text: str


class CustomCodingPayload(BaseModel):
    title: str
    difficulty: str = "Medium"
    category: str = "DSA: Custom"
    function_name: str = "solve"
    description: str
    starter_python: str = "def solve(arg):\n    pass\n"
    test_cases: List[Dict[str, Any]] = []


class CompilerRunPayload(BaseModel):
    language: str
    code: str
    stdin_data: str = ""


class CompilerTestPayload(BaseModel):
    language: str
    code: str
    problem: Dict[str, Any]


class CopilotPayload(BaseModel):
    problem_title: str
    problem_desc: str
    language: str
    code: str
    exec_summary: str = ""
    mode: str = "review"


class AiProblemPayload(BaseModel):
    topic: str = "Arrays & Hashing"
    difficulty: str = "Medium"
    role: str = "Software Engineer"


class EvaluateAnswerPayload(BaseModel):
    question: str
    answer: str
    role: str = "Software Engineer"
    focus_score: float = 0.92


# --- Health & Telemetry ---
@app.get("/api/health")
def api_health():
    stats = q_gen.get_question_bank_stats()
    runtimes = comp_mod.get_available_runtimes()
    return {
        "app": APP_NAME,
        "version": APP_VERSION,
        "status": "online",
        "stats": stats,
        "runtimes": {k: {"available": v["available"], "version": v["version"]} for k, v in runtimes.items()},
        "sql_schema": comp_mod.get_sql_schema_summary(),
    }


# --- Authentication & User History ---
@app.post("/api/auth/register")
def api_register(payload: RegisterPayload):
    ok, msg, user = auth_mod.register_user(
        full_name=payload.full_name,
        username=payload.username,
        email=payload.email,
        password=payload.password,
        target_role=payload.target_role,
        experience_level=payload.experience_level,
    )
    if not ok or not user:
        raise HTTPException(status_code=400, detail=msg)
    return {"message": msg, "user": user}


@app.post("/api/auth/login")
def api_login(payload: LoginPayload):
    ok, msg, user = auth_mod.authenticate_user(payload.identifier, payload.password)
    if not ok or not user:
        raise HTTPException(status_code=401, detail=msg)
    return {"message": msg, "user": user}


@app.post("/api/auth/demo")
def api_demo_login():
    user = auth_mod.ensure_demo_user()
    return {"message": "Demo sandbox activated", "user": user}


@app.get("/api/auth/google/config")
def api_google_config():
    cid = _resolve_google_client_id()
    return {"enabled": bool(cid), "client_id": cid}


@app.post("/api/auth/google")
def api_google_auth(payload: GoogleAuthPayload):
    expected_cid = _resolve_google_client_id() or (payload.client_id or "").strip()

    try:
        if payload.credential:
            qs = urllib.parse.urlencode({"id_token": payload.credential})
            req = urllib.request.Request(f"https://oauth2.googleapis.com/tokeninfo?{qs}")
            with urllib.request.urlopen(req, timeout=8) as resp:
                info = json.loads(resp.read().decode("utf-8"))

            if expected_cid and info.get("aud") != expected_cid:
                raise HTTPException(status_code=401, detail="Google token audience mismatch.")
            if str(info.get("email_verified", "")).lower() != "true":
                raise HTTPException(status_code=401, detail="Google email is not verified.")

            email = info.get("email", "")
            full_name = info.get("name", "")
            sub = info.get("sub", "")
            picture = info.get("picture", "")

        elif payload.access_token:
            req = urllib.request.Request(
                "https://www.googleapis.com/oauth2/v3/userinfo",
                headers={"Authorization": f"Bearer {payload.access_token}"},
            )
            with urllib.request.urlopen(req, timeout=8) as resp:
                info = json.loads(resp.read().decode("utf-8"))

            if not info.get("email_verified", True):
                raise HTTPException(status_code=401, detail="Google email is not verified.")

            email = info.get("email", "")
            full_name = info.get("name", "")
            sub = info.get("sub", "")
            picture = info.get("picture", "")
        else:
            raise HTTPException(status_code=400, detail="Missing Google credential or access_token.")

        if not email or not sub:
            raise HTTPException(status_code=401, detail="Incomplete Google profile payload.")

        user = auth_mod.upsert_google_user(
            email=email,
            full_name=full_name,
            google_sub=sub,
            avatar_url=picture,
        )
        return {"message": f"Signed in with Google as {user.get('full_name')}", "user": user}

    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=401, detail=f"Google authentication failed: {exc}")


@app.get("/api/history/{user_id}")
def api_get_history(user_id: int):
    return {"records": auth_mod.get_user_history(user_id)}


@app.post("/api/history")
def api_save_history(payload: HistoryRecordPayload):
    auth_mod.save_interview_record(
        user_id=payload.user_id,
        target_role=payload.target_role,
        track=payload.track,
        rounds_count=payload.rounds_count,
        tech_score=payload.tech_score,
        focus_score=payload.focus_score,
        fluency_score=payload.fluency_score,
        ats_score=payload.ats_score,
        integrity_score=payload.integrity_score,
    )
    return {"saved": True}


# --- Resume ATS Analysis ---
@app.post("/api/resume/ats")
async def api_resume_ats(
    file: UploadFile = File(...),
    target_role: str = Form("Software Engineer"),
    x_groq_api_key: Optional[str] = Header(default=None),
):
    extracted_text = res_mod.extract_text(file.file)
    if not extracted_text or extracted_text.startswith("Error:") or extracted_text.startswith("Extraction Error:"):
        raise HTTPException(status_code=400, detail=extracted_text or "Could not extract readable text from PDF.")

    api_key = _resolve_api_key(x_groq_api_key)
    score = 78
    feedback = "Resume parsed locally. Configure GROQ_API_KEY for full LLM ATS critique."

    if api_key:
        try:
            ats_prompt = (
                f"Act as an ATS Expert. Analyze this resume for the role: {target_role}. "
                "Output format strictly: Score: [0-100] | Feedback: [Max 50 words]."
            )
            content = llm_client.chat_completion(
                api_key=api_key,
                messages=[{"role": "user", "content": ats_prompt + "\n\n" + extracted_text[:2500]}],
                temperature=0.3,
                max_tokens=200,
            )
            score_part = content.split("|")[0]
            digits = "".join(filter(str.isdigit, score_part))
            score = max(0, min(100, int(digits))) if digits else 75
            feedback = content.split("|")[1].replace("Feedback:", "").strip() if "|" in content else content
        except Exception:
            score, feedback = 74, "Profile looks technically sound. Proceeding to evaluation."

    return {
        "score": score,
        "feedback": feedback,
        "resume_text": extracted_text[:3000],
    }


# --- Questions & Coding Bank ---
@app.get("/api/questions/stats")
def api_question_stats():
    return q_gen.get_question_bank_stats()


@app.get("/api/questions/bank")
def api_question_bank():
    return {
        "verbal": q_gen.load_questions_db(),
        "coding": q_gen.load_coding_problems(),
        "stats": q_gen.get_question_bank_stats(),
    }


@app.post("/api/questions/generate")
def api_generate_questions(
    payload: QuestionGeneratePayload,
    x_groq_api_key: Optional[str] = Header(default=None),
):
    qs = q_gen.get_questions(
        role=payload.role,
        resume_text=payload.resume_text,
        client_key=_resolve_api_key(x_groq_api_key),
        count=payload.count,
        difficulty=payload.difficulty,
        source_mode=payload.source_mode,
        bank_role=payload.bank_role,
        custom_questions=payload.custom_questions,
    )
    return {"questions": qs}


@app.post("/api/questions/random")
def api_random_drill(payload: RandomDrillPayload):
    qs = q_gen.get_random_questions(
        scope=payload.scope,
        category=payload.category,
        count=payload.count,
        include_category_tag=True,
    )
    return {"questions": qs}


@app.post("/api/questions/custom")
def api_add_custom_question(payload: CustomQuestionPayload):
    ok = q_gen.add_custom_question(payload.role, payload.question_text)
    if not ok:
        raise HTTPException(status_code=400, detail="Role and question text are required.")
    return {"saved": True, "stats": q_gen.get_question_bank_stats()}


@app.delete("/api/questions/custom")
def api_delete_custom_question(role: str, question_text: str):
    ok = q_gen.delete_custom_question(role, question_text)
    return {"deleted": ok, "stats": q_gen.get_question_bank_stats()}


@app.post("/api/coding/custom")
def api_add_custom_coding(payload: CustomCodingPayload):
    if not payload.title.strip() or not payload.description.strip():
        raise HTTPException(status_code=400, detail="Title and description are required.")
    fn = payload.function_name.strip() or "solve"
    prob = {
        "id": f"custom_{int(time.time() * 1000)}",
        "title": payload.title.strip(),
        "difficulty": payload.difficulty,
        "category": payload.category.strip() or "DSA: Custom",
        "function_name": fn,
        "description": payload.description.strip(),
        "examples": f"Function: {fn}",
        "constraints": "Standard Interview Constraints",
        "starter_code": {
            "Python": payload.starter_python,
            "JavaScript (Node.js)": f"function {fn}(arg) {{\n  // Write your solution here\n}}\n",
        },
        "test_cases": payload.test_cases,
    }
    ok = q_gen.save_custom_coding_problem(prob)
    if not ok:
        raise HTTPException(status_code=500, detail="Could not persist coding challenge.")
    return {"saved": True, "problem": prob}


# --- Real-Time Live Compiler & AI Copilot ---
@app.post("/api/compiler/run")
def api_compiler_run(payload: CompilerRunPayload):
    return comp_mod.execute_code(payload.language, payload.code, stdin_data=payload.stdin_data)


@app.post("/api/compiler/test")
def api_compiler_test(payload: CompilerTestPayload):
    return comp_mod.run_test_cases(payload.language, payload.code, payload.problem)


@app.post("/api/compiler/ai-copilot")
def api_compiler_copilot(
    payload: CopilotPayload,
    x_groq_api_key: Optional[str] = Header(default=None),
):
    feedback = comp_mod.ai_review_code(
        _resolve_api_key(x_groq_api_key),
        payload.problem_title,
        payload.problem_desc,
        payload.language,
        payload.code,
        exec_summary=payload.exec_summary,
        mode=payload.mode,
    )
    score = eval_mod.extract_score_from_eval(feedback, default=7.5)
    return {"markdown": feedback, "score": score}


@app.post("/api/compiler/ai-problem")
def api_generate_ai_problem(
    payload: AiProblemPayload,
    x_groq_api_key: Optional[str] = Header(default=None),
):
    api_key = _resolve_api_key(x_groq_api_key)
    if not api_key:
        raise HTTPException(status_code=400, detail="GROQ_API_KEY required to generate AI coding problems.")
    prob = comp_mod.generate_coding_problem(api_key, topic=payload.topic, difficulty=payload.difficulty, role=payload.role)
    if not prob:
        raise HTTPException(status_code=500, detail="Failed to generate coding problem.")
    return {"problem": prob}


# --- Verbal Answer Evaluation ---
@app.post("/api/interview/evaluate")
def api_evaluate_answer(
    payload: EvaluateAnswerPayload,
    x_groq_api_key: Optional[str] = Header(default=None),
):
    api_key = _resolve_api_key(x_groq_api_key)
    critique = eval_mod.evaluate_answer(api_key, payload.question, payload.answer, payload.role)
    tech_score = eval_mod.extract_score_from_eval(critique, default=7.5)

    try:
        total_fillers, f_penalty, filler_breakdown = fluency.analyze_vocal_fluency(payload.answer)
    except Exception:
        total_fillers, f_penalty, filler_breakdown = 0, 0.0, {}

    tips, _ = fb_mod.generate_feedback(payload.focus_score, {"energy": 0.06}, payload.answer)

    return {
        "eval": critique,
        "tech_score": tech_score,
        "fillers": total_fillers,
        "filler_penalty": f_penalty,
        "filler_breakdown": filler_breakdown,
        "tips": tips,
    }


# --- Serve React SPA Build (Hugging Face Spaces, Render, Local Unified Run) ---
FRONTEND_DIST = os.path.join(os.path.dirname(os.path.abspath(__file__)), "frontend", "dist")
if os.path.isdir(FRONTEND_DIST):
    assets_dir = os.path.join(FRONTEND_DIST, "assets")
    if os.path.isdir(assets_dir):
        app.mount("/assets", StaticFiles(directory=assets_dir), name="assets")

    @app.get("/{full_path:path}")
    async def serve_spa(full_path: str):
        if full_path.startswith("api/"):
            return JSONResponse({"detail": "API route not found"}, status_code=404)
        candidate = os.path.join(FRONTEND_DIST, full_path)
        if full_path and os.path.isfile(candidate):
            return FileResponse(candidate)
        return FileResponse(os.path.join(FRONTEND_DIST, "index.html"))


if __name__ == "__main__":
    import uvicorn

    port = int(os.getenv("PORT", "7860"))
    uvicorn.run("server:app", host="0.0.0.0", port=port, reload=False)
