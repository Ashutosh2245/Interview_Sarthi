import React, { useEffect, useRef, useState } from "react";
import { createRoot } from "react-dom/client";

const CODE_GLYPHS = [
  "O(log n)",
  "dp[i][j]",
  "DFS()",
  "BFS()",
  "SELECT *",
  "async/await",
  "TreeNode",
  "HashMap",
  "QuickSort",
  "REST API",
  "0x7F",
  "λ =>",
  "JWT",
  "Docker",
  "K8s",
];

function getParentBody() {
  try {
    if (window.parent && window.parent !== window && window.parent.document) {
      return window.parent.document;
    }
  } catch (_) {
    return null;
  }
  return null;
}

function HeavyCanvasEngine({ mode }) {
  useEffect(() => {
    const parentDoc = getParentBody();
    const targetDoc = parentDoc || document;

    // Inject transparency rules so parent Streamlit surface lets the React canvas shine through
    let styleEl = targetDoc.getElementById("sarthi-react-bg-styles");
    if (!styleEl) {
      styleEl = targetDoc.createElement("style");
      styleEl.id = "sarthi-react-bg-styles";
      styleEl.textContent = `
        #sarthi-react-bg-canvas {
          position: fixed;
          inset: 0;
          width: 100vw;
          height: 100vh;
          z-index: 0;
          pointer-events: none;
          background: radial-gradient(circle at 20% 20%, #0b1633 0%, #050814 55%, #02040a 100%);
        }
        .stApp, [data-testid="stAppViewContainer"] {
          background: transparent !important;
        }
        [data-testid="stAppViewContainer"] > section.main,
        [data-testid="stHeader"] {
          position: relative;
          z-index: 1;
        }
        [data-testid="stHeader"] {
          background: rgba(5, 8, 20, 0.45) !important;
          backdrop-filter: blur(10px);
        }
      `;
      targetDoc.head.appendChild(styleEl);
    }

    let canvas = targetDoc.getElementById("sarthi-react-bg-canvas");
    if (!canvas) {
      canvas = targetDoc.createElement("canvas");
      canvas.id = "sarthi-react-bg-canvas";
      targetDoc.body.prepend(canvas);
    }

    const ctx = canvas.getContext("2d");
    let animId = 0;
    let width = (canvas.width = targetDoc.defaultView.innerWidth || window.innerWidth);
    let height = (canvas.height = targetDoc.defaultView.innerHeight || window.innerHeight);

    const mouse = { x: width * 0.5, y: height * 0.4, active: false };

    const onResize = () => {
      width = canvas.width = targetDoc.defaultView.innerWidth || window.innerWidth;
      height = canvas.height = targetDoc.defaultView.innerHeight || window.innerHeight;
    };
    const onMouseMove = (e) => {
      mouse.x = e.clientX;
      mouse.y = e.clientY;
      mouse.active = true;
    };
    const onMouseLeave = () => {
      mouse.active = false;
    };

    targetDoc.defaultView.addEventListener("resize", onResize);
    targetDoc.addEventListener("mousemove", onMouseMove);
    targetDoc.addEventListener("mouseleave", onMouseLeave);

    // Particle Constellation State
    const nodeCount = Math.min(115, Math.max(65, Math.floor((width * height) / 15000)));
    const nodes = Array.from({ length: nodeCount }, (_, i) => ({
      x: Math.random() * width,
      y: Math.random() * height,
      vx: (Math.random() - 0.5) * 0.75,
      vy: (Math.random() - 0.5) * 0.75,
      r: 1.5 + Math.random() * 2.4,
      hue: i % 5 === 0 ? "#F59E0B" : i % 3 === 0 ? "#818CF8" : "#00E5FF",
      pulse: Math.random() * Math.PI * 2,
    }));

    // Floating DSA / Domain Glyphs
    const glyphs = Array.from({ length: 18 }, (_, i) => ({
      text: CODE_GLYPHS[i % CODE_GLYPHS.length],
      x: Math.random() * width,
      y: Math.random() * height,
      vy: -0.22 - Math.random() * 0.32,
      alpha: 0.12 + Math.random() * 0.18,
      size: 11 + (i % 4) * 2,
    }));

    // Matrix Rain Columns
    const colWidth = 22;
    const cols = Math.ceil(width / colWidth) + 2;
    const drops = Array.from({ length: cols }, () => Math.random() * -40);
    const matrixChars = "01アイウエオλΣΩ{}[]<>/=*+-";

    let tick = 0;

    const drawPerspectiveGrid = (t) => {
      const horizonY = height * 0.58;
      ctx.save();
      ctx.strokeStyle = "rgba(0, 229, 255, 0.08)";
      ctx.lineWidth = 1;
      // Horizontal receding lines
      for (let i = 0; i < 14; i++) {
        const prog = ((i / 14) + ((t * 0.003) % (1 / 14))) % 1;
        const y = horizonY + Math.pow(prog, 2.1) * (height - horizonY);
        ctx.beginPath();
        ctx.moveTo(0, y);
        ctx.lineTo(width, y);
        ctx.stroke();
      }
      // Radial vanishing lines
      const vanishX = width * 0.5;
      for (let j = -10; j <= 10; j++) {
        ctx.beginPath();
        ctx.moveTo(vanishX + j * 30, horizonY);
        ctx.lineTo(vanishX + j * 190, height);
        ctx.stroke();
      }
      ctx.restore();
    };

    const renderFrame = () => {
      tick += 1;

      if (mode === "matrix") {
        ctx.fillStyle = "rgba(4, 7, 18, 0.16)";
        ctx.fillRect(0, 0, width, height);
        ctx.font = "14px 'JetBrains Mono', monospace";
        for (let i = 0; i < drops.length; i++) {
          const ch = matrixChars[Math.floor(Math.random() * matrixChars.length)];
          const x = i * colWidth;
          const y = drops[i] * 20;
          ctx.fillStyle = i % 7 === 0 ? "rgba(245, 158, 11, 0.65)" : i % 3 === 0 ? "rgba(129, 140, 248, 0.6)" : "rgba(0, 229, 255, 0.62)";
          ctx.fillText(ch, x, y);
          if (y > height && Math.random() > 0.975) {
            drops[i] = 0;
          }
          drops[i] += 0.72;
        }
      } else if (mode === "aurora") {
        ctx.fillStyle = "rgba(5, 8, 20, 0.25)";
        ctx.fillRect(0, 0, width, height);

        // Flowing Quantum Sine Ribbons
        const palettes = [
          "rgba(0, 229, 255, 0.26)",
          "rgba(99, 102, 241, 0.24)",
          "rgba(245, 158, 11, 0.18)",
        ];
        for (let r = 0; r < 3; r++) {
          ctx.beginPath();
          for (let x = 0; x <= width; x += 18) {
            const y =
              height * (0.35 + r * 0.18) +
              Math.sin(x * 0.004 + tick * 0.02 + r * 1.4) * 58 +
              Math.cos(x * 0.009 - tick * 0.015) * 26;
            if (x === 0) ctx.moveTo(x, y);
            else ctx.lineTo(x, y);
          }
          ctx.strokeStyle = palettes[r];
          ctx.lineWidth = 2.5;
          ctx.stroke();
        }
        // Subtle drifting stars
        nodes.forEach((n) => {
          n.x = (n.x + n.vx * 0.6 + width) % width;
          n.y = (n.y + n.vy * 0.6 + height) % height;
          ctx.beginPath();
          ctx.arc(n.x, n.y, n.r * 0.85, 0, Math.PI * 2);
          ctx.fillStyle = n.hue;
          ctx.fill();
        });
      } else {
        // Neural Constellation + Perspective Grid + Floating DSA Glyphs
        ctx.clearRect(0, 0, width, height);
        const bgGrad = ctx.createRadialGradient(
          mouse.active ? mouse.x : width * 0.35,
          mouse.active ? mouse.y : height * 0.3,
          30,
          width * 0.5,
          height * 0.5,
          Math.max(width, height) * 0.85
        );
        bgGrad.addColorStop(0, "rgba(14, 34, 74, 0.55)");
        bgGrad.addColorStop(0.5, "rgba(7, 12, 28, 0.92)");
        bgGrad.addColorStop(1, "rgba(3, 6, 15, 1)");
        ctx.fillStyle = bgGrad;
        ctx.fillRect(0, 0, width, height);

        drawPerspectiveGrid(tick);

        // Floating DSA / Tech Terms
        ctx.save();
        glyphs.forEach((g) => {
          g.y += g.vy;
          if (g.y < -30) {
            g.y = height + 30;
            g.x = Math.random() * width;
          }
          ctx.font = `600 ${g.size}px 'JetBrains Mono', monospace`;
          ctx.fillStyle = `rgba(125, 211, 252, ${g.alpha})`;
          ctx.fillText(g.text, g.x, g.y);
        });
        ctx.restore();

        // Update and draw neural nodes
        for (let i = 0; i < nodes.length; i++) {
          const n = nodes[i];
          n.pulse += 0.04;
          if (mouse.active) {
            const dx = n.x - mouse.x;
            const dy = n.y - mouse.y;
            const dist = Math.hypot(dx, dy);
            if (dist < 150 && dist > 1) {
              const force = (150 - dist) / 150;
              n.vx += (dx / dist) * force * 0.14;
              n.vy += (dy / dist) * force * 0.14;
            }
          }
          n.vx *= 0.985;
          n.vy *= 0.985;
          if (Math.abs(n.vx) < 0.18) n.vx += (Math.random() - 0.5) * 0.06;
          if (Math.abs(n.vy) < 0.18) n.vy += (Math.random() - 0.5) * 0.06;

          n.x += n.vx;
          n.y += n.vy;
          if (n.x < 0 || n.x > width) n.vx *= -1;
          if (n.y < 0 || n.y > height) n.vy *= -1;

          // Synaptic Links
          for (let j = i + 1; j < nodes.length; j++) {
            const m = nodes[j];
            const dist = Math.hypot(n.x - m.x, n.y - m.y);
            if (dist < 145) {
              const alpha = (1 - dist / 145) * 0.34;
              ctx.beginPath();
              ctx.moveTo(n.x, n.y);
              ctx.lineTo(m.x, m.y);
              ctx.strokeStyle = `rgba(0, 229, 255, ${alpha})`;
              ctx.lineWidth = 1;
              ctx.stroke();
            }
          }

          // Node glow
          const rad = n.r + Math.sin(n.pulse) * 0.55;
          ctx.beginPath();
          ctx.arc(n.x, n.y, Math.max(0.8, rad), 0, Math.PI * 2);
          ctx.fillStyle = n.hue;
          ctx.shadowColor = n.hue;
          ctx.shadowBlur = 10;
          ctx.fill();
          ctx.shadowBlur = 0;
        }
      }

      animId = targetDoc.defaultView.requestAnimationFrame(renderFrame);
    };

    animId = targetDoc.defaultView.requestAnimationFrame(renderFrame);

    return () => {
      targetDoc.defaultView.cancelAnimationFrame(animId);
      targetDoc.defaultView.removeEventListener("resize", onResize);
      targetDoc.removeEventListener("mousemove", onMouseMove);
      targetDoc.removeEventListener("mouseleave", onMouseLeave);
    };
  }, [mode]);

  return null;
}

function SarthiReactHUD() {
  const [mode, setMode] = useState("neural");
  const [stats, setStats] = useState({ totalQuestions: 650, codingCount: 20 });

  useEffect(() => {
    const onMessage = (event) => {
      if (event.data && event.data.type === "streamlit:render") {
        const args = event.data.args || {};
        setStats({
          totalQuestions: args.totalQuestions || 650,
          codingCount: args.codingCount || 20,
        });
        if (args.bgMode) {
          setMode(args.bgMode);
        }
        window.parent.postMessage(
          { isStreamlitMessage: true, type: "streamlit:setFrameHeight", height: 58 },
          "*"
        );
      }
    };

    window.addEventListener("message", onMessage);
    window.parent.postMessage(
      { isStreamlitMessage: true, type: "streamlit:componentReady", apiVersion: 1 },
      "*"
    );
    window.parent.postMessage(
      { isStreamlitMessage: true, type: "streamlit:setFrameHeight", height: 58 },
      "*"
    );

    return () => window.removeEventListener("message", onMessage);
  }, []);

  const modes = [
    { id: "neural", label: "⚡ Neural Mesh" },
    { id: "matrix", label: "🟩 Matrix Stream" },
    { id: "aurora", label: "🌌 Quantum Wave" },
  ];

  return (
    <>
      <HeavyCanvasEngine mode={mode} />
      <div
        style={{
          display: "flex",
          alignItems: "center",
          justifyContent: "space-between",
          gap: "12px",
          padding: "8px 16px",
          borderRadius: "14px",
          background: "linear-gradient(90deg, rgba(10,16,35,0.92), rgba(19,29,60,0.90))",
          border: "1px solid rgba(0, 229, 255, 0.32)",
          boxShadow: "0 0 20px rgba(0, 229, 255, 0.14)",
          color: "#E2E8F0",
          fontFamily: "'JetBrains Mono', 'Inter', monospace",
          fontSize: "12px",
        }}
      >
        <div style={{ display: "flex", alignItems: "center", gap: "10px", flexWrap: "wrap" }}>
          <span
            style={{
              display: "inline-flex",
              alignItems: "center",
              gap: "6px",
              color: "#00E5FF",
              fontWeight: 700,
            }}
          >
            ⚛️ REACT 19 CANVAS ENGINE
          </span>
          <span style={{ color: "#64748B" }}>|</span>
          <span style={{ color: "#34D399", fontWeight: 600 }}>
            📚 {stats.totalQuestions}+ DSA & Domain Questions
          </span>
          <span style={{ color: "#64748B" }}>•</span>
          <span style={{ color: "#FCD34D", fontWeight: 600 }}>
            💻 {stats.codingCount}+ Live Coding Challenges
          </span>
        </div>

        <div style={{ display: "flex", alignItems: "center", gap: "6px" }}>
          {modes.map((m) => {
            const active = mode === m.id;
            return (
              <button
                key={m.id}
                onClick={() => setMode(m.id)}
                style={{
                  cursor: "pointer",
                  padding: "5px 10px",
                  borderRadius: "8px",
                  fontSize: "11px",
                  fontWeight: 700,
                  fontFamily: "inherit",
                  border: active ? "1px solid #00E5FF" : "1px solid rgba(148,163,184,0.28)",
                  background: active ? "rgba(0, 229, 255, 0.18)" : "rgba(15, 23, 42, 0.8)",
                  color: active ? "#00E5FF" : "#CBD5E1",
                  transition: "all 0.2s ease",
                }}
              >
                {m.label}
              </button>
            );
          })}
        </div>
      </div>
    </>
  );
}

const rootEl = document.getElementById("root");
if (rootEl) {
  createRoot(rootEl).render(<SarthiReactHUD />);
}
