import { useEffect, useRef } from "react";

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

export default function CyberBackground({ mode = "neural" }) {
  const canvasRef = useRef(null);

  useEffect(() => {
    const canvas = canvasRef.current;
    if (!canvas) return;
    const ctx = canvas.getContext("2d");

    let animId = 0;
    let width = (canvas.width = window.innerWidth);
    let height = (canvas.height = window.innerHeight);

    const mouse = { x: width * 0.5, y: height * 0.4, active: false };

    const onResize = () => {
      width = canvas.width = window.innerWidth;
      height = canvas.height = window.innerHeight;
    };
    const onMouseMove = (e) => {
      mouse.x = e.clientX;
      mouse.y = e.clientY;
      mouse.active = true;
    };
    const onMouseLeave = () => {
      mouse.active = false;
    };

    window.addEventListener("resize", onResize);
    window.addEventListener("mousemove", onMouseMove);
    window.addEventListener("mouseleave", onMouseLeave);

    const nodeCount = Math.min(115, Math.max(65, Math.floor((width * height) / 15000)));
    const nodes = Array.from({ length: nodeCount }, (_, i) => ({
      x: Math.random() * width,
      y: Math.random() * height,
      vx: (Math.random() - 0.5) * 0.75,
      vy: (Math.random() - 0.5) * 0.75,
      r: 1.5 + Math.random() * 2.3,
      hue: i % 5 === 0 ? "#F59E0B" : i % 3 === 0 ? "#818CF8" : "#00E5FF",
      pulse: Math.random() * Math.PI * 2,
    }));

    const glyphs = Array.from({ length: 18 }, (_, i) => ({
      text: CODE_GLYPHS[i % CODE_GLYPHS.length],
      x: Math.random() * width,
      y: Math.random() * height,
      vy: -0.24 - Math.random() * 0.34,
      alpha: 0.12 + Math.random() * 0.16,
      size: 11 + (i % 4) * 2,
    }));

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
      for (let i = 0; i < 14; i++) {
        const prog = (i / 14 + ((t * 0.003) % (1 / 14))) % 1;
        const y = horizonY + Math.pow(prog, 2.1) * (height - horizonY);
        ctx.beginPath();
        ctx.moveTo(0, y);
        ctx.lineTo(width, y);
        ctx.stroke();
      }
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
          ctx.fillStyle =
            i % 7 === 0
              ? "rgba(245, 158, 11, 0.65)"
              : i % 3 === 0
                ? "rgba(129, 140, 248, 0.6)"
                : "rgba(0, 229, 255, 0.62)";
          ctx.fillText(ch, x, y);
          if (y > height && Math.random() > 0.975) drops[i] = 0;
          drops[i] += 0.72;
        }
      } else if (mode === "aurora") {
        ctx.fillStyle = "rgba(5, 8, 20, 0.25)";
        ctx.fillRect(0, 0, width, height);
        const palettes = [
          "rgba(0, 229, 255, 0.28)",
          "rgba(99, 102, 241, 0.25)",
          "rgba(245, 158, 11, 0.20)",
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
        nodes.forEach((n) => {
          n.x = (n.x + n.vx * 0.6 + width) % width;
          n.y = (n.y + n.vy * 0.6 + height) % height;
          ctx.beginPath();
          ctx.arc(n.x, n.y, n.r * 0.85, 0, Math.PI * 2);
          ctx.fillStyle = n.hue;
          ctx.fill();
        });
      } else {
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

          for (let j = i + 1; j < nodes.length; j++) {
            const m = nodes[j];
            const dist = Math.hypot(n.x - m.x, n.y - m.y);
            if (dist < 145) {
              ctx.beginPath();
              ctx.moveTo(n.x, n.y);
              ctx.lineTo(m.x, m.y);
              ctx.strokeStyle = `rgba(0, 229, 255, ${(1 - dist / 145) * 0.34})`;
              ctx.lineWidth = 1;
              ctx.stroke();
            }
          }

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

      animId = window.requestAnimationFrame(renderFrame);
    };

    animId = window.requestAnimationFrame(renderFrame);

    return () => {
      window.cancelAnimationFrame(animId);
      window.removeEventListener("resize", onResize);
      window.removeEventListener("mousemove", onMouseMove);
      window.removeEventListener("mouseleave", onMouseLeave);
    };
  }, [mode]);

  return (
    <canvas
      ref={canvasRef}
      style={{
        position: "fixed",
        inset: 0,
        width: "100vw",
        height: "100vh",
        zIndex: 0,
        pointerEvents: "none",
      }}
    />
  );
}
