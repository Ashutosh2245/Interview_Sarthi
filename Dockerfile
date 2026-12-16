# Stage 1: Build React Vite Frontend
FROM node:22-slim AS frontend-builder
WORKDIR /app/frontend
COPY frontend/package*.json ./
RUN npm install
COPY frontend/ ./
RUN npm run build

# Stage 2: FastAPI Backend + Multi-Language Compiler + Static SPA
FROM python:3.12-slim
WORKDIR /app

# Install Node.js & g++ so Live Compiler supports Python, JS, C++, and SQLite in the container
RUN apt-get update && apt-get install -y --no-install-recommends \
    nodejs \
    g++ \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

COPY . .
COPY --from=frontend-builder /app/frontend/dist ./frontend/dist

# Hugging Face Spaces uses port 7860; Render injects $PORT
ENV PORT=7860
EXPOSE 7860

CMD ["sh", "-c", "uvicorn server:app --host 0.0.0.0 --port ${PORT:-7860}"]
