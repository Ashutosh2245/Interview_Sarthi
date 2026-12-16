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

**Interview Sarthi** is a full-stack **React 19 + FastAPI** AI Technical Interviewer, **645+ DSA & Domain Question Engine**, Real-Time Multi-Language Live Compiler, and Google OAuth Platform — ready for **Render** and **Hugging Face Spaces**.

## Environment Variables

- `GROQ_API_KEY`: Your Groq API key (auto-discovers available chat models on your account such as `openai/gpt-oss-120b` / `qwen/qwen3.8-27b`).
- `GOOGLE_CLIENT_ID`: Google OAuth 2.0 Web Client ID (for **Continue with Google**). In Google Cloud Console → *Authorized JavaScript origins*, add:
  - `http://localhost:7860` (local)
  - `https://<your-app>.onrender.com` (Render)
  - `https://<your-space>.hf.space` (Hugging Face Spaces direct URL)

## Deploy on Render

1. Connect your repository on Render → **New Blueprint** (uses `render.yaml`) or **Web Service**.
2. Add `GROQ_API_KEY` and `GOOGLE_CLIENT_ID` under **Environment**.
3. Render automatically builds `frontend/dist` and starts `uvicorn server:app --host 0.0.0.0 --port $PORT`.

## Deploy on Hugging Face Spaces

1. Create a new Space with **Docker** SDK (`Blank`).
2. Push this repo (the YAML header above configures `sdk: docker` and `app_port: 7860`, built by `Dockerfile`).
3. Add `GROQ_API_KEY` and `GOOGLE_CLIENT_ID` under **Settings → Variables and secrets**.

## Run Locally

```powershell
cd frontend
npm install
npm run build
cd ..
.\venv\Scripts\python.exe server.py
# Open http://localhost:7860
```
