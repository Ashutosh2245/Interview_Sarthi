# 🎯 Interview Sarthi

**Interview Sarthi** is an AI-powered Technical Screening, Real-Time Live Coding, and Behavioral Proctoring platform built with Streamlit, Groq Llama 3.3, OpenCV, and multi-language live compilation.

## Key Features

- **Guided Interview Pipeline (`🎯 Guided Interview`)**:
  - **ATS Resume Gateway**: Parses PDF resumes and scores alignment against target roles.
  - **Flexible Tracks**: Hybrid (Verbal + Live Coding), Technical Verbal Only, or Live Coding Assessment Only.
  - **Customizable Question Options**: Choose AI Personalized (Resume + Role), Curated Question Bank, or Custom Queued Questions, plus Difficulty, Round Count, and Timer settings.
  - **Simultaneous Voice + AI Proctoring** (with a **Typed Response** quiet mode fallback).
- **Live Coding Studio (`💻 Live Coding Studio`)**:
  - Real-time execution across **Python**, **JavaScript (Node.js)**, **Java**, **C++**, and **SQL (SQLite3)** with custom `stdin`, execution latency metrics, and automated test-case verification.
  - **Sarthi AI Copilot**: Progressive hints, error debugging, complexity analysis (`Time`/`Space`), and AI-generated coding problems.
- **Question Studio (`📚 Question Studio`)**:
  - Browse, search, add, or delete role-based technical questions (`questions.json`) and custom coding challenges (`coding_problems.json`).
- **360° Performance Audit Dashboard**:
  - Real-time Competency Radar, Round-by-Round telemetry, Vocal Fluency analysis, and downloadable Markdown reports.

## Running Locally

```bash
venv\Scripts\streamlit.exe run app.py
```
