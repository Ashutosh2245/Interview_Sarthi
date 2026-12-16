---
title: Interview Sarthi
emoji: 🎯
colorFrom: blue
colorTo: indigo
sdk: static
pinned: false
---

# 🎯 Interview Sarthi

**Interview Sarthi** is a full-stack **React 19 + FastAPI** AI Technical Interviewer, **645+ DSA & Domain Question Engine**, Real-Time Multi-Language Live Compiler, and Google OAuth Platform.

## 100% Free Cloud Hosting Architecture

1. **Render (Free Web Service)** — Hosts the FastAPI backend (`server.py`, Live Compiler, Groq AI, Google OAuth verification, SQLite, and built React SPA):
   - Connect repo via `render.yaml` (or Web Service).
   - Set environment variables: `GROQ_API_KEY`, `GOOGLE_CLIENT_ID`.
2. **Hugging Face Spaces (Free `sdk: static`)** — Serves the built React frontend (`index.html` + `assets/`) for free via HF CDN and connects to your Render API URL.

## Run Locally

```powershell
cd frontend
npm install
npm run build
cd ..
.\venv\Scripts\python.exe server.py
# Open http://localhost:7860
```
