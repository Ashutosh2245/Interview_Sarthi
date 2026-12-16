---
title: Interview Sarthi
emoji: 🎯
colorFrom: blue
colorTo: indigo
sdk: static
app_build_command: cd frontend && npm install && npm run build
app_file: frontend/dist/index.html
pinned: false
---

# 🎯 Interview Sarthi

**Interview Sarthi** is a full-stack **React 19 + FastAPI** AI Technical Interviewer, **645+ DSA & Domain Question Engine**, Real-Time Multi-Language Live Compiler, and Google OAuth Platform.

## 100% Free Cloud Hosting Architecture

1. **Render (Free Web Service)** — Hosts the FastAPI backend (`server.py`, Live Compiler, Groq AI, Google OAuth verification, SQLite, and built React SPA):
   - Connect repo via `render.yaml` (or Web Service).
   - Set environment variables: `GROQ_API_KEY`, `GOOGLE_CLIENT_ID`.
2. **Hugging Face Spaces (Free `sdk: static`)** — Serves the React frontend for free via HF CDN:
   - Create a Space with **Static** SDK (`sdk: static`).
   - Add Space variable `VITE_API_BASE=https://<your-render-app>.onrender.com` (or connect your Render URL directly inside the Auth Portal UI).

## Google OAuth Authorized JavaScript Origins

Add your live URLs in Google Cloud Console → *Credentials → OAuth 2.0 Client IDs*:
- `http://localhost:7860`
- `https://<your-render-app>.onrender.com`
- `https://<your-hf-username>-interview-sarthi.hf.space`

## Run Locally

```powershell
cd frontend
npm install
npm run build
cd ..
.\venv\Scripts\python.exe server.py
# Open http://localhost:7860
```
