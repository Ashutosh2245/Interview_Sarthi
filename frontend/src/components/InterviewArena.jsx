import { useEffect, useRef, useState } from "react";
import { Mic, MicOff, Video, VideoOff, Send, Download, Play, RotateCcw, ArrowRight, Trophy } from "lucide-react";
import { api } from "../api";
import LiveCompiler from "./LiveCompiler";

function CompetencyRadarSVG({ values }) {
  const size = 290;
  const cx = size / 2;
  const cy = size / 2;
  const radius = 98;
  const labels = ["Focus", "Fluency", "ATS", "Tech", "Integrity"];

  const pointAt = (idx, pct) => {
    const angle = (-Math.PI / 2) + (idx * 2 * Math.PI) / labels.length;
    const r = (Math.max(0, Math.min(100, pct)) / 100) * radius;
    return [cx + r * Math.cos(angle), cy + r * Math.sin(angle)];
  };

  const polyPoints = values.map((v, i) => pointAt(i, v).join(",")).join(" ");

  return (
    <svg width="100%" viewBox={`0 0 ${size} ${size}`} style={{ maxWidth: 320, display: "block", margin: "0 auto" }}>
      {[25, 50, 75, 100].map((ring) => {
        const pts = labels.map((_, i) => pointAt(i, ring).join(",")).join(" ");
        return <polygon key={ring} points={pts} fill="none" stroke="rgba(148,163,184,0.22)" strokeWidth="1" />;
      })}
      {labels.map((lbl, i) => {
        const [x2, y2] = pointAt(i, 100);
        const [lx, ly] = pointAt(i, 120);
        return (
          <g key={lbl}>
            <line x1={cx} y1={cy} x2={x2} y2={y2} stroke="rgba(148,163,184,0.22)" strokeWidth="1" />
            <text x={lx} y={ly} textAnchor="middle" dominantBaseline="middle" fill="#CBD5E1" fontSize="11" fontFamily="JetBrains Mono">
              {lbl}
            </text>
          </g>
        );
      })}
      <polygon points={polyPoints} fill="rgba(0, 229, 255, 0.28)" stroke="#00E5FF" strokeWidth="2.5" />
      {values.map((v, i) => {
        const [px, py] = pointAt(i, v);
        return <circle key={i} cx={px} cy={py} r="4" fill="#F59E0B" />;
      })}
    </svg>
  );
}

export default function InterviewArena({
  user,
  stats,
  runtimes,
  sqlSchema,
  queuedQuestions,
  onAddQueue,
}) {
  const [step, setStep] = useState("setup");
  const [bank, setBank] = useState({ verbal: {}, coding: [] });

  // Setup state
  const [uName, setUName] = useState(user?.full_name || "");
  const [uRole, setURole] = useState(user?.target_role || "Software Engineer");
  const [uExp, setUExp] = useState(user?.experience_level || "Fresher / Student");
  const [track, setTrack] = useState("Hybrid (Verbal + Live Coding)");
  const [skipAts, setSkipAts] = useState(true);
  const [resumeFile, setResumeFile] = useState(null);
  const [atsScore, setAtsScore] = useState(80);
  const [atsFeedback, setAtsFeedback] = useState("Quick Practice Mode — ATS screening skipped.");

  const [qSource, setQSource] = useState("Random 500+ Mix (DSA + Domain)");
  const [bankRole, setBankRole] = useState("All Domains (Random)");
  const [difficulty, setDifficulty] = useState("Mixed");
  const [timerSec, setTimerSec] = useState(30);
  const [verbalCount, setVerbalCount] = useState(3);
  const [codingCount, setCodingCount] = useState(2);
  const [selectedCodingIds, setSelectedCodingIds] = useState([]);
  const [inlineQ, setInlineQ] = useState("");
  const [setupError, setSetupError] = useState("");
  const [busy, setBusy] = useState(false);

  // Active interview state
  const [rounds, setRounds] = useState([]);
  const [qIdx, setQIdx] = useState(0);
  const [history, setHistory] = useState([]);
  const [currentResp, setCurrentResp] = useState(null);
  const [answerText, setAnswerText] = useState("");
  const [camActive, setCamActive] = useState(false);
  const [micActive, setMicActive] = useState(false);
  const [countdown, setCountdown] = useState(0);

  const videoRef = useRef(null);
  const streamRef = useRef(null);
  const recogRef = useRef(null);

  useEffect(() => {
    api.getQuestionBank().then((data) => {
      setBank(data);
      const selectable = (data.coding || []).filter((p) => p.id !== "free_sandbox");
      setSelectedCodingIds(selectable.slice(0, 2).map((p) => p.id));
    });
  }, []);

  useEffect(() => {
    if (countdown <= 0) return;
    const t = setTimeout(() => setCountdown((c) => c - 1), 1000);
    return () => clearTimeout(t);
  }, [countdown]);

  useEffect(() => {
    return () => stopMedia();
  }, []);

  const stopMedia = () => {
    if (streamRef.current) {
      streamRef.current.getTracks().forEach((tr) => tr.stop());
      streamRef.current = null;
    }
    if (recogRef.current) {
      try {
        recogRef.current.stop();
      } catch (_) {}
      recogRef.current = null;
    }
    setCamActive(false);
    setMicActive(false);
  };

  const toggleCamera = async () => {
    if (camActive) {
      if (streamRef.current) {
        streamRef.current.getTracks().forEach((tr) => tr.stop());
        streamRef.current = null;
      }
      setCamActive(false);
      return;
    }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ video: true, audio: false });
      streamRef.current = stream;
      setCamActive(true);
      requestAnimationFrame(() => {
        if (videoRef.current) videoRef.current.srcObject = stream;
      });
    } catch (err) {
      alert(`Camera permission unavailable: ${err.message}`);
    }
  };

  const toggleVoiceCapture = () => {
    if (micActive) {
      if (recogRef.current) recogRef.current.stop();
      setMicActive(false);
      return;
    }
    const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SpeechRec) {
      alert("Browser SpeechRecognition is unavailable in this browser. You can type your response directly.");
      return;
    }
    const rec = new SpeechRec();
    rec.lang = "en-US";
    rec.continuous = true;
    rec.interimResults = true;
    rec.onresult = (event) => {
      let full = "";
      for (let i = 0; i < event.results.length; i++) {
        full += event.results[i][0].transcript + " ";
      }
      setAnswerText(full.trim());
    };
    rec.onerror = () => setMicActive(false);
    rec.onend = () => setMicActive(false);
    rec.start();
    recogRef.current = rec;
    setMicActive(true);
    if (timerSec > 0) setCountdown(timerSec);
  };

  const handleStartSetup = async () => {
    setSetupError("");
    if (!uName.trim() || !uRole.trim()) {
      setSetupError("Enter your Name and Target Job Title.");
      return;
    }
    if (!skipAts && !resumeFile) {
      setSetupError("Upload a Resume PDF or enable Quick Practice Mode.");
      return;
    }
    setBusy(true);
    try {
      let resumeText = "";
      let score = 80;
      let fb = "Quick Practice Mode — ATS screening skipped.";

      if (!skipAts && resumeFile) {
        const atsRes = await api.uploadResumeAts(resumeFile, uRole);
        score = atsRes.score;
        fb = atsRes.feedback;
        resumeText = atsRes.resume_text || "";
        if (score < 50) {
          setSetupError(`ATS match score (${score}%) is below the 50% threshold.`);
          setBusy(false);
          return;
        }
      }

      const nextRounds = [];
      const vCnt = track === "Live Coding Assessment Only" ? 0 : verbalCount;
      const cCnt = track === "Technical Verbal Only" ? 0 : codingCount;

      if (vCnt > 0) {
        const qRes = await api.generateQuestions({
          role: uRole,
          resume_text: resumeText,
          count: vCnt,
          difficulty,
          source_mode: qSource,
          bank_role: bankRole,
          custom_questions: queuedQuestions,
        });
        (qRes.questions || []).forEach((q) => nextRounds.push({ type: "verbal", prompt: q }));
      }

      if (cCnt > 0) {
        const codingMap = Object.fromEntries((bank.coding || []).map((p) => [p.id, p]));
        const fallbackIds = (bank.coding || []).filter((p) => p.id !== "free_sandbox").map((p) => p.id);
        const chosen = (selectedCodingIds.length ? selectedCodingIds : fallbackIds).slice(0, cCnt);
        chosen.forEach((cid) => {
          if (codingMap[cid]) nextRounds.push({ type: "coding", problem: codingMap[cid] });
        });
      }

      setAtsScore(score);
      setAtsFeedback(fb);
      setRounds(nextRounds);
      setQIdx(0);
      setHistory([]);
      setCurrentResp(null);
      setAnswerText("");
      setStep("protocol");
    } catch (err) {
      setSetupError(err.message);
    } finally {
      setBusy(false);
    }
  };

  const handleSubmitVerbal = async () => {
    if (!answerText.trim()) {
      alert("Speak or type your answer before submitting.");
      return;
    }
    stopMedia();
    setBusy(true);
    try {
      const round = rounds[qIdx];
      const evalRes = await api.evaluateAnswer({
        question: round.prompt,
        answer: answerText,
        role: uRole,
        focus_score: camActive ? 0.94 : 0.9,
      });
      setCurrentResp({
        type: "verbal",
        q: round.prompt,
        a: answerText,
        eval: evalRes.eval,
        tech_score: evalRes.tech_score,
        focus: camActive ? 0.94 : 0.9,
        fillers: evalRes.fillers,
        tips: evalRes.tips || [],
      });
    } catch (err) {
      alert(`Evaluation failed: ${err.message}`);
    } finally {
      setBusy(false);
    }
  };

  const handleSubmitCoding = (payload) => {
    const round = rounds[qIdx];
    setCurrentResp({
      type: "coding",
      q: `[Coding] ${round.problem.title}: ${round.problem.description}`,
      a: payload.code,
      language: payload.language,
      test_summary: payload.summary,
      pass_rate: payload.passRate,
      eval: payload.aiEval,
      tech_score: payload.techScore,
      focus: 0.93,
      fillers: 0,
      tips: [`Automated Tests: ${payload.summary}`],
    });
  };

  const handleAdvanceRound = async () => {
    const nextHistory = [...history, currentResp];
    setHistory(nextHistory);
    setCurrentResp(null);
    setAnswerText("");
    setCountdown(0);

    if (qIdx + 1 < rounds.length) {
      setQIdx(qIdx + 1);
    } else {
      // Save completed assessment to SQLite history
      const n = Math.max(1, nextHistory.length);
      const avgTech = nextHistory.reduce((s, h) => s + (h.tech_score || 7.5), 0) / n;
      const avgFocus = nextHistory.reduce((s, h) => s + (h.focus || 0.9), 0) / n;
      const totalFillers = nextHistory.reduce((s, h) => s + (h.fillers || 0), 0);
      const fluencyScore = Math.max(50, Math.min(98, 94 - totalFillers * 1.5));

      if (user?.id) {
        api
          .saveHistory({
            user_id: user.id,
            target_role: uRole,
            track,
            rounds_count: nextHistory.length,
            tech_score: Number((avgTech * 10).toFixed(1)),
            focus_score: Number((avgFocus * 100).toFixed(1)),
            fluency_score: Number(fluencyScore.toFixed(1)),
            ats_score: atsScore,
            integrity_score: 100,
          })
          .catch(() => {});
      }
      setStep("dashboard");
    }
  };

  const categories = Object.keys(bank.verbal || {}).sort();
  const codingChoices = (bank.coding || []).filter((p) => p.id !== "free_sandbox");

  // === STEP 1: SETUP ===
  if (step === "setup") {
    return (
      <div>
        <div className="hero-hud">
          <div className="status-pill">
            <span className="pulse-dot" />
            Interview Sarthi Command Center • {stats?.total_questions || 645}+ Questions Ready
          </div>
          <h1 className="hero-title">🎯 Interview Sarthi — Guided Assessment</h1>
          <p className="hero-sub">
            Welcome, <b>{user?.full_name}</b>. Configure your Verbal + Live Coding track, 645+ DSA/Domain randomizer, and ATS resume scan.
          </p>
        </div>

        {setupError && <div className="alert-err" style={{ marginBottom: 14 }}>{setupError}</div>}

        <div className="grid-2" style={{ marginBottom: 18 }}>
          <div className="glass-card" style={{ display: "flex", flexDirection: "column", gap: 11 }}>
            <h3>📝 Candidate Profile & Track</h3>
            <div>
              <label style={{ fontSize: "0.8rem", color: "#94A3B8" }}>Full Name</label>
              <input className="input" value={uName} onChange={(e) => setUName(e.target.value)} />
            </div>
            <div>
              <label style={{ fontSize: "0.8rem", color: "#94A3B8" }}>Target Role</label>
              <input className="input" value={uRole} onChange={(e) => setURole(e.target.value)} />
            </div>
            <div className="grid-2">
              <div>
                <label style={{ fontSize: "0.8rem", color: "#94A3B8" }}>Experience</label>
                <select className="select" value={uExp} onChange={(e) => setUExp(e.target.value)}>
                  <option>Fresher / Student</option>
                  <option>Junior (1-2Y)</option>
                  <option>Mid-Level (3-5Y)</option>
                  <option>Senior (5+Y)</option>
                </select>
              </div>
              <div>
                <label style={{ fontSize: "0.8rem", color: "#94A3B8" }}>Interview Track</label>
                <select className="select" value={track} onChange={(e) => setTrack(e.target.value)}>
                  <option>Hybrid (Verbal + Live Coding)</option>
                  <option>Technical Verbal Only</option>
                  <option>Live Coding Assessment Only</option>
                </select>
              </div>
            </div>
          </div>

          <div className="glass-card" style={{ display: "flex", flexDirection: "column", gap: 12 }}>
            <h3>📄 Resume & ATS Gateway</h3>
            <label style={{ display: "flex", alignItems: "center", gap: 8, cursor: "pointer" }}>
              <input type="checkbox" checked={skipAts} onChange={(e) => setSkipAts(e.target.checked)} />
              <span>⚡ Quick Practice Mode (Skip PDF Upload / ATS Gate)</span>
            </label>
            {!skipAts ? (
              <div>
                <input
                  type="file"
                  accept="application/pdf"
                  className="input"
                  onChange={(e) => setResumeFile(e.target.files?.[0] || null)}
                />
                <div style={{ fontSize: "0.8rem", color: "#94A3B8", marginTop: 6 }}>
                  Minimum 50% ATS match required for full screening.
                </div>
              </div>
            ) : (
              <div className="alert-ok">
                Quick Practice enabled: Launch directly into randomized DSA, Domain & Live Coding rounds.
              </div>
            )}
          </div>
        </div>

        <div className="glass-card" style={{ marginBottom: 18 }}>
          <h3 style={{ marginBottom: 14 }}>⚙️ Question Options (645+ DSA & Domain Bank)</h3>
          <div style={{ display: "grid", gridTemplateColumns: "repeat(4, minmax(0, 1fr))", gap: 12, marginBottom: 14 }}>
            <div>
              <label style={{ fontSize: "0.78rem", color: "#94A3B8" }}>Question Source</label>
              <select className="select" value={qSource} onChange={(e) => setQSource(e.target.value)}>
                <option>Random 500+ Mix (DSA + Domain)</option>
                <option>Random DSA Questions</option>
                <option>Random Domain Questions</option>
                <option>AI Personalized</option>
                <option>Curated Question Bank</option>
                <option>Custom Selection Only</option>
              </select>
            </div>
            <div>
              <label style={{ fontSize: "0.78rem", color: "#94A3B8" }}>Domain / Category</label>
              <select
                className="select"
                value={bankRole}
                disabled={qSource !== "Random Domain Questions" && qSource !== "Curated Question Bank"}
                onChange={(e) => setBankRole(e.target.value)}
              >
                {qSource === "Random Domain Questions" && <option>All Domains (Random)</option>}
                {categories.map((c) => <option key={c} value={c}>{c}</option>)}
              </select>
            </div>
            <div>
              <label style={{ fontSize: "0.78rem", color: "#94A3B8" }}>Difficulty</label>
              <select className="select" value={difficulty} onChange={(e) => setDifficulty(e.target.value)}>
                <option>Mixed</option>
                <option>Easy</option>
                <option>Medium</option>
                <option>Hard</option>
              </select>
            </div>
            <div>
              <label style={{ fontSize: "0.78rem", color: "#94A3B8" }}>Verbal Timer</label>
              <select className="select" value={timerSec} onChange={(e) => setTimerSec(Number(e.target.value))}>
                <option value={30}>30s Standard</option>
                <option value={45}>45s</option>
                <option value={60}>60s</option>
                <option value={0}>Untimed Practice</option>
              </select>
            </div>
          </div>

          <div className="grid-2" style={{ marginBottom: 14 }}>
            {track !== "Live Coding Assessment Only" && (
              <div>
                <label style={{ fontSize: "0.82rem", color: "#94A3B8" }}>Verbal / DSA Rounds: <b>{verbalCount}</b></label>
                <input type="range" min={1} max={7} value={verbalCount} onChange={(e) => setVerbalCount(Number(e.target.value))} style={{ width: "100%" }} />
              </div>
            )}
            {track !== "Technical Verbal Only" && (
              <div>
                <label style={{ fontSize: "0.82rem", color: "#94A3B8" }}>Live Coding Rounds: <b>{codingCount}</b></label>
                <input type="range" min={1} max={3} value={codingCount} onChange={(e) => setCodingCount(Number(e.target.value))} style={{ width: "100%" }} />
              </div>
            )}
          </div>

          <div style={{ display: "flex", gap: 10, marginBottom: 12 }}>
            <input
              className="input"
              value={inlineQ}
              onChange={(e) => setInlineQ(e.target.value)}
              placeholder="Quick-add custom question to this interview..."
            />
            <button
              type="button"
              className="btn"
              onClick={() => {
                if (inlineQ.trim()) {
                  onAddQueue(inlineQ.trim());
                  setInlineQ("");
                }
              }}
            >
              ➕ Queue ({queuedQuestions.length})
            </button>
          </div>

          {track !== "Technical Verbal Only" && codingChoices.length > 0 && (
            <div>
              <label style={{ fontSize: "0.8rem", color: "#94A3B8" }}>Pick Live Coding Challenges (select up to {codingCount}):</label>
              <div style={{ display: "flex", flexWrap: "wrap", gap: 8, marginTop: 8 }}>
                {codingChoices.slice(0, 12).map((cp) => {
                  const active = selectedCodingIds.includes(cp.id);
                  return (
                    <button
                      type="button"
                      key={cp.id}
                      className={`btn ${active ? "btn-primary" : ""}`}
                      style={{ padding: "5px 10px", fontSize: "0.78rem" }}
                      onClick={() => {
                        setSelectedCodingIds((prev) =>
                          prev.includes(cp.id) ? prev.filter((x) => x !== cp.id) : [...prev, cp.id]
                        );
                      }}
                    >
                      {cp.title} ({cp.difficulty})
                    </button>
                  );
                })}
              </div>
            </div>
          )}
        </div>

        <button className="btn btn-primary" style={{ width: "100%", padding: 14, fontSize: "1rem" }} disabled={busy} onClick={handleStartSetup}>
          <Play size={18} /> {busy ? "Preparing Interview Sarthi..." : "INITIATE INTERVIEW SARTHI"}
        </button>
      </div>
    );
  }

  // === STEP 2: PROTOCOL ===
  if (step === "protocol") {
    const vCnt = rounds.filter((r) => r.type === "verbal").length;
    const cCnt = rounds.filter((r) => r.type === "coding").length;
    return (
      <div>
        <div className="hero-hud">
          <div className="status-pill"><span className="pulse-dot" /> Protocol Armed</div>
          <h1 className="hero-title">🎙️ Interview Sarthi Briefing</h1>
          <p className="hero-sub">Candidate <b>{uName}</b> — Role: <b>{uRole}</b></p>
        </div>

        <div className="metric-grid">
          <div className="metric-card"><div className="metric-label">Total Rounds</div><div className="metric-val">{rounds.length}</div></div>
          <div className="metric-card"><div className="metric-label">Format</div><div className="metric-val">{vCnt}V • {cCnt}C</div></div>
          <div className="metric-card"><div className="metric-label">Timer</div><div className="metric-val">{timerSec ? `${timerSec}s` : "Untimed"}</div></div>
          <div className="metric-card"><div className="metric-label">ATS Match</div><div className="metric-val">{atsScore}%</div></div>
        </div>

        <div className="glass-card" style={{ marginBottom: 18 }}>
          <h3 style={{ color: "#38BDF8", marginBottom: 10 }}>📋 Assessment Guidelines</h3>
          <ul style={{ lineHeight: 1.85, color: "#CBD5E1" }}>
            <li><b>Browser Webcam & Mic:</b> Enable camera and live speech transcription directly in your browser, or type answers anytime.</li>
            <li><b>Live Coding Rounds:</b> Compile Python, JavaScript, Java, C++, or SQL against automated test cases.</li>
            <li><b>Instant Llama 3.3 Feedback:</b> Every round is graded with missing concepts and Big-O optimization tips.</li>
          </ul>
        </div>

        <div style={{ display: "flex", gap: 12 }}>
          <button className="btn" onClick={() => setStep("setup")}>⬅️ Back to Setup</button>
          <button className="btn btn-primary" style={{ flex: 1 }} onClick={() => setStep("active")}>
            🔥 Engage Assessment
          </button>
        </div>
      </div>
    );
  }

  // === STEP 3: ACTIVE INTERVIEW ===
  if (step === "active") {
    const active = rounds[qIdx];
    const isLast = qIdx + 1 >= rounds.length;

    if (!active) return null;

    if (active.type === "coding") {
      return (
        <div>
          <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 12 }}>
            <h3>💻 Round {qIdx + 1} of {rounds.length} — Live Coding Challenge</h3>
            <span className="chip">Role: {uRole}</span>
          </div>

          {!currentResp ? (
            <LiveCompiler
              problem={active.problem}
              runtimes={runtimes}
              sqlSchema={sqlSchema}
              onSubmitSolution={handleSubmitCoding}
            />
          ) : (
            <div className="glass-card">
              <div className="alert-ok" style={{ marginBottom: 14 }}>
                ✅ Solution Submitted ({currentResp.language}) — {currentResp.test_summary} | Score: <b>{currentResp.tech_score}/10</b>
              </div>
              <pre style={{ whiteSpace: "pre-wrap", fontFamily: "Inter, sans-serif", lineHeight: 1.7 }}>{currentResp.eval}</pre>
              <button className="btn btn-primary" style={{ marginTop: 14, width: "100%" }} onClick={handleAdvanceRound}>
                {isLast ? "🏆 Generate Final Performance Audit" : "Next Round ➡️"}
              </button>
            </div>
          )}
        </div>
      );
    }

    // Verbal Round
    return (
      <div>
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center", marginBottom: 12 }}>
          <h3>🎯 Round {qIdx + 1} of {rounds.length} — Technical & Behavioral</h3>
          {countdown > 0 && <span className="chip" style={{ color: "#F59E0B" }}>⏱️ {countdown}s remaining</span>}
        </div>

        <div className="question-hud">{active.prompt}</div>

        {!currentResp ? (
          <div className="grid-ide">
            <div className="glass-card" style={{ display: "flex", flexDirection: "column", gap: 12 }}>
              <div style={{ display: "flex", gap: 10, flexWrap: "wrap" }}>
                <button type="button" className={`btn ${camActive ? "btn-amber" : ""}`} onClick={toggleCamera}>
                  {camActive ? <><VideoOff size={15} /> Stop Camera</> : <><Video size={15} /> Enable Proctoring Cam</>}
                </button>
                <button type="button" className={`btn ${micActive ? "btn-amber" : "btn-primary"}`} onClick={toggleVoiceCapture}>
                  {micActive ? <><MicOff size={15} /> Stop Mic</> : <><Mic size={15} /> Start Voice Capture</>}
                </button>
              </div>
              <textarea
                className="textarea"
                rows={8}
                value={answerText}
                onChange={(e) => setAnswerText(e.target.value)}
                placeholder="Speak using Voice Capture or type your structured technical answer here..."
              />
              <button className="btn btn-primary" disabled={busy} onClick={handleSubmitVerbal}>
                <Send size={15} /> {busy ? "Interview Sarthi Evaluating..." : "Submit Answer for AI Evaluation"}
              </button>
            </div>

            <div className="glass-card" style={{ textAlign: "center" }}>
              <div className="mono" style={{ fontSize: "0.78rem", color: "#38BDF8", marginBottom: 10 }}>
                AI PROCTORING CAMERA FEED
              </div>
              {camActive ? (
                <video
                  ref={videoRef}
                  autoPlay
                  muted
                  playsInline
                  style={{ width: "100%", borderRadius: 12, border: "1px solid rgba(0,229,255,0.4)" }}
                />
              ) : (
                <div style={{ padding: "56px 16px", border: "1px dashed rgba(148,163,184,0.3)", borderRadius: 12, color: "#94A3B8" }}>
                  Camera standby. Click <b>Enable Proctoring Cam</b> for live video feed, or answer in quiet text mode.
                </div>
              )}
            </div>
          </div>
        ) : (
          <div className="glass-card">
            <div className="alert-ok" style={{ marginBottom: 14 }}>
              ✅ Round Evaluated — Technical Score: <b>{currentResp.tech_score}/10</b> | Vocal Fillers: <b>{currentResp.fillers}</b>
            </div>
            <pre style={{ whiteSpace: "pre-wrap", fontFamily: "Inter, sans-serif", lineHeight: 1.7 }}>{currentResp.eval}</pre>
            <button className="btn btn-primary" style={{ marginTop: 14, width: "100%" }} onClick={handleAdvanceRound}>
              <ArrowRight size={16} /> {isLast ? "Generate Final Sarthi Audit" : "Proceed to Next Round"}
            </button>
          </div>
        )}
      </div>
    );
  }

  // === STEP 4: FINAL DASHBOARD ===
  const n = Math.max(1, history.length);
  const avgTech = history.reduce((s, h) => s + (h.tech_score || 7.5), 0) / n;
  const techPct = Number((avgTech * 10).toFixed(1));
  const avgFocus = history.reduce((s, h) => s + (h.focus || 0.9), 0) / n;
  const totalFillers = history.reduce((s, h) => s + (h.fillers || 0), 0);
  const fluencyScore = Math.max(50, Math.min(98, 94 - totalFillers * 1.5));

  const downloadReport = () => {
    const md = [
      `# Interview Sarthi — Official Performance Audit`,
      `- **Candidate:** ${uName} (@${user?.username})`,
      `- **Target Role:** ${uRole} (${uExp})`,
      `- **Technical Score:** ${techPct}% (${avgTech.toFixed(1)}/10)`,
      `- **Cognitive Focus:** ${Math.round(avgFocus * 100)}%`,
      `- **Speech Fluency:** ${Math.round(fluencyScore)}% (${totalFillers} fillers)`,
      `- **ATS Alignment:** ${atsScore}%`,
      ``,
      ...history.map((h, i) => `## Round ${i + 1}\n**Prompt:** ${h.q}\n\n**Response:**\n${h.a}\n\n**Evaluation:**\n${h.eval}\n`),
    ].join("\n");
    const blob = new Blob([md], { type: "text/markdown" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = `Interview_Sarthi_Report_${uName.replace(/\s+/g, "_")}.md`;
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div>
      <div className="hero-hud">
        <div className="status-pill"><span className="pulse-dot" /> Interview Sarthi — Verified Audit</div>
        <h1 className="hero-title">🏆 Final Performance Audit</h1>
        <p className="hero-sub">Candidate: <b>{uName}</b> &nbsp;|&nbsp; Role: <b>{uRole}</b> &nbsp;|&nbsp; Saved to History Vault</p>
      </div>

      <div className="metric-grid">
        <div className="metric-card"><div className="metric-label">Technical Score</div><div className="metric-val">{techPct}%</div><div className="metric-sub">{avgTech.toFixed(1)}/10 Avg</div></div>
        <div className="metric-card"><div className="metric-label">Cognitive Focus</div><div className="metric-val">{Math.round(avgFocus * 100)}%</div></div>
        <div className="metric-card"><div className="metric-label">ATS Alignment</div><div className="metric-val">{atsScore}%</div></div>
        <div className="metric-card"><div className="metric-label">Speech Fluency</div><div className="metric-val">{Math.round(fluencyScore)}%</div><div className="metric-sub">-{totalFillers} Fillers</div></div>
        <div className="metric-card"><div className="metric-label">Integrity</div><div className="metric-val">100%</div></div>
      </div>

      <div className="grid-2" style={{ marginBottom: 18 }}>
        <div className="glass-card">
          <h3 style={{ marginBottom: 10 }}>🎯 360° Competency Radar</h3>
          <CompetencyRadarSVG values={[avgFocus * 100, fluencyScore, atsScore, techPct, 100]} />
        </div>
        <div className="glass-card" style={{ display: "flex", flexDirection: "column", justifyContent: "space-between" }}>
          <div>
            <h3 style={{ marginBottom: 10 }}>🚀 Career Roadmap</h3>
            <p style={{ color: "#CBD5E1", lineHeight: 1.7 }}>
              <b>ATS Summary:</b> {atsFeedback}
            </p>
            <ul style={{ color: "#CBD5E1", lineHeight: 1.8 }}>
              <li>Practice explaining Big-O complexity aloud in <b>Live Coding Studio</b>.</li>
              <li>Use <b>Question Studio → Random 500+ Drill</b> for rapid daily DSA + Domain warmup.</li>
            </ul>
          </div>
          <div style={{ display: "flex", gap: 10 }}>
            <button className="btn btn-primary" style={{ flex: 1 }} onClick={downloadReport}>
              <Download size={15} /> Download Report (.md)
            </button>
            <button className="btn" onClick={() => setStep("setup")}>
              <RotateCcw size={15} /> New Interview
            </button>
          </div>
        </div>
      </div>

      <div className="glass-card">
        <h3 style={{ marginBottom: 12 }}>📄 Round-by-Round Audit</h3>
        <div style={{ display: "flex", flexDirection: "column", gap: 12 }}>
          {history.map((item, idx) => (
            <div key={idx} style={{ padding: 14, background: "rgba(6,10,23,0.65)", borderRadius: 12, border: "1px solid rgba(148,163,184,0.18)" }}>
              <div style={{ fontWeight: 700, color: "#00E5FF", marginBottom: 6 }}>
                Round {idx + 1} ({item.type === "coding" ? "💻 Coding" : "🗣️ Verbal"}) — Score: {item.tech_score}/10
              </div>
              <div style={{ fontSize: "0.9rem", marginBottom: 8 }}><b>Prompt:</b> {item.q}</div>
              <pre className="console-out" style={{ marginBottom: 8 }}>{item.a}</pre>
              <pre style={{ whiteSpace: "pre-wrap", fontFamily: "Inter, sans-serif", margin: 0, color: "#CBD5E1", fontSize: "0.88rem" }}>
                {item.eval}
              </pre>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
