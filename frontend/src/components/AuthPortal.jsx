import { useEffect, useRef, useState } from "react";
import { Shield, Sparkles, UserPlus, LogIn, Zap, Link2 } from "lucide-react";
import { api, getApiBase, setApiBase } from "../api";

export default function AuthPortal({ stats, onAuthenticated }) {
  const [tab, setTab] = useState("login");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  // Google Sign-In state
  const [googleClientId, setGoogleClientId] = useState(
    () => import.meta.env.VITE_GOOGLE_CLIENT_ID || localStorage.getItem("sarthi_google_client_id") || ""
  );
  const [showGoogleSetup, setShowGoogleSetup] = useState(false);
  const [manualClientId, setManualClientId] = useState("");
  const [backendOffline, setBackendOffline] = useState(false);
  const [apiBaseInput, setApiBaseInput] = useState(() => getApiBase());
  const googleBtnRef = useRef(null);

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

  useEffect(() => {
    api
      .health()
      .then(() => setBackendOffline(false))
      .catch(() => setBackendOffline(true));

    api
      .googleConfig()
      .then((cfg) => {
        if (cfg?.enabled && cfg?.client_id) {
          setGoogleClientId(cfg.client_id);
        }
      })
      .catch(() => {});
  }, []);

  const handleSaveApiBase = () => {
    setApiBase(apiBaseInput);
    window.location.reload();
  };

  useEffect(() => {
    if (!googleClientId) return;

    let attempts = 0;
    const initGoogle = () => {
      const g = window.google?.accounts?.id;
      if (!g || !googleBtnRef.current) {
        if (attempts < 15) {
          attempts += 1;
          setTimeout(initGoogle, 250);
        }
        return;
      }

      g.initialize({
        client_id: googleClientId,
        ux_mode: "popup",
        callback: async (response) => {
          if (!response?.credential) return;
          setError("");
          setLoading(true);
          try {
            const res = await api.googleLogin({
              credential: response.credential,
              client_id: googleClientId,
            });
            onAuthenticated(res.user);
          } catch (err) {
            setError(err.message);
          } finally {
            setLoading(false);
          }
        },
      });

      googleBtnRef.current.innerHTML = "";
      g.renderButton(googleBtnRef.current, {
        type: "standard",
        theme: "filled_black",
        size: "large",
        shape: "pill",
        text: "continue_with",
        width: 340,
      });
    };

    initGoogle();
  }, [googleClientId, tab]);

  const handleGooglePopupFallback = () => {
    if (!googleClientId) {
      setShowGoogleSetup((v) => !v);
      return;
    }
    const oauth2 = window.google?.accounts?.oauth2;
    if (!oauth2) {
      setError("Google Identity script still loading. Try again in a moment.");
      return;
    }
    const tokenClient = oauth2.initTokenClient({
      client_id: googleClientId,
      scope: "openid email profile",
      callback: async (resp) => {
        if (!resp?.access_token) {
          setError("Google authorization was cancelled or blocked.");
          return;
        }
        setLoading(true);
        setError("");
        try {
          const res = await api.googleLogin({
            access_token: resp.access_token,
            client_id: googleClientId,
          });
          onAuthenticated(res.user);
        } catch (err) {
          setError(err.message);
        } finally {
          setLoading(false);
        }
      },
    });
    tokenClient.requestAccessToken({ prompt: "select_account" });
  };

  const handleSaveClientId = () => {
    const clean = manualClientId.trim();
    if (!clean) return;
    localStorage.setItem("sarthi_google_client_id", clean);
    setGoogleClientId(clean);
    setShowGoogleSetup(false);
  };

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
          <span className="chip">⚡ Dynamic Groq AI Copilot</span>
          <span className="chip">📚 {stats?.dsa_count || 235}+ DSA & {stats?.domain_count || 410}+ Domain Qs</span>
          <span className="chip">💻 Python • JS • Java • C++ • SQL IDE</span>
          <span className="chip">🔐 Google OAuth & Account Vault</span>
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
              Continue with Google, sign in with your account, or use Demo Sandbox.
            </p>
          </div>

          {backendOffline && (
            <div
              style={{
                padding: 12,
                borderRadius: 10,
                background: "rgba(245, 158, 11, 0.12)",
                border: "1px solid rgba(245, 158, 11, 0.45)",
                marginBottom: 14,
                fontSize: "0.82rem",
              }}
            >
              <div style={{ fontWeight: 700, color: "#FCD34D", marginBottom: 6, display: "flex", alignItems: "center", gap: 6 }}>
                <Link2 size={14} /> Connect Render Backend API (Static Space Mode)
              </div>
              <div style={{ color: "#CBD5E1", marginBottom: 8 }}>
                Running on a static host? Paste your free Render backend URL (e.g. <code>https://interview-sarthi.onrender.com</code>):
              </div>
              <div style={{ display: "flex", gap: 6 }}>
                <input
                  className="input"
                  value={apiBaseInput}
                  onChange={(e) => setApiBaseInput(e.target.value)}
                  placeholder="https://interview-sarthi.onrender.com"
                  style={{ fontSize: "0.8rem", padding: "7px 9px" }}
                />
                <button type="button" className="btn btn-amber" onClick={handleSaveApiBase}>
                  Connect
                </button>
              </div>
            </div>
          )}

          {/* Google Sign-In Section */}
          <div style={{ display: "flex", flexDirection: "column", alignItems: "center", gap: 8, marginBottom: 16 }}>
            {googleClientId ? (
              <>
                <div ref={googleBtnRef} />
                <button
                  type="button"
                  className="btn"
                  style={{ width: "100%", fontSize: "0.82rem" }}
                  onClick={handleGooglePopupFallback}
                  disabled={loading}
                >
                  🌐 Continue with Google (OAuth Popup)
                </button>
              </>
            ) : (
              <>
                <button
                  type="button"
                  className="btn"
                  style={{
                    width: "100%",
                    background: "rgba(255, 255, 255, 0.94)",
                    color: "#0F172A",
                    fontWeight: 700,
                  }}
                  onClick={() => setShowGoogleSetup((v) => !v)}
                >
                  <span style={{ fontWeight: 800, color: "#EA4335" }}>G</span> Continue with Google
                </button>
                {showGoogleSetup && (
                  <div
                    style={{
                      width: "100%",
                      padding: 12,
                      borderRadius: 10,
                      background: "rgba(6, 10, 23, 0.88)",
                      border: "1px solid rgba(0, 229, 255, 0.3)",
                      fontSize: "0.8rem",
                      color: "#CBD5E1",
                    }}
                  >
                    <div style={{ marginBottom: 6 }}>
                      Set <code>GOOGLE_CLIENT_ID</code> in Render / Hugging Face environment secrets, or paste your Google OAuth Client ID below:
                    </div>
                    <div style={{ display: "flex", gap: 6 }}>
                      <input
                        className="input"
                        value={manualClientId}
                        onChange={(e) => setManualClientId(e.target.value)}
                        placeholder="xxxxx.apps.googleusercontent.com"
                        style={{ fontSize: "0.78rem", padding: "7px 9px" }}
                      />
                      <button type="button" className="btn btn-primary" onClick={handleSaveClientId}>
                        Enable
                      </button>
                    </div>
                  </div>
                )}
              </>
            )}
          </div>

          <div
            style={{
              display: "flex",
              alignItems: "center",
              gap: 10,
              margin: "12px 0 16px 0",
              color: "#64748B",
              fontSize: "0.78rem",
            }}
          >
            <div style={{ flex: 1, height: 1, background: "rgba(148,163,184,0.22)" }} />
            <span>OR USE CREDENTIALS</span>
            <div style={{ flex: 1, height: 1, background: "rgba(148,163,184,0.22)" }} />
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
