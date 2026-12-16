import { useEffect, useState } from "react";
import { api } from "../api";

export default function AnalyticsHistory({ user }) {
  const [records, setRecords] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (!user?.id) {
      setLoading(false);
      return;
    }
    api
      .getHistory(user.id)
      .then((res) => setRecords(res.records || []))
      .finally(() => setLoading(false));
  }, [user?.id]);

  const bestTech = records.length ? Math.max(...records.map((r) => r.tech_score)) : 0;
  const avgFocus = records.length ? records.reduce((a, b) => a + b.focus_score, 0) / records.length : 0;
  const avgFluency = records.length ? records.reduce((a, b) => a + b.fluency_score, 0) / records.length : 0;

  return (
    <div>
      <div className="hero-hud">
        <div className="status-pill">
          <span className="pulse-dot" />
          Candidate Telemetry Vault
        </div>
        <h1 className="hero-title">📊 {user?.full_name} — Performance History</h1>
        <p className="hero-sub">
          Track historical technical scores, cognitive focus, fluency trends, and growth across Interview Sarthi sessions.
        </p>
      </div>

      {loading ? (
        <div className="glass-card">Loading telemetry records...</div>
      ) : records.length === 0 ? (
        <div className="glass-card">
          <h3 style={{ color: "#38BDF8", marginBottom: 8 }}>No Completed Sessions Yet</h3>
          <p style={{ color: "#94A3B8", margin: 0 }}>
            Complete an assessment in <b>🎯 Guided Interview</b> to populate your historical analytics and score trends.
          </p>
        </div>
      ) : (
        <>
          <div className="metric-grid">
            <div className="metric-card">
              <div className="metric-label">Completed Runs</div>
              <div className="metric-val">{records.length}</div>
            </div>
            <div className="metric-card">
              <div className="metric-label">Best Technical</div>
              <div className="metric-val">{bestTech.toFixed(1)}%</div>
            </div>
            <div className="metric-card">
              <div className="metric-label">Avg Focus</div>
              <div className="metric-val">{avgFocus.toFixed(1)}%</div>
            </div>
            <div className="metric-card">
              <div className="metric-label">Avg Fluency</div>
              <div className="metric-val">{avgFluency.toFixed(1)}%</div>
            </div>
          </div>

          <div className="glass-card" style={{ marginBottom: 18 }}>
            <h3 style={{ marginBottom: 12 }}>🗂️ Assessment Log</h3>
            <table className="data-table">
              <thead>
                <tr>
                  <th>Date</th>
                  <th>Role</th>
                  <th>Track</th>
                  <th>Rounds</th>
                  <th>Technical</th>
                  <th>Focus</th>
                  <th>Fluency</th>
                  <th>ATS</th>
                </tr>
              </thead>
              <tbody>
                {records.map((r) => (
                  <tr key={r.id}>
                    <td className="mono">{r.created_at}</td>
                    <td>{r.target_role}</td>
                    <td>{r.track}</td>
                    <td>{r.rounds_count}</td>
                    <td style={{ color: "#00E5FF", fontWeight: 700 }}>{r.tech_score}%</td>
                    <td>{r.focus_score}%</td>
                    <td>{r.fluency_score}%</td>
                    <td>{r.ats_score}%</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </>
      )}
    </div>
  );
}
