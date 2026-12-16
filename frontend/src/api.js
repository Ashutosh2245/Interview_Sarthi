const DEFAULT_REMOTE_API = "https://interview-sarthi-r0w5.onrender.com";

export function getApiBase() {
  if (import.meta.env.VITE_API_BASE) {
    return import.meta.env.VITE_API_BASE.replace(/\/+$/, "");
  }
  const saved = localStorage.getItem("sarthi_api_base");
  if (saved && saved.trim()) return saved.trim().replace(/\/+$/, "");
  if (typeof window !== "undefined" && window.location.hostname.endsWith(".hf.space")) {
    return DEFAULT_REMOTE_API;
  }
  return "";
}

export function setApiBase(url) {
  const clean = (url || "").trim().replace(/\/+$/, "");
  if (clean) localStorage.setItem("sarthi_api_base", clean);
  else localStorage.removeItem("sarthi_api_base");
}

function getHeaders(isJson = true) {
  const headers = {};
  if (isJson) headers["Content-Type"] = "application/json";
  const customKey = localStorage.getItem("sarthi_groq_key");
  if (customKey) headers["X-Groq-Api-Key"] = customKey;
  return headers;
}

async function request(path, options = {}) {
  const res = await fetch(`${getApiBase()}${path}`, options);
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(data.detail || data.message || `Request failed (${res.status})`);
  }
  return data;
}

export const api = {
  health: () => request("/api/health"),
  register: (payload) =>
    request("/api/auth/register", { method: "POST", headers: getHeaders(), body: JSON.stringify(payload) }),
  login: (payload) =>
    request("/api/auth/login", { method: "POST", headers: getHeaders(), body: JSON.stringify(payload) }),
  demoLogin: () => request("/api/auth/demo", { method: "POST", headers: getHeaders() }),
  googleConfig: () => request("/api/auth/google/config"),
  googleLogin: (payload) =>
    request("/api/auth/google", { method: "POST", headers: getHeaders(), body: JSON.stringify(payload) }),
  getHistory: (userId) => request(`/api/history/${userId}`),
  saveHistory: (payload) =>
    request("/api/history", { method: "POST", headers: getHeaders(), body: JSON.stringify(payload) }),
  uploadResumeAts: async (file, targetRole) => {
    const fd = new FormData();
    fd.append("file", file);
    fd.append("target_role", targetRole);
    return request("/api/resume/ats", {
      method: "POST",
      headers: getHeaders(false),
      body: fd,
    });
  },
  getQuestionBank: () => request("/api/questions/bank"),
  generateQuestions: (payload) =>
    request("/api/questions/generate", { method: "POST", headers: getHeaders(), body: JSON.stringify(payload) }),
  drawRandomQuestions: (payload) =>
    request("/api/questions/random", { method: "POST", headers: getHeaders(), body: JSON.stringify(payload) }),
  addCustomQuestion: (payload) =>
    request("/api/questions/custom", { method: "POST", headers: getHeaders(), body: JSON.stringify(payload) }),
  deleteCustomQuestion: (role, questionText) =>
    request(`/api/questions/custom?role=${encodeURIComponent(role)}&question_text=${encodeURIComponent(questionText)}`, {
      method: "DELETE",
    }),
  addCustomCoding: (payload) =>
    request("/api/coding/custom", { method: "POST", headers: getHeaders(), body: JSON.stringify(payload) }),
  runCode: (payload) =>
    request("/api/compiler/run", { method: "POST", headers: getHeaders(), body: JSON.stringify(payload) }),
  runTests: (payload) =>
    request("/api/compiler/test", { method: "POST", headers: getHeaders(), body: JSON.stringify(payload) }),
  aiCopilot: (payload) =>
    request("/api/compiler/ai-copilot", { method: "POST", headers: getHeaders(), body: JSON.stringify(payload) }),
  generateAiProblem: (payload) =>
    request("/api/compiler/ai-problem", { method: "POST", headers: getHeaders(), body: JSON.stringify(payload) }),
  evaluateAnswer: (payload) =>
    request("/api/interview/evaluate", { method: "POST", headers: getHeaders(), body: JSON.stringify(payload) }),
};
