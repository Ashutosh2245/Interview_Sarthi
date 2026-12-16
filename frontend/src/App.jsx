import { useEffect, useState } from "react";
import { Target, Code2, BookOpen, BarChart3, LogOut, Sparkles, KeyRound } from "lucide-react";
import { api } from "./api";
import CyberBackground from "./components/CyberBackground";
import AuthPortal from "./components/AuthPortal";
import InterviewArena from "./components/InterviewArena";
import LiveCompiler from "./components/LiveCompiler";
import QuestionStudio from "./components/QuestionStudio";
import AnalyticsHistory from "./components/AnalyticsHistory";

export default function App() {
  const [user, setUser] = useState(() => {
    try {
      const saved = localStorage.getItem("sarthi_user");
      return saved ? JSON.parse(saved) : null;
    } catch {
      return null;
    }
  });
  const [nav, setNav] = useState("interview");
  const [bgMode, setBgMode] = useState("neural");
  const [health, setHealth] = useState({ stats: {}, runtimes: {}, sql_schema: "" });
  const [codingProblems, setCodingProblems] = useState([]);
  const [diffFilter, setDiffFilter] = useState("All");
  const [selectedProbId, setSelectedProbId] = useState("two_sum");
  const [aiTopic, setAiTopic] = useState("Arrays & Hashing");
  const [genBusy, setGenBusy] = useState(false);
  const [queuedQuestions, setQueuedQuestions] = useState([]);
  const [apiKeyInput, setApiKeyInput] = useState(() => localStorage.getItem("sarthi_groq_key") || "");

  useEffect(() => {
    api.health().then(setHealth).catch(() => {});
    api.getQuestionBank().then((b) => setCodingProblems(b.coding || [])).catch(() => {});
  }, []);

  const handleAuth = (u) => {
    setUser(u);
    localStorage.setItem("sarthi_user", JSON.stringify(u));
  };

  const handleLogout = () => {
    setUser(null);
    localStorage.removeItem("sarthi_user");
  };

  const toggleQueue = (q) => {
    setQueuedQuestions((prev) => (prev.includes(q) ? prev.filter((x) => x !== q) : [...prev, q]));
  };

  const handleSaveApiKey = () => {
    if (apiKeyInput.trim()) localStorage.setItem("sarthi_groq_key", apiKeyInput.trim());
    else localStorage.removeItem("sarthi_groq_key");
  };

  const handleGenerateAiProblem = async () => {
    setGenBusy(true);
    try {
      const res = await api.generateAiProblem({
        topic: aiTopic,
        difficulty: diffFilter === "All" ? "Medium" : diffFilter,
        role: user?.target_role || "Software Engineer",
      });
      if (res.problem) {
        setCodingProblems((prev) => [res.problem, ...prev]);
        setSelectedProbId(res.problem.id);
      }
    } catch (err) {
      alert(err.message);
    } finally {
      setGenBusy(false);
    }
  };

  const filteredCoding = codingProblems.filter((p) => diffFilter === "All" || p.difficulty === diffFilter);
  const activeCodingProblem =
    filteredCoding.find((p) => p.id === selectedProbId) || filteredCoding[0] || codingProblems[0];

  const initials = (user?.full_name || "IS")
    .split(" ")
    .map((w) => w[0]?.toUpperCase())
    .slice(0, 2)
    .join("");

  return (
    <>
      <CyberBackground mode={bgMode} />

      {!user ? (
        <AuthPortal stats={health.stats} onAuthenticated={handleAuth} />
      ) : (
        <div className="app-shell">
          <aside className="sidebar">
            <div style={{ textAlign: "center", paddingBottom: 6 }}>
              <div className="orbit-emblem" style={{ width: 50, height: 50, fontSize: "1.4rem" }}>🎯</div>
              <h2 style={{ marginTop: 8, fontSize: "1.25rem", color: "#F8FAFC" }}>Interview Sarthi</h2>
              <div className="mono" style={{ fontSize: "0.7rem", color: "#00E5FF" }}>REACT 19 + FASTAPI HUD</div>
            </div>

            <div className="glass-card" style={{ padding: "12px 14px" }}>
              <div style={{ display: "flex", alignItems: "center", gap: 10 }}>
                {user.avatar_url ? (
                  <img
                    src={user.avatar_url}
                    alt={user.full_name}
                    style={{
                      width: 40,
                      height: 40,
                      borderRadius: "50%",
                      border: "2px solid #00E5FF",
                      objectFit: "cover",
                    }}
                  />
                ) : (
                  <div
                    style={{
                      width: 40,
                      height: 40,
                      borderRadius: "50%",
                      background: "linear-gradient(135deg, #00E5FF, #6366F1)",
                      color: "#050814",
                      display: "flex",
                      alignItems: "center",
                      justifyContent: "center",
                      fontWeight: 800,
                    }}
                  >
                    {initials}
                  </div>
                )}
                <div style={{ overflow: "hidden" }}>
                  <div style={{ fontWeight: 700, fontSize: "0.92rem", whiteSpace: "nowrap", overflow: "hidden", textOverflow: "ellipsis" }}>
                    {user.full_name}
                  </div>
                  <div className="mono" style={{ fontSize: "0.74rem", color: "#38BDF8" }}>@{user.username}</div>
                </div>
              </div>
              <div style={{ fontSize: "0.75rem", color: "#94A3B8", marginTop: 8 }}>🎯 {user.target_role}</div>
            </div>

            <nav style={{ display: "flex", flexDirection: "column", gap: 6 }}>
              <button className={`btn nav-btn ${nav === "interview" ? "active" : ""}`} onClick={() => setNav("interview")}>
                <Target size={16} /> Guided Interview
              </button>
              <button className={`btn nav-btn ${nav === "compiler" ? "active" : ""}`} onClick={() => setNav("compiler")}>
                <Code2 size={16} /> Live Coding Studio
              </button>
              <button className={`btn nav-btn ${nav === "questions" ? "active" : ""}`} onClick={() => setNav("questions")}>
                <BookOpen size={16} /> Question Studio ({health.stats?.total_questions || 645}+)
              </button>
              <button className={`btn nav-btn ${nav === "analytics" ? "active" : ""}`} onClick={() => setNav("analytics")}>
                <BarChart3 size={16} /> My Analytics & History
              </button>
            </nav>

            <div className="glass-card" style={{ padding: 12 }}>
              <div className="mono" style={{ fontSize: "0.7rem", color: "#94A3B8", marginBottom: 6 }}>
                ⚛️ REACT CANVAS BG MODE
              </div>
              <div style={{ display: "grid", gridTemplateColumns: "1fr", gap: 6 }}>
                {[
                  ["neural", "⚡ Neural Mesh"],
                  ["matrix", "🟩 Matrix Stream"],
                  ["aurora", "🌌 Quantum Wave"],
                ].map(([mId, mLabel]) => (
                  <button
                    key={mId}
                    className={`btn ${bgMode === mId ? "btn-primary" : ""}`}
                    style={{ padding: "6px 10px", fontSize: "0.78rem" }}
                    onClick={() => setBgMode(mId)}
                  >
                    {mLabel}
                  </button>
                ))}
              </div>
            </div>

            <div className="glass-card" style={{ padding: 12 }}>
              <div className="mono" style={{ fontSize: "0.7rem", color: "#94A3B8", marginBottom: 6, display: "flex", alignItems: "center", gap: 6 }}>
                <KeyRound size={12} /> GROQ API KEY (OPTIONAL)
              </div>
              <input
                className="input"
                type="password"
                value={apiKeyInput}
                onChange={(e) => setApiKeyInput(e.target.value)}
                onBlur={handleSaveApiKey}
                placeholder="gsk_... (saved locally)"
                style={{ fontSize: "0.78rem", padding: "7px 9px" }}
              />
            </div>

            {queuedQuestions.length > 0 && (
              <div className="alert-ok" style={{ fontSize: "0.8rem" }}>
                📌 <b>{queuedQuestions.length}</b> custom question(s) queued
              </div>
            )}

            <button className="btn" onClick={handleLogout} style={{ marginTop: "auto" }}>
              <LogOut size={15} /> Sign Out
            </button>
          </aside>

          <main className="main-stage">
            {nav === "interview" && (
              <InterviewArena
                user={user}
                stats={health.stats}
                runtimes={health.runtimes}
                sqlSchema={health.sql_schema}
                queuedQuestions={queuedQuestions}
                onAddQueue={(q) => setQueuedQuestions((prev) => [...prev, q])}
              />
            )}

            {nav === "compiler" && (
              <div>
                <div className="hero-hud">
                  <div className="status-pill"><span className="pulse-dot" /> Real-Time Multi-Language IDE</div>
                  <h1 className="hero-title">💻 Interview Sarthi — Live Coding Studio</h1>
                  <p className="hero-sub">
                    Compile, test, and benchmark Python, JavaScript, Java, C++, and SQL in real time with Sarthi AI Complexity Coaching.
                  </p>
                </div>

                <div className="glass-card" style={{ marginBottom: 18 }}>
                  <div style={{ display: "grid", gridTemplateColumns: "0.9fr 1.6fr 1.2fr 1fr", gap: 10 }}>
                    <select className="select" value={diffFilter} onChange={(e) => setDiffFilter(e.target.value)}>
                      <option value="All">All Difficulties</option>
                      <option value="Easy">Easy</option>
                      <option value="Medium">Medium</option>
                      <option value="Hard">Hard</option>
                    </select>
                    <select
                      className="select"
                      value={activeCodingProblem?.id || ""}
                      onChange={(e) => setSelectedProbId(e.target.value)}
                    >
                      {filteredCoding.map((p) => (
                        <option key={p.id} value={p.id}>{p.title} ({p.difficulty})</option>
                      ))}
                    </select>
                    <select className="select" value={aiTopic} onChange={(e) => setAiTopic(e.target.value)}>
                      <option>Arrays & Hashing</option>
                      <option>Strings & Sliding Window</option>
                      <option>Trees & Graphs</option>
                      <option>Dynamic Programming</option>
                      <option>Binary Search</option>
                    </select>
                    <button className="btn btn-primary" disabled={genBusy} onClick={handleGenerateAiProblem}>
                      <Sparkles size={15} /> {genBusy ? "Generating..." : "AI New Problem"}
                    </button>
                  </div>
                </div>

                {activeCodingProblem && (
                  <LiveCompiler
                    problem={activeCodingProblem}
                    runtimes={health.runtimes}
                    sqlSchema={health.sql_schema}
                  />
                )}
              </div>
            )}

            {nav === "questions" && (
              <QuestionStudio
                queuedQuestions={queuedQuestions}
                onToggleQueue={toggleQueue}
                onBankUpdated={(newStats) => setHealth((h) => ({ ...h, stats: newStats }))}
              />
            )}

            {nav === "analytics" && <AnalyticsHistory user={user} />}
          </main>
        </div>
      )}
    </>
  );
}
