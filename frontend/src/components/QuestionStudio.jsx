import { useEffect, useState } from "react";
import { Shuffle, Plus, Trash2, CheckCircle2, Search, Code2 } from "lucide-react";
import { api } from "../api";

export default function QuestionStudio({ queuedQuestions, onToggleQueue, onBankUpdated }) {
  const [bank, setBank] = useState({ verbal: {}, coding: [], stats: {} });
  const [tab, setTab] = useState("random");

  // Random drill state
  const [scope, setScope] = useState("All 500+ Mix");
  const [drillCat, setDrillCat] = useState("");
  const [drillCount, setDrillCount] = useState(5);
  const [drawn, setDrawn] = useState([]);

  // Browse / add verbal state
  const [browseRole, setBrowseRole] = useState("");
  const [searchKw, setSearchKw] = useState("");
  const [roleMode, setRoleMode] = useState("existing");
  const [newRole, setNewRole] = useState("");
  const [newPrompt, setNewPrompt] = useState("");
  const [msg, setMsg] = useState("");

  // Add custom coding state
  const [cTitle, setCTitle] = useState("");
  const [cDiff, setCDiff] = useState("Medium");
  const [cCat, setCCat] = useState("DSA: Custom");
  const [cFn, setCFn] = useState("solve");
  const [cDesc, setCDesc] = useState("");
  const [cPy, setCPy] = useState("def solve(s):\n    # Write your code here\n    pass\n");
  const [cTests, setCTests] = useState('[{"input": ["racecar"], "expected": true}, {"input": ["hello"], "expected": false}]');

  const loadBank = async () => {
    const data = await api.getQuestionBank();
    setBank(data);
    const cats = Object.keys(data.verbal || {}).sort();
    if (cats.length && !browseRole) setBrowseRole(cats[0]);
    if (cats.length && !drillCat) setDrillCat(cats[0]);
    if (onBankUpdated) onBankUpdated(data.stats);
  };

  const drawRandom = async () => {
    const res = await api.drawRandomQuestions({ scope, category: drillCat, count: Number(drillCount) });
    setDrawn(res.questions || []);
  };

  useEffect(() => {
    loadBank();
    api.drawRandomQuestions({ scope: "All 500+ Mix", count: 5 }).then((r) => setDrawn(r.questions || []));
  }, []);

  const handleAddVerbal = async (e) => {
    e.preventDefault();
    const target = roleMode === "existing" ? browseRole : newRole;
    if (!target.trim() || !newPrompt.trim()) return;
    await api.addCustomQuestion({ role: target.trim(), question_text: newPrompt.trim() });
    if (!queuedQuestions.includes(newPrompt.trim())) {
      onToggleQueue(newPrompt.trim());
    }
    setNewPrompt("");
    setMsg("Question saved & queued!");
    await loadBank();
  };

  const handleDeleteVerbal = async (role, qText) => {
    await api.deleteCustomQuestion(role, qText);
    await loadBank();
  };

  const handleAddCoding = async (e) => {
    e.preventDefault();
    setMsg("");
    try {
      const parsed = cTests.trim() ? JSON.parse(cTests) : [];
      await api.addCustomCoding({
        title: cTitle,
        difficulty: cDiff,
        category: cCat,
        function_name: cFn,
        description: cDesc,
        starter_python: cPy,
        test_cases: parsed,
      });
      setCTitle("");
      setCDesc("");
      setMsg("Custom coding challenge saved!");
      await loadBank();
    } catch (err) {
      setMsg(`Error: ${err.message}`);
    }
  };

  const categories = Object.keys(bank.verbal || {}).sort();
  const visibleQuestions = (bank.verbal?.[browseRole] || []).filter((q) =>
    searchKw.trim() ? q.toLowerCase().includes(searchKw.toLowerCase()) : true
  );

  return (
    <div>
      <div className="hero-hud">
        <div className="status-pill">
          <span className="pulse-dot" />
          {bank.stats?.total_questions || 645}+ Question Engine & Custom Builder
        </div>
        <h1 className="hero-title">📚 Interview Sarthi — Question Studio</h1>
        <p className="hero-sub">
          Drill random questions from {bank.stats?.dsa_count || 235}+ DSA & {bank.stats?.domain_count || 410}+ Domain questions, or author custom prompts & coding challenges.
        </p>
      </div>

      <div className="metric-grid">
        <div className="metric-card">
          <div className="metric-label">Total Questions</div>
          <div className="metric-val">{bank.stats?.total_questions || 645}+</div>
          <div className="metric-sub">{categories.length} Categories</div>
        </div>
        <div className="metric-card">
          <div className="metric-label">DSA Bank</div>
          <div className="metric-val">{bank.stats?.dsa_count || 235}+</div>
          <div className="metric-sub">Trees, Graphs, DP, Arrays</div>
        </div>
        <div className="metric-card">
          <div className="metric-label">Domain Bank</div>
          <div className="metric-val">{bank.stats?.domain_count || 410}+</div>
          <div className="metric-sub">Full Stack, AI, Cloud, SQL</div>
        </div>
        <div className="metric-card">
          <div className="metric-label">Live Coding IDE</div>
          <div className="metric-val">{bank.stats?.coding_count || 20}+</div>
          <div className="metric-sub">Automated Test Suites</div>
        </div>
      </div>

      <div style={{ display: "flex", gap: 10, marginBottom: 18, flexWrap: "wrap" }}>
        <button className={`btn ${tab === "random" ? "btn-primary" : ""}`} onClick={() => setTab("random")}>
          <Shuffle size={15} /> Random 500+ Drill
        </button>
        <button className={`btn ${tab === "verbal" ? "btn-primary" : ""}`} onClick={() => setTab("verbal")}>
          <Plus size={15} /> Browse & Add Questions
        </button>
        <button className={`btn ${tab === "coding" ? "btn-primary" : ""}`} onClick={() => setTab("coding")}>
          <Code2 size={15} /> Custom Coding Challenges
        </button>
      </div>

      {msg && <div className="alert-ok" style={{ marginBottom: 14 }}>{msg}</div>}

      {tab === "random" && (
        <div className="glass-card">
          <div style={{ display: "grid", gridTemplateColumns: "1.3fr 1.6fr 0.7fr 1fr", gap: 10, marginBottom: 16 }}>
            <select className="select" value={scope} onChange={(e) => setScope(e.target.value)}>
              <option>All 500+ Mix</option>
              <option>DSA Only</option>
              <option>Domain Only</option>
              <option>Specific Category</option>
            </select>
            <select className="select" value={drillCat} disabled={scope !== "Specific Category"} onChange={(e) => setDrillCat(e.target.value)}>
              {categories.map((c) => <option key={c} value={c}>{c}</option>)}
            </select>
            <select className="select" value={drillCount} onChange={(e) => setDrillCount(Number(e.target.value))}>
              {[1, 3, 5, 10].map((n) => <option key={n} value={n}>{n} Qs</option>)}
            </select>
            <button className="btn btn-primary" onClick={drawRandom}>
              <Shuffle size={15} /> Draw Random
            </button>
          </div>

          <div style={{ display: "flex", flexDirection: "column", gap: 10 }}>
            {drawn.map((q, i) => {
              const queued = queuedQuestions.includes(q);
              return (
                <div key={i} className="glass-card" style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 14, padding: "14px 16px" }}>
                  <div><b>Q{i + 1}.</b> {q}</div>
                  <button className={`btn ${queued ? "btn-amber" : ""}`} onClick={() => onToggleQueue(q)}>
                    {queued ? <><CheckCircle2 size={14} /> Queued</> : "➕ Queue"}
                  </button>
                </div>
              );
            })}
          </div>
        </div>
      )}

      {tab === "verbal" && (
        <div className="grid-2">
          <form className="glass-card" onSubmit={handleAddVerbal} style={{ display: "flex", flexDirection: "column", gap: 12 }}>
            <h3>➕ Add Custom Question</h3>
            <div style={{ display: "flex", gap: 8 }}>
              <button type="button" className={`btn ${roleMode === "existing" ? "btn-primary" : ""}`} onClick={() => setRoleMode("existing")}>
                Existing Category
              </button>
              <button type="button" className={`btn ${roleMode === "new" ? "btn-primary" : ""}`} onClick={() => setRoleMode("new")}>
                New Category
              </button>
            </div>
            {roleMode === "existing" ? (
              <select className="select" value={browseRole} onChange={(e) => setBrowseRole(e.target.value)}>
                {categories.map((c) => <option key={c} value={c}>{c}</option>)}
              </select>
            ) : (
              <input className="input" value={newRole} onChange={(e) => setNewRole(e.target.value)} placeholder="e.g. Rust Systems Engineer" required />
            )}
            <textarea
              className="textarea"
              rows={4}
              value={newPrompt}
              onChange={(e) => setNewPrompt(e.target.value)}
              placeholder="Write your custom interview question..."
              required
            />
            <button className="btn btn-primary" type="submit">💾 Save & Queue Question</button>
          </form>

          <div className="glass-card">
            <h3>🗂️ Browse Bank</h3>
            <div style={{ display: "flex", gap: 8, margin: "12px 0" }}>
              <select className="select" value={browseRole} onChange={(e) => setBrowseRole(e.target.value)}>
                {categories.map((c) => <option key={c} value={c}>{c}</option>)}
              </select>
              <div style={{ position: "relative", flex: 1 }}>
                <input className="input" value={searchKw} onChange={(e) => setSearchKw(e.target.value)} placeholder="Search..." />
              </div>
            </div>
            <div style={{ maxHeight: 380, overflowY: "auto", display: "flex", flexDirection: "column", gap: 8 }}>
              {visibleQuestions.map((q, idx) => {
                const queued = queuedQuestions.includes(q);
                return (
                  <div key={idx} style={{ display: "flex", justifyContent: "space-between", alignItems: "center", gap: 8, padding: "8px 10px", background: "rgba(6,10,23,0.6)", borderRadius: 10 }}>
                    <span style={{ fontSize: "0.86rem" }}><b>{idx + 1}.</b> {q}</span>
                    <div style={{ display: "flex", gap: 6, flexShrink: 0 }}>
                      <button type="button" className="btn" style={{ padding: "5px 9px", fontSize: "0.76rem" }} onClick={() => onToggleQueue(q)}>
                        {queued ? "✅" : "➕"}
                      </button>
                      <button type="button" className="btn" style={{ padding: "5px 9px", fontSize: "0.76rem" }} onClick={() => handleDeleteVerbal(browseRole, q)}>
                        <Trash2 size={13} color="#EF4444" />
                      </button>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        </div>
      )}

      {tab === "coding" && (
        <div className="grid-2">
          <form className="glass-card" onSubmit={handleAddCoding} style={{ display: "flex", flexDirection: "column", gap: 10 }}>
            <h3>➕ Add Custom Coding Challenge</h3>
            <input className="input" value={cTitle} onChange={(e) => setCTitle(e.target.value)} placeholder="Problem Title (e.g. Palindrome Check)" required />
            <div className="grid-2">
              <select className="select" value={cDiff} onChange={(e) => setCDiff(e.target.value)}>
                <option>Easy</option>
                <option>Medium</option>
                <option>Hard</option>
              </select>
              <input className="input" value={cCat} onChange={(e) => setCCat(e.target.value)} placeholder="Category" />
            </div>
            <input className="input mono" value={cFn} onChange={(e) => setCFn(e.target.value)} placeholder="Function name (e.g. solve)" />
            <textarea className="textarea" rows={3} value={cDesc} onChange={(e) => setCDesc(e.target.value)} placeholder="Problem statement..." required />
            <textarea className="textarea mono" rows={4} value={cPy} onChange={(e) => setCPy(e.target.value)} />
            <textarea className="textarea mono" rows={3} value={cTests} onChange={(e) => setCTests(e.target.value)} />
            <button className="btn btn-primary" type="submit">💾 Save Coding Challenge</button>
          </form>

          <div className="glass-card" style={{ maxHeight: 540, overflowY: "auto" }}>
            <h3>📦 Coding & SQL Problems ({(bank.coding || []).length})</h3>
            <div style={{ display: "flex", flexDirection: "column", gap: 10, marginTop: 12 }}>
              {(bank.coding || []).map((cp) => (
                <div key={cp.id} style={{ padding: 12, background: "rgba(6,10,23,0.65)", borderRadius: 10, border: "1px solid rgba(148,163,184,0.16)" }}>
                  <div style={{ fontWeight: 700 }}>{cp.title} <span className="chip" style={{ marginLeft: 6 }}>{cp.difficulty}</span></div>
                  <div style={{ fontSize: "0.84rem", color: "#94A3B8", marginTop: 4 }}>{cp.description}</div>
                </div>
              ))}
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
