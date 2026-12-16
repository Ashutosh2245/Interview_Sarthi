import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import time
from typing import Any, Dict, List, Optional

from groq import Groq


def get_available_runtimes() -> Dict[str, Dict[str, Any]]:
    """Detects locally available compilers and interpreters for real-time execution."""
    runtimes = {
        "Python": {
            "available": True,
            "executable": sys.executable,
            "extension": ".py",
            "version": f"Python {sys.version.split()[0]}",
        },
        "JavaScript (Node.js)": {
            "available": shutil.which("node") is not None,
            "executable": shutil.which("node"),
            "extension": ".js",
            "version": "Node.js",
        },
        "Java": {
            "available": shutil.which("javac") is not None and shutil.which("java") is not None,
            "executable": shutil.which("javac"),
            "extension": ".java",
            "version": "JDK",
        },
        "C++": {
            "available": shutil.which("g++") is not None,
            "executable": shutil.which("g++"),
            "extension": ".cpp",
            "version": "g++",
        },
        "SQL (SQLite)": {
            "available": True,
            "executable": "sqlite3 (built-in)",
            "extension": ".sql",
            "version": f"SQLite {sqlite3.sqlite_version}",
        },
    }
    return runtimes


def _create_seeded_sqlite_conn() -> sqlite3.Connection:
    """Creates an in-memory SQLite database pre-populated with interview tables."""
    conn = sqlite3.connect(":memory:")
    cur = conn.cursor()

    cur.executescript(
        """
        CREATE TABLE departments (
            dept_id INTEGER PRIMARY KEY,
            dept_name TEXT NOT NULL,
            location TEXT NOT NULL
        );

        CREATE TABLE employees (
            emp_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            dept_id INTEGER,
            role TEXT NOT NULL,
            salary INTEGER NOT NULL,
            hire_year INTEGER NOT NULL,
            FOREIGN KEY (dept_id) REFERENCES departments(dept_id)
        );

        CREATE TABLE orders (
            order_id INTEGER PRIMARY KEY,
            customer_name TEXT NOT NULL,
            emp_id INTEGER,
            amount REAL NOT NULL,
            status TEXT NOT NULL,
            order_date TEXT NOT NULL
        );

        INSERT INTO departments VALUES
            (1, 'Engineering', 'Bengaluru'),
            (2, 'Data Science', 'Hyderabad'),
            (3, 'Product', 'Pune'),
            (4, 'Human Resources', 'Noida');

        INSERT INTO employees VALUES
            (101, 'Aarav Sharma', 1, 'Senior SDE', 185000, 2021),
            (102, 'Priya Verma', 1, 'Backend Engineer', 145000, 2022),
            (103, 'Rohan Mehta', 2, 'ML Engineer', 175000, 2021),
            (104, 'Ananya Iyer', 2, 'Data Scientist', 160000, 2023),
            (105, 'Vikram Nair', 1, 'Frontend Lead', 165000, 2020),
            (106, 'Neha Gupta', 3, 'Product Manager', 155000, 2022),
            (107, 'Kabir Joshi', 4, 'Tech Recruiter', 95000, 2024),
            (108, 'Sneha Patel', 2, 'Data Analyst', 115000, 2023);

        INSERT INTO orders VALUES
            (1001, 'Acme Corp', 101, 4500.00, 'Completed', '2026-01-12'),
            (1002, 'NovaTech', 103, 7200.50, 'Completed', '2026-01-18'),
            (1003, 'Vertex AI', 104, 3100.00, 'Pending', '2026-02-02'),
            (1004, 'Zenith Labs', 101, 8900.00, 'Completed', '2026-02-14'),
            (1005, 'CloudNine', 102, 2400.00, 'Cancelled', '2026-02-20'),
            (1006, 'Pulse IO', 106, 5600.00, 'Completed', '2026-03-01');
        """
    )
    conn.commit()
    return conn


def get_sql_schema_summary() -> str:
    """Returns a concise markdown description of available SQL sandbox tables."""
    return (
        "**Available SQLite Tables:**\n"
        "- `departments(dept_id, dept_name, location)`\n"
        "- `employees(emp_id, name, dept_id, role, salary, hire_year)`\n"
        "- `orders(order_id, customer_name, emp_id, amount, status, order_date)`"
    )


def execute_sql(query: str) -> Dict[str, Any]:
    """Executes SQL queries safely against an in-memory seeded SQLite database."""
    start = time.perf_counter()
    if not query or not query.strip():
        return {
            "success": False,
            "stdout": "",
            "stderr": "Please enter a SQL query to execute.",
            "exit_code": 1,
            "runtime_ms": 0.0,
            "rows": [],
            "columns": [],
        }

    conn = _create_seeded_sqlite_conn()
    try:
        cur = conn.cursor()
        statements = [s.strip() for s in query.split(";") if s.strip()]
        rows: List[Any] = []
        columns: List[str] = []
        output_lines: List[str] = []

        for stmt in statements:
            cur.execute(stmt)
            if cur.description:
                columns = [desc[0] for desc in cur.description]
                fetched = cur.fetchall()
                rows = [list(r) for r in fetched]
                output_lines.append(" | ".join(columns))
                output_lines.append("-" * max(10, len(output_lines[-1])))
                for r in rows:
                    output_lines.append(" | ".join(str(v) for v in r))
                output_lines.append(f"\n({len(rows)} row(s) returned)")
            else:
                conn.commit()
                output_lines.append(f"Query executed successfully. Rows affected: {cur.rowcount}")

        elapsed = round((time.perf_counter() - start) * 1000, 2)
        return {
            "success": True,
            "stdout": "\n".join(output_lines),
            "stderr": "",
            "exit_code": 0,
            "runtime_ms": elapsed,
            "rows": rows,
            "columns": columns,
        }
    except Exception as exc:
        elapsed = round((time.perf_counter() - start) * 1000, 2)
        return {
            "success": False,
            "stdout": "",
            "stderr": f"SQL Error: {exc}",
            "exit_code": 1,
            "runtime_ms": elapsed,
            "rows": [],
            "columns": [],
        }
    finally:
        conn.close()


def execute_code(
    language: str,
    code: str,
    stdin_data: str = "",
    timeout_sec: int = 10,
) -> Dict[str, Any]:
    """Executes candidate code in a sandboxed temp directory with timeout protection."""
    if language == "SQL (SQLite)":
        return execute_sql(code)

    if not code or not code.strip():
        return {
            "success": False,
            "stdout": "",
            "stderr": "Editor is empty. Write some code first.",
            "exit_code": 1,
            "runtime_ms": 0.0,
        }

    runtimes = get_available_runtimes()
    rt = runtimes.get(language)
    if not rt or not rt["available"]:
        return {
            "success": False,
            "stdout": "",
            "stderr": (
                f"{language} compiler/runtime is not installed on this machine. "
                "You can still use Python, JavaScript (Node.js), Java, or SQL (SQLite), "
                "or click 'AI Dry-Run & Review' for feedback."
            ),
            "exit_code": 127,
            "runtime_ms": 0.0,
        }

    with tempfile.TemporaryDirectory() as tmpdir:
        try:
            run_cmd: List[str]
            if language == "Python":
                src = os.path.join(tmpdir, "solution.py")
                with open(src, "w", encoding="utf-8") as f:
                    f.write(code)
                run_cmd = [rt["executable"], "-u", src]

            elif language == "JavaScript (Node.js)":
                src = os.path.join(tmpdir, "solution.js")
                with open(src, "w", encoding="utf-8") as f:
                    f.write(code)
                run_cmd = [rt["executable"], src]

            elif language == "Java":
                # Support custom public class name or default to Main
                match = re.search(r"public\s+class\s+([A-Za-z_][A-Za-z0-9_]*)", code)
                cls_name = match.group(1) if match else "Main"
                src = os.path.join(tmpdir, f"{cls_name}.java")
                with open(src, "w", encoding="utf-8") as f:
                    f.write(code)

                compile_proc = subprocess.run(
                    ["javac", src],
                    cwd=tmpdir,
                    capture_output=True,
                    text=True,
                    timeout=15,
                )
                if compile_proc.returncode != 0:
                    return {
                        "success": False,
                        "stdout": compile_proc.stdout,
                        "stderr": compile_proc.stderr or "Compilation failed.",
                        "exit_code": compile_proc.returncode,
                        "runtime_ms": 0.0,
                    }
                run_cmd = ["java", "-cp", tmpdir, cls_name]

            elif language == "C++":
                src = os.path.join(tmpdir, "solution.cpp")
                exe = os.path.join(tmpdir, "solution.exe" if os.name == "nt" else "solution")
                with open(src, "w", encoding="utf-8") as f:
                    f.write(code)
                compile_proc = subprocess.run(
                    [rt["executable"], src, "-O2", "-std=c++17", "-o", exe],
                    cwd=tmpdir,
                    capture_output=True,
                    text=True,
                    timeout=10,
                )
                if compile_proc.returncode != 0:
                    return {
                        "success": False,
                        "stdout": compile_proc.stdout,
                        "stderr": compile_proc.stderr or "C++ compilation failed.",
                        "exit_code": compile_proc.returncode,
                        "runtime_ms": 0.0,
                    }
                run_cmd = [exe]
            else:
                return {
                    "success": False,
                    "stdout": "",
                    "stderr": f"Unsupported language: {language}",
                    "exit_code": 1,
                    "runtime_ms": 0.0,
                }

            start = time.perf_counter()
            proc = subprocess.run(
                run_cmd,
                input=stdin_data,
                cwd=tmpdir,
                capture_output=True,
                text=True,
                timeout=timeout_sec,
            )
            elapsed = round((time.perf_counter() - start) * 1000, 2)

            return {
                "success": proc.returncode == 0,
                "stdout": proc.stdout,
                "stderr": proc.stderr,
                "exit_code": proc.returncode,
                "runtime_ms": elapsed,
            }

        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "stdout": "",
                "stderr": f"Time Limit Exceeded (>{timeout_sec}s). Check for infinite loops.",
                "exit_code": 124,
                "runtime_ms": float(timeout_sec * 1000),
            }
        except Exception as exc:
            return {
                "success": False,
                "stdout": "",
                "stderr": f"Execution Error: {exc}",
                "exit_code": 1,
                "runtime_ms": 0.0,
            }


def run_test_cases(language: str, code: str, problem: Dict[str, Any]) -> Dict[str, Any]:
    """Runs structured test cases for a coding or SQL problem."""
    test_cases = problem.get("test_cases", [])
    if not test_cases:
        res = execute_code(language, code)
        return {
            "supported": True,
            "passed": 1 if res["success"] else 0,
            "total": 1,
            "results": [
                {
                    "case": 1,
                    "passed": res["success"],
                    "input": "Standard Execution",
                    "expected": "Exit code 0",
                    "actual": res["stdout"].strip() or res["stderr"].strip(),
                    "runtime_ms": res["runtime_ms"],
                }
            ],
        }

    # SQL test evaluation
    if language == "SQL (SQLite)":
        res = execute_sql(code)
        if not res["success"]:
            return {
                "supported": True,
                "passed": 0,
                "total": len(test_cases),
                "results": [
                    {
                        "case": 1,
                        "passed": False,
                        "input": "SQL Query",
                        "expected": str(test_cases[0].get("expected")),
                        "actual": res["stderr"],
                        "runtime_ms": res["runtime_ms"],
                    }
                ],
            }
        expected_rows = test_cases[0].get("expected")
        actual_rows = res.get("rows", [])
        passed = actual_rows == expected_rows
        return {
            "supported": True,
            "passed": 1 if passed else 0,
            "total": 1,
            "results": [
                {
                    "case": 1,
                    "passed": passed,
                    "input": "Seeded Interview DB",
                    "expected": str(expected_rows),
                    "actual": str(actual_rows),
                    "runtime_ms": res["runtime_ms"],
                }
            ],
        }

    func_name = problem.get("function_name", "solve")
    results: List[Dict[str, Any]] = []
    passed_count = 0

    if language == "Python":
        harness_cases = json.dumps(test_cases)
        driver = (
            f"\n\n# --- Interview Sarthi Automated Test Harness ---\n"
            f"import json as __sarthi_json\n"
            f"import time as __sarthi_time\n"
            f"__cases = __sarthi_json.loads({harness_cases!r})\n"
            f"__results = []\n"
            f"for __idx, __tc in enumerate(__cases, 1):\n"
            f"    __t0 = __sarthi_time.perf_counter()\n"
            f"    try:\n"
            f"        __args = __tc['input']\n"
            f"        __out = {func_name}(*__args) if isinstance(__args, list) else {func_name}(__args)\n"
            f"        __ok = (__out == __tc['expected'])\n"
            f"        __results.append({{'case': __idx, 'passed': __ok, 'input': repr(__args), 'expected': repr(__tc['expected']), 'actual': repr(__out), 'runtime_ms': round((__sarthi_time.perf_counter()-__t0)*1000, 2)}})\n"
            f"    except Exception as __e:\n"
            f"        __results.append({{'case': __idx, 'passed': False, 'input': repr(__tc.get('input')), 'expected': repr(__tc.get('expected')), 'actual': f'Error: {{__e}}', 'runtime_ms': round((__sarthi_time.perf_counter()-__t0)*1000, 2)}})\n"
            f"print('__SARTHI_RESULTS__' + __sarthi_json.dumps(__results))\n"
        )
        exec_res = execute_code("Python", code + driver, timeout_sec=6)
        marker = "__SARTHI_RESULTS__"
        if marker in exec_res["stdout"]:
            json_part = exec_res["stdout"].split(marker)[-1].strip().splitlines()[0]
            results = json.loads(json_part)
            passed_count = sum(1 for r in results if r["passed"])
        else:
            results = [
                {
                    "case": 1,
                    "passed": False,
                    "input": "Test Suite",
                    "expected": "Clean execution",
                    "actual": exec_res["stderr"] or exec_res["stdout"] or "No test output",
                    "runtime_ms": exec_res["runtime_ms"],
                }
            ]
        return {
            "supported": True,
            "passed": passed_count,
            "total": len(test_cases),
            "results": results,
        }

    if language == "JavaScript (Node.js)":
        harness_cases = json.dumps(test_cases)
        driver = (
            f"\n\n// --- Interview Sarthi Automated Test Harness ---\n"
            f"const __cases = {harness_cases};\n"
            f"const __results = [];\n"
            f"for (let i = 0; i < __cases.length; i++) {{\n"
            f"  const tc = __cases[i];\n"
            f"  const t0 = performance.now();\n"
            f"  try {{\n"
            f"    const args = Array.isArray(tc.input) ? tc.input : [tc.input];\n"
            f"    const out = {func_name}(...args);\n"
            f"    const ok = JSON.stringify(out) === JSON.stringify(tc.expected);\n"
            f"    __results.push({{case: i+1, passed: ok, input: JSON.stringify(tc.input), expected: JSON.stringify(tc.expected), actual: JSON.stringify(out), runtime_ms: Number((performance.now()-t0).toFixed(2))}});\n"
            f"  }} catch (e) {{\n"
            f"    __results.push({{case: i+1, passed: false, input: JSON.stringify(tc.input), expected: JSON.stringify(tc.expected), actual: 'Error: ' + e.message, runtime_ms: Number((performance.now()-t0).toFixed(2))}});\n"
            f"  }}\n"
            f"}}\n"
            f"console.log('__SARTHI_RESULTS__' + JSON.stringify(__results));\n"
        )
        exec_res = execute_code("JavaScript (Node.js)", code + driver, timeout_sec=6)
        marker = "__SARTHI_RESULTS__"
        if marker in exec_res["stdout"]:
            json_part = exec_res["stdout"].split(marker)[-1].strip().splitlines()[0]
            results = json.loads(json_part)
            passed_count = sum(1 for r in results if r["passed"])
        else:
            results = [
                {
                    "case": 1,
                    "passed": False,
                    "input": "Test Suite",
                    "expected": "Clean execution",
                    "actual": exec_res["stderr"] or exec_res["stdout"] or "No test output",
                    "runtime_ms": exec_res["runtime_ms"],
                }
            ]
        return {
            "supported": True,
            "passed": passed_count,
            "total": len(test_cases),
            "results": results,
        }

    # For Java / C++: execute with stdin or direct run
    exec_res = execute_code(language, code, timeout_sec=6)
    return {
        "supported": False,
        "passed": 1 if exec_res["success"] else 0,
        "total": 1,
        "results": [
            {
                "case": 1,
                "passed": exec_res["success"],
                "input": "Compiled Main Execution",
                "expected": "Exit code 0 (Use Run Code + stdin or AI Code Review)",
                "actual": exec_res["stdout"].strip() or exec_res["stderr"].strip() or "Exited 0",
                "runtime_ms": exec_res["runtime_ms"],
            }
        ],
    }


def ai_review_code(
    api_key: Optional[str],
    problem_title: str,
    problem_desc: str,
    language: str,
    code: str,
    exec_summary: str = "",
    mode: str = "review",
) -> str:
    """Uses Groq Llama 3.3 to provide live hints, debugging, or MAANG-level code reviews."""
    if not api_key:
        return "⚠️ `GROQ_API_KEY` not configured. Live code execution works offline, and AI review activates once the API key is set."

    client = Groq(api_key=api_key)

    if mode == "hint":
        prompt = f"""
        You are Interview Sarthi, a helpful senior technical interviewer.
        The candidate is solving: **{problem_title}**
        Problem: {problem_desc}
        Language: {language}
        Current Code:
        ```{language}
        {code}
        ```
        Give 2 concise, progressive hints to guide them toward an optimal solution WITHOUT writing the full solution code.
        """
    elif mode == "debug":
        prompt = f"""
        You are Interview Sarthi, an expert debugging assistant.
        Problem: **{problem_title}**
        Language: {language}
        Candidate Code:
        ```{language}
        {code}
        ```
        Execution / Error Output:
        {exec_summary}

        Explain why the error or wrong output happened clearly and concisely, and show only the minimal fix needed.
        """
    else:
        prompt = f"""
        You are Interview Sarthi, a Principal Engineer conducting a live coding interview.
        Evaluate the candidate's solution strictly and constructively.

        Problem: **{problem_title}**
        Description: {problem_desc}
        Language: {language}
        Test / Execution Summary: {exec_summary}

        Candidate Code:
        ```{language}
        {code}
        ```

        Respond in clean Markdown with these exact sections:
        ### 🎯 Coding Score: [X/10]
        ### ⏱️ Time & Space Complexity
        State actual Time and Space complexity and whether it is optimal.
        ### ✅ Strengths & Correctness
        Highlight clean logic, readability, and edge cases handled.
        ### 🔧 Edge Cases & Optimizations
        Identify any bugs, missing edge cases (empty input, duplicates, overflow), or cleaner approaches.
        """

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "You are Interview Sarthi, an elite technical coding coach."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.3,
            max_tokens=900,
        )
        return response.choices[0].message.content
    except Exception as exc:
        return f"AI Code Copilot unavailable: {exc}"


def generate_coding_problem(
    api_key: Optional[str],
    topic: str = "Arrays & Hashing",
    difficulty: str = "Medium",
    role: str = "Software Engineer",
) -> Optional[Dict[str, Any]]:
    """Generates a structured coding challenge with Python/JS starter code and test cases via Groq."""
    if not api_key:
        return None

    client = Groq(api_key=api_key)
    prompt = f"""
    Create a crisp, interview-grade coding problem for a {role} candidate.
    Topic: {topic}
    Difficulty: {difficulty}

    Return ONLY valid JSON matching this exact schema (no markdown fences):
    {{
      "id": "ai_generated_problem",
      "title": "Short Problem Title",
      "difficulty": "{difficulty}",
      "category": "{topic}",
      "function_name": "solve",
      "description": "Clear problem statement with input/output expectations.",
      "examples": "Input: ...\\nOutput: ...\\nExplanation: ...",
      "constraints": "1 <= n <= 10^5",
      "starter_code": {{
        "Python": "def solve(nums):\\n    # Write your solution here\\n    pass\\n",
        "JavaScript (Node.js)": "function solve(nums) {{\\n  // Write your solution here\\n}}\\n",
        "Java": "public class Main {{\\n    public static void main(String[] args) {{\\n        System.out.println(\\"Ready\\");\\n    }}\\n}}\\n",
        "C++": "#include <iostream>\\nusing namespace std;\\nint main() {{\\n    return 0;\\n}}\\n"
      }},
      "test_cases": [
        {{"input": [[1, 2, 3]], "expected": 6}},
        {{"input": [[0]], "expected": 0}}
      ]
    }}
    Make sure `input` in `test_cases` is a JSON list of arguments matching the parameters of `solve(...)`, and `expected` is the exact return value.
    """
    try:
        resp = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": "Output only valid JSON."},
                {"role": "user", "content": prompt},
            ],
            temperature=0.5,
            max_tokens=1100,
        )
        raw = resp.choices[0].message.content.strip()
        raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw, flags=re.MULTILINE).strip()
        data = json.loads(raw)
        data["id"] = f"ai_{int(time.time())}"
        if "starter_code" in data and "Python" in data["starter_code"]:
            return data
        return None
    except Exception:
        return None
