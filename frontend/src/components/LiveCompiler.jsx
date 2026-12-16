import { useEffect, useState } from "react";
import { Play, FlaskConical, Lightbulb, Brain, RotateCcw, Bug, Database } from "lucide-react";
import { api } from "../api";

const ALL_LANGS = ["Python", "JavaScript (Node.js)", "Java", "C++", "SQL (SQLite)"];

function getDefaultStarter(problem, lang) {
  const starterMap = problem?.starter_code || {};
  if (starterMap[lang]) return starterMap[lang];
  const fn = problem?.function_name || "solve";
  if (lang === "Python") return `def ${fn}(*args):\n    # Write your solution here\n    pass\n`;
  if (lang === "JavaScript (Node.js)") return `function ${fn}(...args) {\n  // Write your solution here\n}\n`;
  if (lang === "Java")
    return 'public class Main {\n    public static void main(String[] args) {\n        System.out.println("Hello Interview Sarthi");\n    }\n}\n';
  if (lang === "C++")
    return '#include <iostream>\nusing namespace std;\nint main() {\n    cout << "Hello Interview Sarthi" << endl;\n    return 0;\n}\n';
  return "SELECT * FROM employees LIMIT 5;\n";
}

export default function LiveCompiler({
  problem,
  runtimes = {},
  sqlSchema = "",
  onSubmitSolution = null,
}) {
  const isSqlProblem = (problem?.category || "").startsWith("SQL");
  const [language, setLanguage] = useState(isSqlProblem ? "SQL (SQLite)" : "Python");
  const [code, setCode] = useState("");
  const [stdinData, setStdinData] = useState("");
  const [execResult, setExecResult] = useState(null);
  const [testResult, setTestResult] = useState(null);
  const [aiFeedback, setAiFeedback] = useState("");
  const [busy, setBusy] = useState("");

  useEffect(() => {
    const nextLang = (problem?.category || "").startsWith("SQL") ? "SQL (SQLite)" : language;
    if ((problem?.category || "").startsWith("SQL") && language !== "SQL (SQLite)") {
      setLanguage("SQL (SQLite)");
    }
    setCode(getDefaultStarter(problem, nextLang));
    setExecResult(null);
    setTestResult(null);
    setAiFeedback("");
  }, [problem?.id]);

  const handleLangChange = (nextLang) => {
    setLanguage(nextLang);
    setCode(getDefaultStarter(problem, nextLang));
    setExecResult(null);
    setTestResult(null);
  };

  const handleReset = () => {
    setCode(getDefaultStarter(problem, language));
    setExecResult(null);
    setTestResult(null);
    setAiFeedback("");
  };

  const handleKeyDown = (e) => {
    if (e.key === "Tab") {
      e.preventDefault();
      const { selectionStart, selectionEnd } = e.target;
      const updated = code.substring(0, selectionStart) + "    " + code.substring(selectionEnd);
      setCode(updated);
      requestAnimationFrame(() => {
        e.target.selectionStart = e.target.selectionEnd = selectionStart + 4;
      });
    }
  };

  const handleRun = async () => {
    setBusy("run");
    setTestResult(null);
    try {
      const res = await api.runCode({ language, code, stdin_data: stdinData });
      setExecResult(res);
    } catch (err) {
      setExecResult({ success: false, stdout: "", stderr: err.message, runtime_ms: 0 });
    } finally {
      setBusy("");
    }
  };

  const handleTests = async () => {
    setBusy("test");
    try {
      const res = await api.runTests({ language, code, problem });
      setTestResult(res);
      return res;
    } catch (err) {
      setExecResult({ success: false, stdout: "", stderr: err.message, runtime_ms: 0 });
      return null;
    } finally {
      setBusy("");
    }
  };

  const handleCopilot = async (mode) => {
    setBusy(mode);
    try {
      let summary = "";
      if (mode === "debug" && execResult?.stderr) {
        summary = execResult.stderr;
      } else if (testResult) {
        summary = `Passed ${testResult.passed}/${testResult.total} test cases.`;
      } else if (execResult) {
        summary = `Exit ${execResult.exit_code}. Output: ${(execResult.stdout || "").slice(0, 250)}`;
      }
      const res = await api.aiCopilot({
        problem_title: problem?.title || "Coding Challenge",
        problem_desc: problem?.description || "",
        language,
        code,
        exec_summary: summary,
        mode,
      });
      setAiFeedback(res.markdown);
    } catch (err) {
      setAiFeedback(`AI Copilot error: ${err.message}`);
    } finally {
      setBusy("");
    }
  };

  const handleInterviewSubmit = async () => {
    setBusy("submit");
    try {
      const tests = testResult || (await api.runTests({ language, code, problem }));
      const passed = tests?.passed || 0;
      const total = Math.max(1, tests?.total || 1);
      const summary = `Passed ${passed}/${total} automated test cases in ${language}.`;
      const aiRes = await api.aiCopilot({
        problem_title: problem?.title || "Coding Challenge",
        problem_desc: problem?.description || "",
        language,
        code,
        exec_summary: summary,
        mode: "review",
      });
      onSubmitSolution({
        code,
        language,
        testResult: tests,
        summary,
        aiEval: aiRes.markdown,
        techScore: aiRes.score,
        passRate: passed / total,
      });
    } catch (err) {
      setAiFeedback(`Submission error: ${err.message}`);
    } finally {
      setBusy("");
    }
  };

  const rtInfo = runtimes[language];
  const diffColor =
    problem?.difficulty === "Easy" ? "#10B981" : problem?.difficulty === "Hard" ? "#EF4444" : "#F59E0B";

  return (
    <div className="grid-ide">
      <div style={{ display: "flex", flexDirection: "column", gap: 14 }}>
        <div className="glass-card" style={{ borderTop: "3px solid #00E5FF" }}>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 8 }}>
            <span className="mono" style={{ fontSize: "0.78rem", color: diffColor, fontWeight: 700 }}>
              ● {(problem?.difficulty || "Medium").toUpperCase()} &nbsp;|&nbsp; {problem?.category || "DSA"}
            </span>
          </div>
          <h3 style={{ fontSize: "1.3rem", marginBottom: 10 }}>{problem?.title}</h3>
          <p style={{ color: "#CBD5E1", fontSize: "0.94rem", lineHeight: 1.65, margin: 0 }}>
            {problem?.description}
          </p>
        </div>

        {problem?.examples && (
          <div className="glass-card">
            <div className="mono" style={{ fontSize: "0.78rem", color: "#38BDF8", marginBottom: 6 }}>
              EXAMPLES & CONSTRAINTS
            </div>
            <pre className="console-out" style={{ margin: 0 }}>{problem.examples}</pre>
            {problem.constraints && (
              <div style={{ marginTop: 8, fontSize: "0.8rem", color: "#94A3B8" }}>
                Constraints: <code>{problem.constraints}</code>
              </div>
            )}
          </div>
        )}

        {Array.isArray(problem?.test_cases) && problem.test_cases.length > 0 && (
          <div className="glass-card">
            <div className="mono" style={{ fontSize: "0.78rem", color: "#38BDF8", marginBottom: 6 }}>
              TEST CASES ({problem.test_cases.length})
            </div>
            {problem.test_cases.map((tc, i) => (
              <div key={i} style={{ fontSize: "0.82rem", color: "#CBD5E1", marginBottom: 4 }}>
                <b>Case {i + 1}:</b> <code>{JSON.stringify(tc.input)}</code> → <code>{JSON.stringify(tc.expected)}</code>
              </div>
            ))}
          </div>
        )}

        {(isSqlProblem || language === "SQL (SQLite)") && (
          <div className="glass-card">
            <div className="mono" style={{ fontSize: "0.78rem", color: "#F59E0B", marginBottom: 6, display: "flex", alignItems: "center", gap: 6 }}>
              <Database size={14} /> INTERVIEW SQLITE TABLES
            </div>
            <div style={{ fontSize: "0.82rem", color: "#CBD5E1", lineHeight: 1.6 }}>
              <div><code>departments(dept_id, dept_name, location)</code></div>
              <div><code>employees(emp_id, name, dept_id, role, salary, hire_year)</code></div>
              <div><code>orders(order_id, customer_name, emp_id, amount, status, order_date)</code></div>
            </div>
          </div>
        )}
      </div>

      <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
        <div style={{ display: "flex", gap: 10, alignItems: "center", flexWrap: "wrap" }}>
          <select
            className="select"
            style={{ flex: "1 1 200px" }}
            value={language}
            onChange={(e) => handleLangChange(e.target.value)}
          >
            {ALL_LANGS.map((l) => (
              <option key={l} value={l}>{l}</option>
            ))}
          </select>
          <span className="chip" style={{ color: rtInfo?.available !== false ? "#10B981" : "#F59E0B" }}>
            {rtInfo?.available !== false ? `⚡ ${rtInfo?.version || "Ready"} Online` : "⚠️ Local Compiler Unavailable"}
          </span>
          <button type="button" className="btn" onClick={handleReset}>
            <RotateCcw size={14} /> Reset
          </button>
        </div>

        <textarea
          className="ide-textarea"
          value={code}
          onChange={(e) => setCode(e.target.value)}
          onKeyDown={handleKeyDown}
          spellCheck={false}
        />

        {language !== "SQL (SQLite)" && (
          <div>
            <label style={{ fontSize: "0.76rem", color: "#94A3B8" }}>Custom Standard Input (stdin)</label>
            <textarea
              className="textarea mono"
              rows={2}
              value={stdinData}
              onChange={(e) => setStdinData(e.target.value)}
              placeholder="Optional stdin lines..."
            />
          </div>
        )}

        <div style={{ display: "grid", gridTemplateColumns: "repeat(4, minmax(0, 1fr))", gap: 8 }}>
          <button type="button" className="btn btn-primary" disabled={!!busy} onClick={handleRun}>
            <Play size={14} /> {busy === "run" ? "Running..." : "Run Code"}
          </button>
          <button type="button" className="btn" disabled={!!busy} onClick={handleTests}>
            <FlaskConical size={14} /> {busy === "test" ? "Testing..." : "Run Tests"}
          </button>
          <button type="button" className="btn" disabled={!!busy} onClick={() => handleCopilot("hint")}>
            <Lightbulb size={14} color="#F59E0B" /> {busy === "hint" ? "Thinking..." : "AI Hint"}
          </button>
          <button type="button" className="btn" disabled={!!busy} onClick={() => handleCopilot("review")}>
            <Brain size={14} color="#00E5FF" /> {busy === "review" ? "Auditing..." : "AI Review"}
          </button>
        </div>

        {onSubmitSolution && (
          <button type="button" className="btn btn-amber" disabled={!!busy} onClick={handleInterviewSubmit}>
            {busy === "submit" ? "Evaluating Solution..." : "✅ Submit Solution & Continue Interview"}
          </button>
        )}

        {execResult && (
          <div className="glass-card">
            <div style={{ display: "flex", justifyContent: "space-between", marginBottom: 8, fontSize: "0.85rem" }}>
              <span>{execResult.success ? "✅ Execution Succeeded" : "❌ Execution Error"}</span>
              <span className="mono" style={{ color: "#38BDF8" }}>⏱️ {execResult.runtime_ms} ms</span>
            </div>

            {execResult.columns && execResult.columns.length > 0 ? (
              <table className="data-table">
                <thead>
                  <tr>
                    {execResult.columns.map((c) => <th key={c}>{c}</th>)}
                  </tr>
                </thead>
                <tbody>
                  {(execResult.rows || []).map((row, rIdx) => (
                    <tr key={rIdx}>
                      {row.map((cell, cIdx) => <td key={cIdx}>{String(cell)}</td>)}
                    </tr>
                  ))}
                </tbody>
              </table>
            ) : (
              execResult.stdout && <pre className="console-out">{execResult.stdout}</pre>
            )}

            {execResult.stderr && (
              <div style={{ marginTop: 8 }}>
                <pre className="console-out console-err">{execResult.stderr}</pre>
                <button
                  type="button"
                  className="btn"
                  style={{ marginTop: 8 }}
                  disabled={!!busy}
                  onClick={() => handleCopilot("debug")}
                >
                  <Bug size={14} color="#EF4444" /> Explain & Debug Error
                </button>
              </div>
            )}
          </div>
        )}

        {testResult && (
          <div className="glass-card">
            <div className={testResult.passed === testResult.total ? "alert-ok" : "alert-err"} style={{ marginBottom: 10 }}>
              🧪 Automated Test Suite: Passed <b>{testResult.passed}/{testResult.total}</b>
            </div>
            <table className="data-table">
              <thead>
                <tr>
                  <th>Case</th>
                  <th>Status</th>
                  <th>Input</th>
                  <th>Expected</th>
                  <th>Actual</th>
                  <th>Time</th>
                </tr>
              </thead>
              <tbody>
                {(testResult.results || []).map((r) => (
                  <tr key={r.case}>
                    <td>#{r.case}</td>
                    <td>{r.passed ? "✅ PASS" : "❌ FAIL"}</td>
                    <td className="mono">{r.input}</td>
                    <td className="mono">{r.expected}</td>
                    <td className="mono">{r.actual}</td>
                    <td>{r.runtime_ms}ms</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        {aiFeedback && (
          <div className="glass-card">
            <div className="mono" style={{ fontSize: "0.78rem", color: "#00E5FF", marginBottom: 8 }}>
              🤖 INTERVIEW SARTHI COPILOT
            </div>
            <pre style={{ whiteSpace: "pre-wrap", fontFamily: "Inter, sans-serif", margin: 0, lineHeight: 1.65, color: "#E2E8F0" }}>
              {aiFeedback}
            </pre>
          </div>
        )}
      </div>
    </div>
  );
}
