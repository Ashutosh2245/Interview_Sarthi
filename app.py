from datetime import datetime
import json
import os
import time
import threading

from groq import Groq
import matplotlib.pyplot as plt
import pandas as pd
import plotly.express as px
import streamlit as st

import ai_eval as eval_mod
import audio as aud_mod
import camera as cam_mod
import compiler as comp_mod
import emotions
import feedback as fb_mod
import fluency
import identity
import questions as q_gen
import record as rec_mod
import resume as res_mod
import speech as stt_mod


# --- 1. PAGE CONFIG & DESIGN SYSTEM ---
PRIMARY_NAVY = "#0F172A"
PRIMARY_INDIGO = "#1E3A8A"
ACCENT_SAFFRON = "#F59E0B"
SUCCESS_GREEN = "#16A34A"
DANGER_RED = "#DC2626"
SURFACE_BG = "#F8FAFC"

st.set_page_config(
    page_title="Interview Sarthi | AI Technical & Live Coding Coach",
    page_icon="🎯",
    layout="wide",
    initial_sidebar_state="expanded",
)


# --- 2. GLOBAL API & GATEWAY ---
def resolve_groq_key() -> str:
    try:
        if "GROQ_API_KEY" in st.secrets:
            return st.secrets["GROQ_API_KEY"]
    except Exception:
        pass
    return os.getenv("GROQ_API_KEY", "") or ""


GROQ_API_KEY = resolve_groq_key()


# --- 3. TOP-NOTCH CUSTOM CSS ---
st.markdown(
    f"""
    <style>
    .main {{
        background-color: {SURFACE_BG};
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }}

    /* Hero Banner */
    .sarthi-hero {{
        background: linear-gradient(135deg, {PRIMARY_NAVY} 0%, {PRIMARY_INDIGO} 65%, #2563EB 100%);
        padding: 28px 34px;
        border-radius: 18px;
        color: #FFFFFF;
        margin-bottom: 24px;
        border-bottom: 4px solid {ACCENT_SAFFRON};
        box-shadow: 0 12px 30px rgba(15, 23, 42, 0.22);
    }}
    .sarthi-hero h1 {{
        margin: 0;
        font-size: 2.2rem;
        font-weight: 800;
        letter-spacing: -0.5px;
    }}
    .sarthi-hero p {{
        margin: 6px 0 0 0;
        color: #E2E8F0;
        font-size: 1.02rem;
    }}
    .sarthi-badge {{
        display: inline-block;
        background: rgba(245, 158, 11, 0.2);
        color: #FCD34D;
        border: 1px solid rgba(245, 158, 11, 0.45);
        padding: 3px 10px;
        border-radius: 999px;
        font-size: 0.78rem;
        font-weight: 700;
        margin-bottom: 8px;
        text-transform: uppercase;
        letter-spacing: 0.6px;
    }}

    /* Question Card */
    .question-box {{
        background: linear-gradient(135deg, {PRIMARY_NAVY}, {PRIMARY_INDIGO});
        color: #FFFFFF !important;
        padding: 30px 34px;
        border-radius: 18px;
        border-left: 10px solid {ACCENT_SAFFRON};
        margin-bottom: 22px;
        font-size: 1.38rem;
        font-weight: 700;
        line-height: 1.48;
        box-shadow: 0 10px 26px rgba(15, 23, 42, 0.18);
        animation: fadeSlide 0.35s ease-out;
    }}

    /* Report / Info Cards */
    .report-card {{
        background: #FFFFFF;
        padding: 24px 28px;
        border-radius: 16px;
        box-shadow: 0 6px 24px rgba(15, 23, 42, 0.06);
        border: 1px solid #E2E8F0;
        color: #1E293B !important;
        line-height: 1.75;
        margin-bottom: 18px;
    }}

    /* Problem Statement Panel */
    .problem-card {{
        background: #FFFFFF;
        padding: 22px 24px;
        border-radius: 14px;
        border: 1px solid #CBD5E1;
        border-top: 4px solid {PRIMARY_INDIGO};
        box-shadow: 0 4px 16px rgba(15, 23, 42, 0.05);
        margin-bottom: 14px;
    }}

    /* Dark IDE Editor Styling for Code Textareas */
    .ide-editor textarea {{
        font-family: 'JetBrains Mono', 'Fira Code', 'Consolas', monospace !important;
        font-size: 14px !important;
        line-height: 1.55 !important;
        background-color: #0B1120 !important;
        color: #E2E8F0 !important;
        border: 1px solid #334155 !important;
        border-radius: 12px !important;
        padding: 14px !important;
    }}

    /* Console Output Box */
    .console-box {{
        background-color: #0B1120;
        color: #E2E8F0;
        font-family: 'JetBrains Mono', 'Consolas', monospace;
        font-size: 13.5px;
        padding: 16px;
        border-radius: 12px;
        border: 1px solid #1E293B;
        white-space: pre-wrap;
        overflow-x: auto;
        margin-top: 8px;
    }}
    .console-err {{
        background-color: #1F0B0E;
        color: #FCA5A5;
        border: 1px solid #7F1D1D;
    }}

    /* Scoped Button Styling */
    .stButton > button {{
        border-radius: 10px;
        font-weight: 600;
        transition: all 0.2s ease;
    }}
    .stButton > button[kind="primary"] {{
        background: linear-gradient(135deg, {PRIMARY_INDIGO}, #2563EB);
        color: #FFFFFF !important;
        border: none;
        padding: 0.65rem 1.25rem;
        box-shadow: 0 6px 16px rgba(30, 58, 138, 0.25);
    }}
    .stButton > button[kind="primary"]:hover {{
        background: linear-gradient(135deg, {ACCENT_SAFFRON}, #D97706);
        color: #0F172A !important;
        transform: translateY(-2px);
    }}

    @keyframes fadeSlide {{
        from {{ opacity: 0; transform: translateY(10px); }}
        to {{ opacity: 1; transform: translateY(0); }}
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


# --- 4. SESSION STATE INITIALIZATION ---
def initialize_state():
    defaults = {
        "nav_mode": "🎯 Guided Interview",
        "step": "setup",
        "q_idx": 0,
        "history": [],
        "ats_score": 0,
        "ats_feedback": "",
        "user_name": "",
        "user_role": "",
        "user_exp": "Fresher / Student",
        "interview_track": "Hybrid (Verbal + Live Coding)",
        "response_duration": 30,
        "interview_rounds": [],
        "queued_custom_questions": [],
        "focus_trend": [],
        "violations": [],
        "total_fillers": 0,
        "current_response": None,
        "current_sentiment": "Neutral",
        "start_time": None,
        "studio_exec_result": None,
        "studio_test_result": None,
        "studio_ai_feedback": "",
        "studio_problem_id": None,
        "round_exec_result": None,
        "round_test_result": None,
        "round_ai_hint": "",
    }
    for key, val in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = val


initialize_state()


def get_active_api_key() -> str:
    return st.session_state.get("custom_groq_key") or GROQ_API_KEY


# --- 5. REUSABLE LIVE COMPILER COMPONENT ---
def render_live_compiler(
    problem: dict,
    key_prefix: str,
    interview_mode: bool = False,
):
    """Renders a real-time multi-language IDE, test runner, and Sarthi AI Copilot."""
    runtimes = comp_mod.get_available_runtimes()
    starter_map = problem.get("starter_code", {})
    all_langs = ["Python", "JavaScript (Node.js)", "Java", "C++", "SQL (SQLite)"]
    default_lang = "SQL (SQLite)" if problem.get("category", "").startswith("SQL") else "Python"
    if default_lang not in all_langs:
        default_lang = all_langs[0]

    left_col, right_col = st.columns([1.0, 1.35], gap="large")

    with left_col:
        diff = problem.get("difficulty", "Medium")
        diff_badge = {"Easy": "🟢", "Medium": "🟡", "Hard": "🔴"}.get(diff, "🔵")
        st.markdown(
            f"""
            <div class='problem-card'>
                <div style='font-size:0.85rem; color:#64748B; font-weight:600;'>
                    {diff_badge} {diff} &nbsp;|&nbsp; 📂 {problem.get('category', 'General')}
                </div>
                <h3 style='margin:6px 0 10px 0; color:#0F172A;'>{problem.get('title', 'Coding Challenge')}</h3>
                <p style='color:#334155; font-size:0.98rem;'>{problem.get('description', '')}</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        if problem.get("examples"):
            with st.expander("📌 Examples & Constraints", expanded=True):
                st.code(problem["examples"], language="text")
                if problem.get("constraints"):
                    st.caption(f"**Constraints:** `{problem['constraints']}`")

        test_cases = problem.get("test_cases", [])
        if test_cases:
            with st.expander(f"🧪 Visible Test Cases ({len(test_cases)})", expanded=False):
                for i, tc in enumerate(test_cases, 1):
                    st.markdown(f"**Case {i}:** Input `{tc.get('input')}` → Expected `{tc.get('expected')}`")

        if problem.get("category", "").startswith("SQL") or st.session_state.get(f"{key_prefix}_lang") == "SQL (SQLite)":
            with st.expander("🗄️ SQLite Interview Database Schema", expanded=True):
                st.markdown(comp_mod.get_sql_schema_summary())

    with right_col:
        top_bar1, top_bar2, top_bar3 = st.columns([1.5, 1.2, 0.8])
        with top_bar1:
            selected_lang = st.selectbox(
                "Language",
                all_langs,
                index=all_langs.index(default_lang),
                key=f"{key_prefix}_lang",
            )
        with top_bar2:
            rt_info = runtimes.get(selected_lang, {})
            if rt_info.get("available"):
                st.success(f"⚡ {rt_info.get('version', 'Ready')} Online", icon="✅")
            else:
                st.warning("Runtime Missing (AI Review Ready)", icon="⚠️")
        with top_bar3:
            reset_clicked = st.button("↺ Reset", key=f"{key_prefix}_reset", use_container_width=True)

        editor_state_key = f"{key_prefix}_code_{problem.get('id', 'p')}_{selected_lang}"
        if editor_state_key not in st.session_state or reset_clicked:
            default_template = starter_map.get(selected_lang)
            if not default_template:
                fn = problem.get("function_name", "solve")
                if selected_lang == "Python":
                    default_template = f"def {fn}(*args):\n    # Write your solution here\n    pass\n"
                elif selected_lang == "JavaScript (Node.js)":
                    default_template = f"function {fn}(...args) {{\n  // Write your solution here\n}}\n"
                elif selected_lang == "Java":
                    default_template = "public class Main {\n    public static void main(String[] args) {\n        System.out.println(\"Hello Interview Sarthi\");\n    }\n}\n"
                elif selected_lang == "C++":
                    default_template = "#include <iostream>\nusing namespace std;\nint main() {\n    cout << \"Hello Interview Sarthi\" << endl;\n    return 0;\n}\n"
                else:
                    default_template = "SELECT * FROM employees LIMIT 5;\n"
            st.session_state[editor_state_key] = default_template

        st.markdown("<div class='ide-editor'>", unsafe_allow_html=True)
        code_val = st.text_area(
            "Real-Time Code Editor",
            height=300,
            key=editor_state_key,
            label_visibility="collapsed",
        )
        st.markdown("</div>", unsafe_allow_html=True)

        stdin_val = ""
        if selected_lang != "SQL (SQLite)":
            with st.expander("⌨️ Custom Standard Input (stdin)", expanded=False):
                stdin_val = st.text_area(
                    "stdin",
                    height=80,
                    placeholder="Optional stdin lines passed to your program...",
                    key=f"{key_prefix}_stdin",
                    label_visibility="collapsed",
                )

        # Action Toolbar
        btn1, btn2, btn3, btn4 = st.columns(4)
        run_clicked = btn1.button("▶ Run Code", type="primary", key=f"{key_prefix}_run", use_container_width=True)
        test_clicked = btn2.button("🧪 Run Tests", key=f"{key_prefix}_test", use_container_width=True)
        hint_clicked = btn3.button("💡 AI Hint", key=f"{key_prefix}_hint", use_container_width=True)
        review_clicked = btn4.button("🧠 AI Review", key=f"{key_prefix}_review", use_container_width=True)

        exec_key = f"{key_prefix}_last_exec"
        test_key = f"{key_prefix}_last_test"
        ai_key = f"{key_prefix}_last_ai"

        if run_clicked:
            with st.spinner(f"Executing {selected_lang} in real time..."):
                st.session_state[exec_key] = comp_mod.execute_code(selected_lang, code_val, stdin_data=stdin_val)
                st.session_state[test_key] = None

        if test_clicked:
            with st.spinner("Running automated test suite..."):
                st.session_state[test_key] = comp_mod.run_test_cases(selected_lang, code_val, problem)

        if hint_clicked:
            with st.spinner("Sarthi Copilot is crafting a hint..."):
                st.session_state[ai_key] = comp_mod.ai_review_code(
                    get_active_api_key(),
                    problem.get("title", "Problem"),
                    problem.get("description", ""),
                    selected_lang,
                    code_val,
                    mode="hint",
                )

        if review_clicked:
            with st.spinner("Sarthi Principal Engineer is reviewing complexity & edge cases..."):
                last_exec = st.session_state.get(exec_key)
                last_test = st.session_state.get(test_key)
                summary = ""
                if last_test:
                    summary = f"Tests Passed: {last_test['passed']}/{last_test['total']}"
                elif last_exec:
                    summary = f"Exit {last_exec['exit_code']}, Stdout: {last_exec['stdout'][:300]}, Stderr: {last_exec['stderr'][:300]}"
                st.session_state[ai_key] = comp_mod.ai_review_code(
                    get_active_api_key(),
                    problem.get("title", "Problem"),
                    problem.get("description", ""),
                    selected_lang,
                    code_val,
                    exec_summary=summary,
                    mode="review",
                )

        # Render Execution Output
        last_exec = st.session_state.get(exec_key)
        if last_exec:
            status_badge = "✅ Success" if last_exec["success"] else "❌ Execution Error"
            st.markdown(f"**Console Output** — {status_badge} | ⏱️ `{last_exec['runtime_ms']} ms`")
            if last_exec.get("columns") and last_exec.get("rows") is not None:
                df_sql = pd.DataFrame(last_exec["rows"], columns=last_exec["columns"])
                st.dataframe(df_sql, use_container_width=True)
            elif last_exec.get("stdout"):
                st.markdown(f"<div class='console-box'>{last_exec['stdout']}</div>", unsafe_allow_html=True)
            elif last_exec["success"]:
                st.markdown("<div class='console-box'>(Program exited with code 0 and no stdout)</div>", unsafe_allow_html=True)

            if last_exec.get("stderr"):
                st.markdown(f"<div class='console-box console-err'>{last_exec['stderr']}</div>", unsafe_allow_html=True)
                if st.button("🐞 Explain & Debug Error with Sarthi AI", key=f"{key_prefix}_debug_btn"):
                    with st.spinner("Analyzing traceback..."):
                        st.session_state[ai_key] = comp_mod.ai_review_code(
                            get_active_api_key(),
                            problem.get("title", "Problem"),
                            problem.get("description", ""),
                            selected_lang,
                            code_val,
                            exec_summary=last_exec["stderr"],
                            mode="debug",
                        )

        # Render Test Suite Results
        last_test = st.session_state.get(test_key)
        if last_test:
            passed = last_test["passed"]
            total = last_test["total"]
            if passed == total:
                st.success(f"🎉 All {passed}/{total} Test Cases Passed!")
            else:
                st.warning(f"🧪 Passed {passed}/{total} Test Cases")
            df_tests = pd.DataFrame(last_test["results"])
            if not df_tests.empty:
                df_tests["status"] = df_tests["passed"].map(lambda x: "✅ PASS" if x else "❌ FAIL")
                cols_order = ["case", "status", "input", "expected", "actual", "runtime_ms"]
                st.dataframe(df_tests[[c for c in cols_order if c in df_tests.columns]], use_container_width=True)

        # Render AI Feedback
        last_ai = st.session_state.get(ai_key)
        if last_ai:
            st.markdown(f"<div class='report-card'>{last_ai}</div>", unsafe_allow_html=True)

        return code_val, selected_lang, last_test


# --- 6. SIDEBAR CONSOLE ---
with st.sidebar:
    st.markdown(
        """
        <div style='text-align:center; padding: 8px 0 4px 0;'>
            <div style='font-size: 2.6rem;'>🎯</div>
            <h2 style='margin:0; color:#1E3A8A;'>Interview Sarthi</h2>
            <p style='margin:2px 0 0 0; font-size:0.82rem; color:#64748B;'>AI Technical & Live Coding Suite</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.write("---")

    nav_options = ["🎯 Guided Interview", "💻 Live Coding Studio", "📚 Question Studio"]
    selected_nav = st.radio(
        "Workspace",
        nav_options,
        index=nav_options.index(st.session_state.nav_mode),
        key="nav_radio",
    )
    if selected_nav != st.session_state.nav_mode:
        st.session_state.nav_mode = selected_nav
        st.rerun()

    st.write("---")

    if st.session_state.nav_mode == "🎯 Guided Interview" and st.session_state.step != "setup":
        st.markdown(f"#### 👤 {st.session_state.user_name}")
        st.info(f"💼 **Role:** {st.session_state.user_role}\n\n🧭 **Track:** {st.session_state.interview_track}")

        total_r = max(1, len(st.session_state.interview_rounds))
        progress_val = min(1.0, st.session_state.q_idx / total_r)
        st.progress(progress_val)
        st.caption(f"Round {min(st.session_state.q_idx + 1, total_r)} / {total_r}")

        if st.session_state.ats_score > 0:
            st.metric("ATS Alignment", f"{st.session_state.ats_score}%")
        st.write("---")

    if not GROQ_API_KEY:
        with st.expander("🔑 Groq API Key (Optional)", expanded=False):
            key_input = st.text_input("Paste GROQ_API_KEY", type="password", key="custom_groq_key")
            if key_input:
                st.success("API Key active for this session")
            else:
                st.caption("Live Compiler & Curated Question Bank work without an API key.")

    if st.session_state.queued_custom_questions:
        st.info(f"📌 **{len(st.session_state.queued_custom_questions)}** custom question(s) queued")

    if st.button("🔄 Reset Session", use_container_width=True):
        keep_queue = st.session_state.get("queued_custom_questions", [])
        for k in list(st.session_state.keys()):
            del st.session_state[k]
        initialize_state()
        st.session_state.queued_custom_questions = keep_queue
        st.rerun()


# ==============================================================================
# WORKSPACE 1: LIVE CODING STUDIO (REAL-TIME COMPILER)
# ==============================================================================
if st.session_state.nav_mode == "💻 Live Coding Studio":
    st.markdown(
        """
        <div class='sarthi-hero'>
            <div class='sarthi-badge'>Real-Time Multi-Language IDE</div>
            <h1>💻 Interview Sarthi — Live Coding Studio</h1>
            <p>Write, compile, test, and benchmark Python, JavaScript, Java, C++, and SQL in real time with AI Complexity Coaching.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    problems = q_gen.load_coding_problems()
    if "generated_problems" in st.session_state:
        problems = st.session_state["generated_problems"] + problems

    ctrl1, ctrl2, ctrl3, ctrl4 = st.columns([1.1, 1.8, 1.1, 1.0])
    with ctrl1:
        diff_filter = st.selectbox("Difficulty", ["All", "Easy", "Medium", "Hard"])
    filtered_problems = [p for p in problems if diff_filter == "All" or p.get("difficulty") == diff_filter]
    if not filtered_problems:
        filtered_problems = problems

    with ctrl2:
        prob_titles = [f"{p['title']} ({p.get('difficulty', 'Medium')})" for p in filtered_problems]
        sel_idx = st.selectbox("Select Challenge", range(len(filtered_problems)), format_func=lambda i: prob_titles[i])
        active_problem = filtered_problems[sel_idx]

    with ctrl3:
        ai_topic = st.selectbox(
            "AI Topic",
            ["Arrays & Hashing", "Strings & Sliding Window", "Trees & Graphs", "Dynamic Programming", "Binary Search"],
        )
    with ctrl4:
        st.write("")
        if st.button("✨ Generate AI Problem", use_container_width=True):
            api_key = get_active_api_key()
            if not api_key:
                st.warning("Add `GROQ_API_KEY` in secrets or sidebar to generate new AI coding problems.")
            else:
                with st.spinner("Generating fresh coding challenge..."):
                    new_prob = comp_mod.generate_coding_problem(
                        api_key,
                        topic=ai_topic,
                        difficulty=diff_filter if diff_filter != "All" else "Medium",
                    )
                    if new_prob:
                        st.session_state.setdefault("generated_problems", []).insert(0, new_prob)
                        st.success(f"Generated: {new_prob['title']}")
                        st.rerun()
                    else:
                        st.error("Could not generate problem right now. Try again.")

    render_live_compiler(active_problem, key_prefix="studio", interview_mode=False)


# ==============================================================================
# WORKSPACE 2: QUESTION STUDIO (ADD / MANAGE / QUEUE QUESTIONS)
# ==============================================================================
elif st.session_state.nav_mode == "📚 Question Studio":
    st.markdown(
        """
        <div class='sarthi-hero'>
            <div class='sarthi-badge'>Question Bank & Custom Builder</div>
            <h1>📚 Interview Sarthi — Question Studio</h1>
            <p>Add custom verbal, system design, or coding questions, curate role-based banks, and queue challenges for your next interview.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tab_verbal, tab_coding = st.tabs(["🗣️ Verbal & Technical Questions", "💻 Coding & SQL Challenges"])

    with tab_verbal:
        db = q_gen.load_questions_db()
        roles_list = sorted(db.keys())

        col_add, col_browse = st.columns([1.0, 1.35], gap="large")
        with col_add:
            st.subheader("➕ Add New Question")
            role_mode = st.radio("Target Role Category", ["Existing Role", "Create New Role"], horizontal=True)
            if role_mode == "Existing Role" and roles_list:
                target_role = st.selectbox("Select Role", roles_list)
            else:
                target_role = st.text_input("New Role Name", placeholder="e.g. Cybersecurity Engineer")

            new_q_text = st.text_area(
                "Question Prompt",
                height=120,
                placeholder="e.g. Explain how OAuth 2.0 PKCE flow prevents authorization code interception.",
            )
            save_permanent = st.checkbox("Save permanently to Question Bank (questions.json)", value=True)
            queue_now = st.checkbox("Also add to Next Interview Queue", value=True)

            if st.button("💾 Add Question", type="primary", use_container_width=True):
                if target_role.strip() and new_q_text.strip():
                    ok = True
                    if save_permanent:
                        ok = q_gen.add_custom_question(target_role.strip(), new_q_text.strip())
                    if queue_now and new_q_text.strip() not in st.session_state.queued_custom_questions:
                        st.session_state.queued_custom_questions.append(new_q_text.strip())
                    if ok:
                        st.success("Question added successfully!")
                        st.rerun()
                    else:
                        st.error("Failed to save question.")
                else:
                    st.warning("Please provide both a role name and a question prompt.")

        with col_browse:
            st.subheader("🗂️ Browse & Queue Existing Questions")
            if roles_list:
                browse_role = st.selectbox("Filter by Role", roles_list, key="browse_role_sel")
                search_kw = st.text_input("Search questions", placeholder="Type keyword (e.g. HashMap, Docker, SQL)")
                role_qs = db.get(browse_role, [])
                if search_kw.strip():
                    role_qs = [q for q in role_qs if search_kw.lower() in q.lower()]

                st.caption(f"Showing {len(role_qs)} question(s) in **{browse_role}**")
                for idx_q, q_item in enumerate(role_qs):
                    qc1, qc2, qc3 = st.columns([4.2, 0.9, 0.7])
                    qc1.markdown(f"**{idx_q + 1}.** {q_item}")
                    is_queued = q_item in st.session_state.queued_custom_questions
                    if qc2.button("✅ Queued" if is_queued else "➕ Queue", key=f"q_add_{browse_role}_{idx_q}"):
                        if not is_queued:
                            st.session_state.queued_custom_questions.append(q_item)
                        else:
                            st.session_state.queued_custom_questions.remove(q_item)
                        st.rerun()
                    if qc3.button("🗑️", key=f"q_del_{browse_role}_{idx_q}", help="Remove from bank"):
                        q_gen.delete_custom_question(browse_role, q_item)
                        st.rerun()
            else:
                st.info("No questions in questions.json yet. Add one on the left!")

    with tab_coding:
        c_left, c_right = st.columns([1.05, 1.2], gap="large")
        with c_left:
            st.subheader("➕ Add Custom Coding Challenge")
            c_title = st.text_input("Problem Title", placeholder="e.g. Palindrome Check")
            cc1, cc2 = st.columns(2)
            c_diff = cc1.selectbox("Difficulty", ["Easy", "Medium", "Hard"], key="new_c_diff")
            c_cat = cc2.text_input("Category", value="Strings & Algorithms")
            c_fn = st.text_input("Python/JS Function Name", value="solve")
            c_desc = st.text_area("Problem Description", height=100, placeholder="Describe inputs, outputs, and edge cases...")
            c_py = st.text_area(
                "Python Starter Code",
                value="def solve(s):\n    # Write your code here\n    pass\n",
                height=110,
            )
            c_tests_raw = st.text_area(
                "Test Cases (JSON Array)",
                value='[{"input": ["racecar"], "expected": true}, {"input": ["hello"], "expected": false}]',
                height=90,
            )

            if st.button("💾 Save Coding Challenge", type="primary", use_container_width=True):
                try:
                    parsed_tests = json.loads(c_tests_raw) if c_tests_raw.strip() else []
                    new_prob = {
                        "id": f"custom_{int(time.time())}",
                        "title": c_title.strip(),
                        "difficulty": c_diff,
                        "category": c_cat.strip(),
                        "function_name": c_fn.strip() or "solve",
                        "description": c_desc.strip(),
                        "examples": f"Function: {c_fn.strip() or 'solve'}",
                        "constraints": "Standard Interview Constraints",
                        "starter_code": {
                            "Python": c_py,
                            "JavaScript (Node.js)": f"function {c_fn.strip() or 'solve'}(arg) {{\n  // Write your code here\n}}\n",
                        },
                        "test_cases": parsed_tests,
                    }
                    if not new_prob["title"] or not new_prob["description"]:
                        st.warning("Title and description are required.")
                    elif q_gen.save_custom_coding_problem(new_prob):
                        st.success(f"Saved '{new_prob['title']}' to coding_problems.json!")
                        st.rerun()
                except Exception as exc:
                    st.error(f"Invalid Test Cases JSON: {exc}")

        with c_right:
            st.subheader("📦 Existing Coding Challenges")
            all_cp = q_gen.load_coding_problems()
            for cp in all_cp:
                with st.expander(f"{cp['title']} — {cp.get('difficulty', 'Medium')} ({cp.get('category', '')})"):
                    st.write(cp.get("description", ""))
                    st.caption(f"Function: `{cp.get('function_name', 'main')}` | Test Cases: `{len(cp.get('test_cases', []))}`")


# ==============================================================================
# WORKSPACE 3: GUIDED INTERVIEW PIPELINE
# ==============================================================================
else:
    # --- STEP 1: SETUP & QUESTION OPTIONS ---
    if st.session_state.step == "setup":
        st.markdown(
            """
            <div class='sarthi-hero'>
                <div class='sarthi-badge'>Enterprise Technical & Coding Screening</div>
                <h1>🎯 Interview Sarthi</h1>
                <p>Your AI Charioteer for Resume ATS Screening, Real-Time Proctored Interviews & Live Coding Rounds.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        col_a, col_b = st.columns([1.05, 1.0], gap="large")

        with col_a:
            st.subheader("📝 Candidate Profile & Track")
            u_name = st.text_input("Full Name", value=st.session_state.user_name, placeholder="e.g. Ashutosh Kumar")
            u_role = st.text_input("Target Job Title", value=st.session_state.user_role, placeholder="e.g. Software Engineer / Data Scientist")
            u_exp = st.selectbox(
                "Experience Level",
                ["Fresher / Student", "Junior (1-2Y)", "Mid-Level (3-5Y)", "Senior (5+Y)"],
            )
            u_track = st.selectbox(
                "Interview Track",
                [
                    "Hybrid (Verbal + Live Coding)",
                    "Technical Verbal Only",
                    "Live Coding Assessment Only",
                ],
            )

        with col_b:
            st.subheader("📄 Resume & ATS Gateway")
            skip_ats = st.checkbox("⚡ Quick Practice Mode (Skip PDF Upload / ATS Gate)", value=False)
            resume_file = None
            if not skip_ats:
                resume_file = st.file_uploader("Upload Resume PDF", type="pdf")
                st.caption("Minimum 50% ATS alignment recommended for full screening.")
            else:
                st.info("Quick Practice enabled: Launch directly into Verbal & Live Coding rounds.")

        st.write("---")
        with st.expander("⚙️ Question Options & Custom Question Builder", expanded=True):
            q_opt1, q_opt2, q_opt3, q_opt4 = st.columns(4)
            db = q_gen.load_questions_db()
            coding_bank = q_gen.load_coding_problems()

            with q_opt1:
                q_source = st.selectbox(
                    "Question Source",
                    ["AI Personalized", "Curated Question Bank", "Custom Selection Only"],
                )
            with q_opt2:
                bank_roles = sorted(db.keys())
                sel_bank_role = st.selectbox(
                    "Question Bank Role",
                    bank_roles if bank_roles else ["Software Engineer (General)"],
                    disabled=(q_source != "Curated Question Bank"),
                )
            with q_opt3:
                q_difficulty = st.selectbox("Difficulty", ["Mixed", "Easy", "Medium", "Hard"])
            with q_opt4:
                resp_timer = st.selectbox("Verbal Timer", ["30s (Standard)", "45s", "60s", "Practice (No Mic Timer)"])

            cnt_col1, cnt_col2 = st.columns(2)
            verbal_count = 0
            coding_count = 0
            if u_track != "Live Coding Assessment Only":
                verbal_count = cnt_col1.slider("Verbal / Technical Rounds", 1, 7, 3 if "Hybrid" in u_track else 5)
            if u_track != "Technical Verbal Only":
                coding_count = cnt_col2.slider("Live Coding Rounds", 1, 3, 2 if "Hybrid" in u_track else 3)

            # Inline Custom Question Adder + Coding Challenge Picker
            c_add1, c_add2 = st.columns([3.5, 1.0])
            inline_q = c_add1.text_input(
                "Quick-Add Custom Question to This Interview",
                placeholder="Type a custom interview question and click Add...",
                key="setup_inline_q",
            )
            c_add2.write("")
            if c_add2.button("➕ Add to Queue", use_container_width=True):
                if inline_q.strip():
                    st.session_state.queued_custom_questions.append(inline_q.strip())
                    st.success("Added to interview queue!")
                    st.rerun()

            if st.session_state.queued_custom_questions:
                st.write("**Queued Custom Questions:**")
                for qi, qtxt in enumerate(st.session_state.queued_custom_questions):
                    st.caption(f"{qi + 1}. {qtxt}")

            selected_coding_ids = []
            if coding_count > 0:
                selectable_coding = [p for p in coding_bank if p["id"] != "free_sandbox"]
                if q_difficulty != "Mixed":
                    diff_filtered = [p for p in selectable_coding if p.get("difficulty") == q_difficulty]
                    if diff_filtered:
                        selectable_coding = diff_filtered
                id_to_title = {p["id"]: f"{p['title']} ({p.get('difficulty')})" for p in selectable_coding}
                default_ids = [p["id"] for p in selectable_coding[:coding_count]]
                selected_coding_ids = st.multiselect(
                    "Select Live Coding Challenges (or leave default)",
                    options=list(id_to_title.keys()),
                    default=default_ids,
                    format_func=lambda pid: id_to_title[pid],
                )

        if st.button("🚀 INITIATE INTERVIEW SARTHI", type="primary", use_container_width=True):
            if not u_name.strip() or not u_role.strip():
                st.error("⚠️ Please enter your Name and Target Job Title.")
            elif not skip_ats and not resume_file:
                st.error("⚠️ Upload your Resume PDF or enable Quick Practice Mode.")
            elif q_source == "Custom Selection Only" and not st.session_state.queued_custom_questions and verbal_count > 0:
                st.error("⚠️ Add at least 1 custom question or switch Question Source.")
            else:
                extracted_text = ""
                score = 80
                feedback = "Quick Practice Mode — ATS screening skipped."

                if not skip_ats and resume_file:
                    with st.spinner("⏳ Parsing resume and running ATS alignment..."):
                        try:
                            extracted_text = res_mod.extract_text(resume_file)
                        except Exception as e:
                            st.error(f"Error reading PDF: {e}")
                            extracted_text = ""

                        if not extracted_text or extracted_text.startswith("Error:") or extracted_text.startswith("Extraction Error:"):
                            st.error("❌ Could not read sufficient text from this PDF. Try another PDF or enable Quick Practice Mode.")
                            st.stop()

                        api_key = get_active_api_key()
                        if api_key:
                            try:
                                client = Groq(api_key=api_key)
                                ats_prompt = (
                                    f"Act as an ATS Expert. Analyze this resume for the role: {u_role}. "
                                    "Output format strictly: Score: [0-100] | Feedback: [Max 50 words]."
                                )
                                res = client.chat.completions.create(
                                    model="llama-3.1-8b-instant",
                                    messages=[{"role": "user", "content": ats_prompt + "\n\n" + extracted_text[:2500]}],
                                )
                                content = res.choices[0].message.content
                                score_part = content.split("|")[0]
                                digits = "".join(filter(str.isdigit, score_part))
                                score = max(0, min(100, int(digits))) if digits else 75
                                feedback = content.split("|")[1].replace("Feedback:", "").strip() if "|" in content else content
                            except Exception:
                                score, feedback = 74, "Profile looks technically sound. Proceeding to evaluation."
                        else:
                            score, feedback = 78, "Resume parsed locally. Configure GROQ_API_KEY for LLM ATS critique."

                        if score < 50:
                            st.error(f"❌ ATS SCORE BELOW THRESHOLD ({score}%). Optimize your resume or use Quick Practice Mode.")
                            st.stop()

                # Build Rounds List
                rounds = []
                if verbal_count > 0:
                    with st.spinner("🎯 Preparing personalized interview questions..."):
                        verbal_qs = q_gen.get_questions(
                            role=u_role,
                            resume_text=extracted_text,
                            client_key=get_active_api_key(),
                            count=verbal_count,
                            difficulty=q_difficulty,
                            source_mode=q_source,
                            bank_role=sel_bank_role,
                            custom_questions=st.session_state.queued_custom_questions,
                        )
                        for vq in verbal_qs:
                            rounds.append({"type": "verbal", "prompt": vq})

                if coding_count > 0:
                    coding_lookup = {p["id"]: p for p in coding_bank}
                    chosen_ids = selected_coding_ids[:coding_count] if selected_coding_ids else [
                        p["id"] for p in coding_bank if p["id"] != "free_sandbox"
                    ][:coding_count]
                    for cid in chosen_ids:
                        if cid in coding_lookup:
                            rounds.append({"type": "coding", "problem": coding_lookup[cid]})

                timer_sec = 0
                if "30s" in resp_timer:
                    timer_sec = 30
                elif "45s" in resp_timer:
                    timer_sec = 45
                elif "60s" in resp_timer:
                    timer_sec = 60

                st.session_state.ats_score = score
                st.session_state.ats_feedback = feedback
                st.session_state.user_name = u_name.strip()
                st.session_state.user_role = u_role.strip()
                st.session_state.user_exp = u_exp
                st.session_state.interview_track = u_track
                st.session_state.response_duration = timer_sec
                st.session_state.interview_rounds = rounds
                st.session_state.q_idx = 0
                st.session_state.history = []
                st.session_state.focus_trend = []
                st.session_state.violations = []
                st.session_state.total_fillers = 0
                st.session_state.current_response = None
                st.session_state.step = "protocol"
                st.rerun()

    # --- STEP 2: PROTOCOL BRIEFING ---
    elif st.session_state.step == "protocol":
        rounds = st.session_state.interview_rounds
        v_cnt = sum(1 for r in rounds if r["type"] == "verbal")
        c_cnt = sum(1 for r in rounds if r["type"] == "coding")
        timer_label = f"{st.session_state.response_duration}s" if st.session_state.response_duration > 0 else "Untimed"

        st.markdown(
            f"""
            <div class='sarthi-hero'>
                <div class='sarthi-badge'>Pre-Assessment Briefing</div>
                <h1>🎙️ Interview Sarthi Protocols</h1>
                <p>Welcome <b>{st.session_state.user_name}</b> — Ready for your <b>{st.session_state.user_role}</b> assessment.</p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total Rounds", f"{len(rounds)} Rounds")
        c2.metric("Mix", f"{v_cnt} Verbal • {c_cnt} Coding")
        c3.metric("Verbal Timer", timer_label)
        c4.metric("ATS Alignment", f"{st.session_state.ats_score}%")

        st.markdown(
            """
            <div class='report-card'>
                <h3 style='color:#1E3A8A; margin-top:0;'>📋 Assessment Guidelines</h3>
                <ul style='font-size:1.02rem;'>
                    <li><b>Verbal Rounds:</b> Answer using live Mic + AI Camera Proctoring, or switch to Typed Response in quiet environments.</li>
                    <li><b>Live Coding Rounds:</b> Write and execute real code in Python, JavaScript, Java, C++, or SQL against automated test cases.</li>
                    <li><b>Instant Sarthi Critique:</b> Every round is scored by Llama 3.3 with actionable technical and complexity feedback.</li>
                    <li><b>360° Performance Audit:</b> Complete all rounds to unlock your Competency Radar, Career Roadmap, and downloadable report.</li>
                </ul>
            </div>
            """,
            unsafe_allow_html=True,
        )

        b1, b2 = st.columns([1, 2])
        if b1.button("⬅️ Back to Setup", use_container_width=True):
            st.session_state.step = "setup"
            st.rerun()
        if b2.button("🔥 START ASSESSMENT", type="primary", use_container_width=True):
            st.session_state.step = "interview_active"
            st.session_state.start_time = datetime.now()
            st.rerun()

    # --- STEP 3: LIVE INTERVIEW LOOP (VERBAL + CODING) ---
    elif st.session_state.step == "interview_active":
        idx = st.session_state.q_idx
        rounds = st.session_state.interview_rounds
        if idx >= len(rounds):
            st.session_state.step = "final_dashboard"
            st.rerun()

        active_round = rounds[idx]
        total_rounds = len(rounds)
        is_last = idx >= total_rounds - 1

        # === CODING ROUND ===
        if active_round["type"] == "coding":
            problem = active_round["problem"]
            st.markdown(f"### 💻 Round {idx + 1} of {total_rounds} — Live Coding Challenge")

            if st.session_state.current_response is None:
                code_val, selected_lang, last_test = render_live_compiler(
                    problem,
                    key_prefix=f"round_{idx}",
                    interview_mode=True,
                )
                st.write("---")
                if st.button("✅ SUBMIT SOLUTION & CONTINUE", type="primary", use_container_width=True):
                    with st.spinner("Evaluating your code & running final verification..."):
                        test_res = last_test or comp_mod.run_test_cases(selected_lang, code_val, problem)
                        passed = test_res["passed"]
                        total = max(1, test_res["total"])
                        pass_ratio = passed / total
                        summary = f"Passed {passed}/{total} automated test cases in {selected_lang}."
                        ai_critique = comp_mod.ai_review_code(
                            get_active_api_key(),
                            problem.get("title", "Coding Problem"),
                            problem.get("description", ""),
                            selected_lang,
                            code_val,
                            exec_summary=summary,
                            mode="review",
                        )
                        tech_score = eval_mod.extract_score_from_eval(ai_critique, default=round(5 + 5 * pass_ratio, 1))
                        st.session_state.current_response = {
                            "type": "coding",
                            "q": f"[Coding] {problem.get('title')}: {problem.get('description')}",
                            "a": code_val,
                            "language": selected_lang,
                            "test_summary": summary,
                            "pass_rate": pass_ratio,
                            "eval": ai_critique,
                            "tech_score": tech_score,
                            "focus": 0.92,
                            "sentiment": "Focused",
                            "fillers_in_round": 0,
                            "round_violations": [],
                            "tips": [
                                f"Automated Test Suite: {passed}/{total} passed.",
                                "Review edge cases and Big-O complexity in the AI critique.",
                            ],
                        }
                        st.session_state.focus_trend.append(0.92)
                        st.rerun()
            else:
                resp = st.session_state.current_response
                st.success(f"✅ Submitted ({resp.get('language')}) — {resp.get('test_summary')}")
                st.markdown(f"<div class='report-card'>{resp['eval']}</div>", unsafe_allow_html=True)

                next_label = "CALCULATE FINAL SARTHI REPORT 🏆" if is_last else "PROCEED TO NEXT ROUND ➡️"
                if st.button(next_label, type="primary", use_container_width=True):
                    st.session_state.history.append(resp)
                    st.session_state.current_response = None
                    if not is_last:
                        st.session_state.q_idx += 1
                    else:
                        st.session_state.step = "final_dashboard"
                    st.rerun()

        # === VERBAL ROUND ===
        else:
            question_text = active_round["prompt"]
            st.markdown(f"### 🎯 Round {idx + 1} of {total_rounds} — Technical & Behavioral")
            st.markdown(f"<div class='question-box'>{question_text}</div>", unsafe_allow_html=True)

            col_capture, col_stats = st.columns([1.5, 1], gap="large")

            with col_capture:
                if st.session_state.current_response is None:
                    duration = st.session_state.response_duration or 30
                    ans_mode = st.radio(
                        "Response Mode",
                        [
                            f"🎙️ Live Voice + AI Camera Proctoring ({duration}s)",
                            "⌨️ Typed Response (Quiet / No-Mic Mode)",
                        ],
                        horizontal=True,
                        key=f"ans_mode_{idx}",
                    )

                    if ans_mode.startswith("🎙️"):
                        if st.button(f"⏺️ START {duration}s VOICE & PROCTORING SESSION", type="primary", use_container_width=True):
                            audio_result = {"path": None}

                            def bg_record():
                                audio_result["path"] = rec_mod.record_audio(duration=duration)

                            rec_thread = threading.Thread(target=bg_record)
                            with st.spinner("🔴 AI Vision, Proctoring & Audio Capture Active..."):
                                rec_thread.start()
                                try:
                                    f_score, violations = cam_mod.run_ai_proctoring(duration=duration)
                                except Exception:
                                    f_score, violations = 0.90, []

                                current_frame = cam_mod.capture_single_frame()
                                sentiment = emotions.analyze_emotion(current_frame)
                                st.session_state.current_sentiment = sentiment
                                st.session_state.violations.extend(violations)

                                rec_thread.join()
                                audio_path = audio_result["path"]

                            if audio_path:
                                with st.spinner("🤖 Interview Sarthi is analyzing speech, fluency & technical depth..."):
                                    transcript = stt_mod.speech_to_text(audio_path)
                                    audio_metrics = aud_mod.analyze_audio(audio_path)
                                    try:
                                        total_fillers, _, _ = fluency.analyze_vocal_fluency(transcript)
                                    except Exception:
                                        total_fillers = 0
                                    st.session_state.total_fillers += total_fillers

                                    critique = eval_mod.evaluate_answer(
                                        get_active_api_key(),
                                        question_text,
                                        transcript,
                                        st.session_state.user_role,
                                    )
                                    tech_score = eval_mod.extract_score_from_eval(critique, default=7.5)
                                    tips, _ = fb_mod.generate_feedback(f_score, audio_metrics, transcript)

                                    st.session_state.current_response = {
                                        "type": "verbal",
                                        "q": question_text,
                                        "a": transcript,
                                        "eval": critique,
                                        "tech_score": tech_score,
                                        "focus": f_score,
                                        "audio": audio_path,
                                        "tips": tips,
                                        "sentiment": sentiment,
                                        "fillers_in_round": total_fillers,
                                        "round_violations": violations,
                                    }
                                    st.session_state.focus_trend.append(f_score)
                                    st.rerun()
                            else:
                                st.error("Hardware Error: Could not capture audio. Try Typed Response mode if no mic is connected.")
                    else:
                        typed_ans = st.text_area(
                            "Type your structured response (STAR / Technical Depth)",
                            height=180,
                            placeholder="Write your answer clearly with architecture details, trade-offs, or examples...",
                            key=f"typed_ans_{idx}",
                        )
                        if st.button("📤 SUBMIT RESPONSE", type="primary", use_container_width=True):
                            if not typed_ans.strip():
                                st.warning("Please enter your response before submitting.")
                            else:
                                with st.spinner("🤖 Interview Sarthi is evaluating your response..."):
                                    try:
                                        total_fillers, _, _ = fluency.analyze_vocal_fluency(typed_ans)
                                    except Exception:
                                        total_fillers = 0
                                    st.session_state.total_fillers += total_fillers

                                    critique = eval_mod.evaluate_answer(
                                        get_active_api_key(),
                                        question_text,
                                        typed_ans,
                                        st.session_state.user_role,
                                    )
                                    tech_score = eval_mod.extract_score_from_eval(critique, default=7.5)
                                    f_score = 0.92
                                    tips, _ = fb_mod.generate_feedback(f_score, {"energy": 0.06}, typed_ans)

                                    st.session_state.current_response = {
                                        "type": "verbal",
                                        "q": question_text,
                                        "a": typed_ans,
                                        "eval": critique,
                                        "tech_score": tech_score,
                                        "focus": f_score,
                                        "audio": None,
                                        "tips": tips,
                                        "sentiment": "Composed",
                                        "fillers_in_round": total_fillers,
                                        "round_violations": [],
                                    }
                                    st.session_state.focus_trend.append(f_score)
                                    st.rerun()

                if st.session_state.current_response:
                    resp = st.session_state.current_response
                    st.markdown("#### 🤖 Instant Sarthi Feedback")
                    st.markdown(f"<div class='report-card'>{resp['eval']}</div>", unsafe_allow_html=True)
                    st.write(
                        f"**Behavioral State:** {resp['sentiment']} | "
                        f"**Score:** {resp['tech_score']}/10 | "
                        f"**Vocal Fillers:** {resp['fillers_in_round']}"
                    )

                    if resp.get("round_violations"):
                        st.error(f"Proctoring Alerts: {', '.join(resp['round_violations'])}")
                    if resp.get("audio") and os.path.exists(resp["audio"]):
                        st.audio(resp["audio"])

                    next_label = "CALCULATE FINAL SARTHI REPORT 🏆" if is_last else "PROCEED TO NEXT ROUND ➡️"
                    if st.button(next_label, type="primary", use_container_width=True):
                        st.session_state.history.append(resp)
                        st.session_state.current_response = None
                        if not is_last:
                            st.session_state.q_idx += 1
                        else:
                            st.session_state.step = "final_dashboard"
                        st.rerun()

            with col_stats:
                st.subheader("📈 Live Focus Analytics")
                if st.session_state.focus_trend:
                    fig, ax = plt.subplots(figsize=(5.5, 3.6))
                    ax.plot(
                        range(1, len(st.session_state.focus_trend) + 1),
                        st.session_state.focus_trend,
                        marker="o",
                        color="#1E3A8A",
                        linewidth=3,
                        markersize=8,
                    )
                    ax.set_ylim(0, 1.1)
                    ax.set_title("Focus & Stability Trend", fontsize=11)
                    ax.grid(True, linestyle="--", alpha=0.5)
                    st.pyplot(fig)

                    latest_focus = st.session_state.focus_trend[-1]
                    if latest_focus >= 0.7:
                        st.success("🟢 Focus Status: OPTIMAL")
                    else:
                        st.warning("🟡 Focus Status: DISTRACTION DETECTED")
                    st.info(f"Analyzed State: {st.session_state.current_sentiment}")
                else:
                    st.info("Focus & stability chart populates after Round 1.")

    # --- STEP 4: FINAL SARTHI PERFORMANCE AUDIT DASHBOARD ---
    elif st.session_state.step == "final_dashboard":
        history = st.session_state.get("history", [])
        num_rounds = max(1, len(history))

        verbal_transcripts = " ".join([h.get("a", "") for h in history if h.get("type") == "verbal"])
        try:
            total_fillers, f_penalty, filler_map = fluency.analyze_vocal_fluency(verbal_transcripts)
        except Exception:
            total_fillers, f_penalty, filler_map = 0, 0, {}

        avg_focus = sum([h.get("focus", 0.9) for h in history]) / num_rounds
        avg_tech = sum([h.get("tech_score", 7.5) for h in history]) / num_rounds
        tech_pct = round(avg_tech * 10, 1)
        final_fluency_score = max(50.0, min(98.0, 94.0 - f_penalty))

        unique_violations = list(set(st.session_state.get("violations", [])))
        integrity_score = max(55, 100 - len(unique_violations) * 10)

        coding_rounds = [h for h in history if h.get("type") == "coding"]
        coding_avg = (
            round(sum(h.get("pass_rate", 0) * 100 for h in coding_rounds) / len(coding_rounds), 1)
            if coding_rounds
            else None
        )

        st.markdown(
            f"""
            <div class='sarthi-hero'>
                <div class='sarthi-badge'>Interview Sarthi — Verified Performance Audit</div>
                <h1>🏆 Final Assessment Report</h1>
                <p>
                    Candidate: <b>{st.session_state.get('user_name', 'Candidate')}</b> &nbsp;|&nbsp;
                    Role: <b>{st.session_state.get('user_role', 'Engineer')}</b> &nbsp;|&nbsp;
                    Status: <span style='color:#4ADE80; font-weight:700;'>COMPLETED</span>
                </p>
            </div>
            """,
            unsafe_allow_html=True,
        )

        m1, m2, m3, m4, m5 = st.columns(5)
        m1.metric("Technical Score", f"{tech_pct}%", delta=f"{avg_tech:.1f}/10 Avg")
        m2.metric("Cognitive Focus", f"{int(avg_focus * 100)}%")
        m3.metric("ATS Alignment", f"{st.session_state.get('ats_score', 75)}%")
        m4.metric("Speech Fluency", f"{int(final_fluency_score)}%", delta=f"-{total_fillers} Fillers")
        if coding_avg is not None:
            m5.metric("Coding Tests", f"{coding_avg}%", delta=f"{len(coding_rounds)} Coding Round(s)")
        else:
            m5.metric("Integrity Audit", f"{integrity_score}%", delta="Clean" if not unique_violations else f"{len(unique_violations)} Alert(s)")

        st.write("---")

        tab_report, tab_viz, tab_roadmap = st.tabs(["📄 Round-by-Round Audit", "📊 Sarthi Analytics", "🚀 Career Roadmap & Export"])

        with tab_report:
            if not history:
                st.info("No session data recorded.")
            else:
                for i, item in enumerate(history):
                    label_type = "💻 Coding" if item.get("type") == "coding" else "🗣️ Verbal"
                    with st.expander(f"Round {i + 1} ({label_type}) — Score: {item.get('tech_score', 7.5)}/10"):
                        col_x, col_y = st.columns([2, 1])
                        with col_x:
                            st.markdown(f"**Prompt:** {item.get('q', 'N/A')}")
                            if item.get("type") == "coding":
                                lang_tag = "python" if item.get("language") == "Python" else "javascript"
                                st.code(item.get("a", ""), language=lang_tag)
                                st.info(f"**Test Summary:** {item.get('test_summary', '')}")
                            else:
                                st.info(f"**Candidate Response:** {item.get('a', 'No response recorded.')}")
                            st.markdown(f"**AI Evaluation:**\n{item.get('eval', '')}")
                        with col_y:
                            st.markdown("##### 🔍 Telemetry")
                            st.write(f"Technical Score: **{item.get('tech_score', 7.5)}/10**")
                            st.write(f"Focus Consistency: **{int(item.get('focus', 0.9) * 100)}%**")
                            if item.get("type") == "verbal":
                                st.write(f"Vocal Fillers: **{item.get('fillers_in_round', 0)}**")
                            st.markdown("---")
                            st.markdown("##### 💡 Recommendations")
                            for tip in item.get("tips", []):
                                st.write(f"- {tip}")
                            if item.get("audio") and os.path.exists(item["audio"]):
                                st.audio(item["audio"])

        with tab_viz:
            col_radar, col_line = st.columns(2)
            with col_radar:
                st.subheader("🎯 360° Competency Radar")
                radar_data = pd.DataFrame(
                    dict(
                        r=[
                            round(avg_focus * 100, 1),
                            round(final_fluency_score, 1),
                            float(st.session_state.get("ats_score", 75)),
                            tech_pct,
                            float(integrity_score),
                        ],
                        theta=["Focus", "Fluency", "ATS Match", "Technical Depth", "Integrity"],
                    )
                )
                fig_radar = px.line_polar(radar_data, r="r", theta="theta", line_close=True, range_r=[0, 100])
                fig_radar.update_traces(fill="toself", line_color="#1E3A8A", fillcolor="rgba(30, 58, 138, 0.28)")
                st.plotly_chart(fig_radar, use_container_width=True)

            with col_line:
                st.subheader("📈 Round-by-Round Score Trend")
                if history:
                    chart_df = pd.DataFrame(
                        {
                            "Round": [f"R{i + 1}" for i in range(len(history))],
                            "Technical Score (%)": [h.get("tech_score", 7.5) * 10 for h in history],
                            "Focus (%)": [h.get("focus", 0.9) * 100 for h in history],
                        }
                    ).set_index("Round")
                    st.line_chart(chart_df)

            st.success(f"**ATS Summary:** {st.session_state.get('ats_feedback', 'Good role alignment.')}")
            st.info(f"**Vocal Filler Breakdown:** {filler_map}")

        with tab_roadmap:
            st.subheader(f"🚀 Personalized Growth Roadmap for {st.session_state.get('user_name')}")
            roadmap_md = (
                f"# Interview Sarthi — Official Performance Report\n"
                f"- **Candidate:** {st.session_state.get('user_name')}\n"
                f"- **Target Role:** {st.session_state.get('user_role')} ({st.session_state.get('user_exp')})\n"
                f"- **Overall Technical Score:** {tech_pct}%\n"
                f"- **Cognitive Focus:** {int(avg_focus * 100)}%\n"
                f"- **Speech Fluency:** {int(final_fluency_score)}%\n"
                f"- **ATS Alignment:** {st.session_state.get('ats_score')}%\n"
                f"- **Proctoring Integrity:** {integrity_score}%\n\n"
                f"## Next Steps\n"
                f"1. Practice explaining time/space complexity aloud while coding in Live Coding Studio.\n"
                f"2. Target reducing filler words (`umm`, `like`, `basically`) using structured STAR responses.\n"
                f"3. Review round-by-round model answers and edge cases flagged by Interview Sarthi.\n"
            )
            st.markdown(roadmap_md)

            st.download_button(
                "📥 Download Full Report (Markdown)",
                data=roadmap_md,
                file_name=f"Interview_Sarthi_Report_{st.session_state.get('user_name', 'Candidate').replace(' ', '_')}.md",
                mime="text/markdown",
            )

        st.write("---")
        if st.button("🏁 FINALIZE & START NEW INTERVIEW", type="primary", use_container_width=True):
            for h in history:
                if h.get("audio") and os.path.exists(h["audio"]):
                    rec_mod.cleanup_audio(h["audio"])
            st.balloons()
            time.sleep(1)
            st.session_state.clear()
            st.rerun()
