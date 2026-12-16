---
title: Interview Sarthi
emoji: 🎯
colorFrom: blue
colorTo: indigo
sdk: docker
pinned: false
app_port: 7860
---

# 🎯 Interview Sarthi

**Interview Sarthi** is a full-stack **React 19 + FastAPI** AI Technical Interviewer, **645+ DSA & Domain Question Engine**, Real-Time Multi-Language Live Compiler, and Behavioral Telemetry Platform — ready for **Vercel**, **Hugging Face Spaces**, **Render**, and local runs.

## Key Capabilities

- **🔐 Candidate Authentication & Telemetry Vault**: SQLite-backed registration, PBKDF2-HMAC-SHA256 login, 1-click Demo Sandbox access, and persisted score history.
- **⚛️ React 19 Heavy Animated Canvas Engine**: 60 FPS interactive Neural Mesh, Matrix Stream, and Quantum Wave background modes.
- **📚 645+ DSA & Domain Question Bank**: 235+ DSA questions across 7 topics + 410+ Domain questions across 14 engineering tracks, plus custom verbal & coding builders and instant randomization.
- **💻 Real-Time Live Coding Studio**: Execute Python, JavaScript (Node.js), Java, C++, and SQL (SQLite3) with custom `stdin`, automated test-case grading, and Groq Llama 3.3 Complexity Copilot.
- **🎯 Guided Interview Pipeline**: Resume PDF ATS scanner, browser WebRTC camera & Web Speech voice capture (plus quiet text fallback), live coding rounds, 360° SVG Competency Radar, and downloadable Markdown reports.

## Run Locally

```bash
# 1. Build React frontend (once, or whenever frontend changes)
cd frontend
npm install
npm run build
cd ..

# 2. Start unified Interview Sarthi server (serves React UI + FastAPI /api)
.\venv\Scripts\python.exe server.py
# Open http://localhost:7860
```

## Deploy

- **Vercel**: Configured via `vercel.json` (Vercel Services Beta: React Vite frontend + FastAPI `server:app` backend).
- **Hugging Face Spaces**: Push repository to a Docker Space (`sdk: docker`, `app_port: 7860` via `Dockerfile`).
- **Render**: Connect repo with `render.yaml` (or Docker) and set `GROQ_API_KEY`.
