import { useState } from "react";
import { Shield, Sparkles, UserPlus, LogIn, Zap } from "lucide-react";
import { api } from "../api";

export default function AuthPortal({ stats, onAuthenticated }) {
  const [tab, setTab] = useState("login");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  // Login state
  const [identifier, setIdentifier] = useState("");
  const [password, setPassword] = useState("");

  // Register state
  const [fullName, setFullName] = useState("");
  const [username, setUsername] = useState("");
  const [email, setEmail] = useState("");
  const [targetRole, setTargetRole] = useState("Software Engineer");
  const [experienceLevel, setExperienceLevel] = useState("Fresher / Student");
  const [regPw, setRegPw] = useState("");
  const [regPw2, setRegPw2] = useState("");

  const handleLogin = async (e) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      const res = await api.login({ identifier, password });
      onAuthenticated(res.user);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleRegister = async (e) => {
    e.preventDefault();
    setError("");
    if (regPw !== regPw2) {
      setError("Passwords do not match.");
      return;
    }
    setLoading(true);
    try {
      const res = await api.register({
        full_name: fullName,
        username,
        email,
        password: regPw,
        target_role: targetRole,
        experience_level: experienceLevel,
      });
      onAuthenticated(res.user);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  const handleDemo = async () => {
    setError("");
    setLoading(true);
    try {
      const res = await api.demoLogin();
      onAuthenticated(res.user);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ maxWidth: 1080, margin: "24px auto", padding: "0 20px", position: "relative", zIndex: 1 }}>
      <div className="hero-hud">
        <div className="status-pill">
          <span className="pulse-dot" />
          Interview Sarthi Neural Engine • Cloud Ready
        </div>
        <h1 className="hero-title">🎯 Interview Sarthi</h1>
        <p className="hero-sub">
          Full-Stack AI Technical Interviewer, {stats?.total_questions || 645}+ DSA & Domain Questions, Live Multi-Language Compiler & Behavioral Telemetry.
        </p>
        <div style={{ display: "flex", flexWrap: "wrap", gap: 10, marginTop: 14 }}>
          <span className="chip">⚡ Llama 3.3 AI Evaluator</span>
          <span className="chip">📚 {stats?.dsa_count || 235}+ DSA & {stats?.domain_count || 410}+ Domain Qs</span>
          <span className="chip">💻 Python • JS • Java • C++ • SQL IDE</span>
          <span className="chip">🎥 WebRTC Vision & Voice Ready</span>
        </div>
      </div>

      <div style={{ maxWidth: 540, margin: "0 auto" }}>
        <div className="glass-card" style={{ padding: "28px 30px" }}>
          <div style={{ textAlign: "center", marginBottom: 18 }}>
            <div className="orbit-emblem">
              <Shield size={28} color="#00E5FF" />
            </div>
            <h2 style={{ marginTop: 12, fontSize: "1.45rem" }}>Candidate & Engineer Access</h2>
            <p style={{ color: "#94A3B8", fontSize: "0.88rem", marginTop: 4 }}>
              Sign in or register to unlock Guided Interviews, Live Coding Studio & History Vault.
            </p>
          </div>

          <div style={{ display: "grid", gridTemplateColumns: "1fr 1fr", gap: 8, marginBottom: 18 }}>
            <button
              type="button"
              className={`btn ${tab === "login" ? "btn-primary" : ""}`}
              onClick={() => {
                setTab("login");
                setError("");
              }}
            >
              <LogIn size={16} /> Sign In
            </button>
            <button
              type="button"
              className={`btn ${tab === "register" ? "btn-primary" : ""}`}
              onClick={() => {
                setTab("register");
                setError("");
              }}
            >
              <UserPlus size={16} /> Create Account
            </button>
          </div>

          {error && (
            <div className="alert-err" style={{ marginBottom: 14 }}>
              {error}
            </div>
          )}

          {tab === "login" ? (
            <form onSubmit={handleLogin} style={{ display: "flex", flexDirection: "column", gap: 12 }}>
              <div>
                <label style={{ fontSize: "0.8rem", color: "#94A3B8" }}>Username or Email</label>
                <input
                  className="input"
                  value={identifier}
                  onChange={(e) => setIdentifier(e.target.value)}
                  placeholder="e.g. demo_sarthi or you@example.com"
                  required
                />
              </div>
              <div>
                <label style={{ fontSize: "0.8rem", color: "#94A3B8" }}>Password</label>
                <input
                  className="input"
                  type="password"
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  placeholder="Enter password"
                  required
                />
              </div>
              <button className="btn btn-primary" type="submit" disabled={loading} style={{ marginTop: 4 }}>
                <Sparkles size={16} /> {loading ? "Authenticating..." : "Authenticate & Enter HUD"}
              </button>
              <button type="button" className="btn" onClick={handleDemo} disabled={loading}>
                <Zap size={16} color="#F59E0B" /> One-Click Demo Sandbox Access
              </button>
            </form>
          ) : (
            <form onSubmit={handleRegister} style={{ display: "flex", flexDirection: "column", gap: 11 }}>
              <div className="grid-2">
                <div>
                  <label style={{ fontSize: "0.8rem", color: "#94A3B8" }}>Full Name</label>
                  <input className="input" value={fullName} onChange={(e) => setFullName(e.target.value)} placeholder="Ashutosh Kumar" required />
                </div>
                <div>
                  <label style={{ fontSize: "0.8rem", color: "#94A3B8" }}>Username</label>
                  <input className="input" value={username} onChange={(e) => setUsername(e.target.value)} placeholder="ashutosh_dev" required />
                </div>
              </div>
              <div>
                <label style={{ fontSize: "0.8rem", color: "#94A3B8" }}>Email</label>
                <input className="input" type="email" value={email} onChange={(e) => setEmail(e.target.value)} placeholder="you@domain.com" required />
              </div>
              <div className="grid-2">
                <div>
                  <label style={{ fontSize: "0.8rem", color: "#94A3B8" }}>Target Role</label>
                  <input className="input" value={targetRole} onChange={(e) => setTargetRole(e.target.value)} />
                </div>
                <div>
                  <label style={{ fontSize: "0.8rem", color: "#94A3B8" }}>Experience</label>
                  <select className="select" value={experienceLevel} onChange={(e) => setExperienceLevel(e.target.value)}>
                    <option>Fresher / Student</option>
                    <option>Junior (1-2Y)</option>
                    <option>Mid-Level (3-5Y)</option>
                    <option>Senior (5+Y)</option>
                  </select>
                </div>
              </div>
              <div className="grid-2">
                <div>
                  <label style={{ fontSize: "0.8rem", color: "#94A3B8" }}>Password (min 6)</label>
                  <input className="input" type="password" value={regPw} onChange={(e) => setRegPw(e.target.value)} required />
                </div>
                <div>
                  <label style={{ fontSize: "0.8rem", color: "#94A3B8" }}>Confirm Password</label>
                  <input className="input" type="password" value={regPw2} onChange={(e) => setRegPw2(e.target.value)} required />
                </div>
              </div>
              <button className="btn btn-primary" type="submit" disabled={loading} style={{ marginTop: 4 }}>
                <UserPlus size={16} /> {loading ? "Creating Account..." : "Create Account & Launch"}
              </button>
            </form>
          )}
        </div>
      </div>
    </div>
  );
}
