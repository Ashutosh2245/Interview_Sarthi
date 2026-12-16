import hashlib
import hmac
import os
import re
import secrets
import sqlite3
import tempfile
from datetime import datetime
from typing import Any, Dict, List, Optional, Tuple


def _resolve_db_path() -> str:
    env_path = os.getenv("SARTHI_DB_PATH")
    if env_path:
        return env_path
    local_dir = os.path.dirname(os.path.abspath(__file__))
    if not os.getenv("VERCEL") and os.access(local_dir, os.W_OK):
        return os.path.join(local_dir, "sarthi_users.db")
    return os.path.join(tempfile.gettempdir(), "sarthi_users.db")


DB_PATH = _resolve_db_path()


def _get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_auth_db() -> None:
    """Initializes SQLite tables for Interview Sarthi users and interview history."""
    conn = _get_conn()
    try:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                salt TEXT NOT NULL,
                target_role TEXT DEFAULT 'Software Engineer',
                experience_level TEXT DEFAULT 'Fresher / Student',
                google_sub TEXT,
                avatar_url TEXT,
                auth_provider TEXT DEFAULT 'local',
                created_at TEXT NOT NULL,
                last_login TEXT
            );

            CREATE TABLE IF NOT EXISTS interview_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                target_role TEXT NOT NULL,
                track TEXT NOT NULL,
                rounds_count INTEGER NOT NULL,
                tech_score REAL NOT NULL,
                focus_score REAL NOT NULL,
                fluency_score REAL NOT NULL,
                ats_score REAL NOT NULL,
                integrity_score REAL NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (user_id) REFERENCES users(id)
            );
            """
        )
        conn.commit()
        for col_sql in (
            "ALTER TABLE users ADD COLUMN google_sub TEXT",
            "ALTER TABLE users ADD COLUMN avatar_url TEXT",
            "ALTER TABLE users ADD COLUMN auth_provider TEXT DEFAULT 'local'",
        ):
            try:
                conn.execute(col_sql)
            except sqlite3.OperationalError:
                pass
        conn.commit()
    finally:
        conn.close()


def _hash_password(password: str, salt: Optional[str] = None) -> Tuple[str, str]:
    if not salt:
        salt = secrets.token_hex(16)
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 120_000)
    return dk.hex(), salt


def verify_password(password: str, stored_hash: str, salt: str) -> bool:
    candidate_hash, _ = _hash_password(password, salt)
    return hmac.compare_digest(candidate_hash, stored_hash)


def register_user(
    full_name: str,
    username: str,
    email: str,
    password: str,
    target_role: str = "Software Engineer",
    experience_level: str = "Fresher / Student",
) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
    """Registers a new Interview Sarthi account with validation."""
    init_auth_db()

    full_name = full_name.strip()
    username = username.strip().lower()
    email = email.strip().lower()

    if len(full_name) < 2:
        return False, "Full name must be at least 2 characters.", None
    if not re.match(r"^[a-z0-9_]{3,24}$", username):
        return False, "Username must be 3-24 characters (letters, numbers, underscore).", None
    if not re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email):
        return False, "Please enter a valid email address.", None
    if len(password) < 6:
        return False, "Password must be at least 6 characters.", None

    pw_hash, salt = _hash_password(password)
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    conn = _get_conn()
    try:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO users (full_name, username, email, password_hash, salt, target_role, experience_level, created_at, last_login)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (full_name, username, email, pw_hash, salt, target_role.strip() or "Software Engineer", experience_level, now, now),
        )
        conn.commit()
        user_id = cur.lastrowid
        user = get_user_by_id(user_id)
        return True, "Account created! Welcome to Interview Sarthi.", user
    except sqlite3.IntegrityError as exc:
        msg = str(exc).lower()
        if "username" in msg:
            return False, "That username is already taken.", None
        if "email" in msg:
            return False, "An account with this email already exists.", None
        return False, "Registration failed due to duplicate credentials.", None
    finally:
        conn.close()


def authenticate_user(identifier: str, password: str) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
    """Authenticates a user by username or email."""
    init_auth_db()
    ident = identifier.strip().lower()
    if not ident or not password:
        return False, "Enter both username/email and password.", None

    conn = _get_conn()
    try:
        row = conn.execute(
            "SELECT * FROM users WHERE username = ? OR email = ?",
            (ident, ident),
        ).fetchone()
        if not row:
            return False, "Account not found. Please check your credentials or register.", None
        if not verify_password(password, row["password_hash"], row["salt"]):
            return False, "Incorrect password. Please try again.", None

        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        conn.execute("UPDATE users SET last_login = ? WHERE id = ?", (now, row["id"]))
        conn.commit()
        user_dict = dict(row)
        user_dict["last_login"] = now
        user_dict.pop("password_hash", None)
        user_dict.pop("salt", None)
        return True, f"Welcome back, {row['full_name']}!", user_dict
    finally:
        conn.close()


def get_user_by_id(user_id: int) -> Optional[Dict[str, Any]]:
    init_auth_db()
    conn = _get_conn()
    try:
        row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
        if not row:
            return None
        d = dict(row)
        d.pop("password_hash", None)
        d.pop("salt", None)
        return d
    finally:
        conn.close()


def ensure_demo_user() -> Dict[str, Any]:
    """Creates or retrieves a local demo account for 1-click preview."""
    init_auth_db()
    ok, _, user = authenticate_user("demo_sarthi", "Sarthi@2026")
    if ok and user:
        return user
    _, _, created = register_user(
        full_name="Demo Candidate",
        username="demo_sarthi",
        email="demo@interviewsarthi.ai",
        password="Sarthi@2026",
        target_role="Full Stack & AI Engineer",
        experience_level="Junior (1-2Y)",
    )
    return created or {
        "id": 0,
        "full_name": "Demo Candidate",
        "username": "demo_sarthi",
        "email": "demo@interviewsarthi.ai",
        "target_role": "Full Stack & AI Engineer",
        "experience_level": "Junior (1-2Y)",
    }


def upsert_google_user(
    email: str,
    full_name: str,
    google_sub: str,
    avatar_url: str = "",
) -> Dict[str, Any]:
    """Finds or creates an Interview Sarthi account from verified Google profile data."""
    init_auth_db()
    email_clean = email.strip().lower()
    name_clean = (full_name or email_clean.split("@")[0]).strip()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    conn = _get_conn()
    try:
        row = conn.execute(
            "SELECT * FROM users WHERE google_sub = ? OR email = ?",
            (google_sub, email_clean),
        ).fetchone()
        if row:
            conn.execute(
                """
                UPDATE users
                SET last_login = ?, google_sub = COALESCE(google_sub, ?),
                    avatar_url = COALESCE(NULLIF(?, ''), avatar_url),
                    full_name = COALESCE(NULLIF(?, ''), full_name)
                WHERE id = ?
                """,
                (now, google_sub, avatar_url, name_clean, row["id"]),
            )
            conn.commit()
            return get_user_by_id(row["id"]) or dict(row)

        base_uname = re.sub(r"[^a-z0-9_]", "_", email_clean.split("@")[0])[:18] or "sarthi_user"
        if len(base_uname) < 3:
            base_uname = f"u_{base_uname}"
        uname = base_uname
        suffix = 1
        while conn.execute("SELECT 1 FROM users WHERE username = ?", (uname,)).fetchone():
            uname = f"{base_uname[:18]}_{suffix}"
            suffix += 1

        pw_hash, salt = _hash_password(secrets.token_hex(24))
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO users
            (full_name, username, email, password_hash, salt, target_role, experience_level, google_sub, avatar_url, auth_provider, created_at, last_login)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'google', ?, ?)
            """,
            (name_clean, uname, email_clean, pw_hash, salt, "Software Engineer", "Fresher / Student", google_sub, avatar_url, now, now),
        )
        conn.commit()
        return get_user_by_id(cur.lastrowid) or {}
    finally:
        conn.close()


def save_interview_record(
    user_id: int,
    target_role: str,
    track: str,
    rounds_count: int,
    tech_score: float,
    focus_score: float,
    fluency_score: float,
    ats_score: float,
    integrity_score: float,
) -> None:
    """Stores completed interview telemetry for the authenticated user."""
    if not user_id:
        return
    init_auth_db()
    conn = _get_conn()
    try:
        conn.execute(
            """
            INSERT INTO interview_records
            (user_id, target_role, track, rounds_count, tech_score, focus_score, fluency_score, ats_score, integrity_score, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                target_role,
                track,
                rounds_count,
                round(float(tech_score), 1),
                round(float(focus_score), 1),
                round(float(fluency_score), 1),
                round(float(ats_score), 1),
                round(float(integrity_score), 1),
                datetime.now().strftime("%Y-%m-%d %H:%M"),
            ),
        )
        conn.commit()
        for col_sql in (
            "ALTER TABLE users ADD COLUMN google_sub TEXT",
            "ALTER TABLE users ADD COLUMN avatar_url TEXT",
            "ALTER TABLE users ADD COLUMN auth_provider TEXT DEFAULT 'local'",
        ):
            try:
                conn.execute(col_sql)
            except sqlite3.OperationalError:
                pass
        conn.commit()
    finally:
        conn.close()


def get_user_history(user_id: int) -> List[Dict[str, Any]]:
    """Fetches past interview attempts for a user, newest first."""
    if not user_id:
        return []
    init_auth_db()
    conn = _get_conn()
    try:
        rows = conn.execute(
            "SELECT * FROM interview_records WHERE user_id = ? ORDER BY id DESC LIMIT 25",
            (user_id,),
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()
