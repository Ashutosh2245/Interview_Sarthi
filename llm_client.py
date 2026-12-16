import logging
import os
import time
from typing import Dict, List, Optional
from groq import Groq

logger = logging.getLogger(__name__)

# Ordered preference list; dynamically filtered against client.models.list()
PREFERRED_MODELS = [
    "openai/gpt-oss-120b",
    "qwen/qwen3.8-27b",
    "openai/gpt-oss-20b",
    "llama-3.3-70b-versatile",
    "llama-3.1-70b-versatile",
    "llama-3.1-8b-instant",
]

EXCLUDED_TOKENS = (
    "whisper",
    "orpheus",
    "prompt-guard",
    "safeguard",
    "guard",
    "tts",
    "embed",
)

# Simple in-memory cache per API key suffix (expires after 10 minutes)
_MODEL_CACHE: Dict[str, Dict[str, object]] = {}


def _is_chat_model(model_id: str) -> bool:
    low = model_id.lower()
    return not any(tok in low for tok in EXCLUDED_TOKENS)


def get_ranked_chat_models(client: Groq, api_key: str) -> List[str]:
    """Discovers active chat models on the Groq key and ranks them by capability."""
    forced = os.getenv("GROQ_MODEL", "").strip()
    cache_key = api_key[-8:] if api_key else "default"
    cached = _MODEL_CACHE.get(cache_key)
    if cached and (time.time() - cached["ts"] < 600):
        ranked = list(cached["models"])
        return ([forced] + [m for m in ranked if m != forced]) if forced else ranked

    available: List[str] = []
    try:
        models_resp = client.models.list()
        available = [m.id for m in models_resp.data if _is_chat_model(m.id)]
    except Exception as exc:
        logger.warning(f"Failed listing Groq models, using defaults: {exc}")

    if not available:
        ranked = list(PREFERRED_MODELS)
    else:
        ranked = [m for m in PREFERRED_MODELS if m in available]
        for m in sorted(available):
            if m not in ranked:
                ranked.append(m)

    _MODEL_CACHE[cache_key] = {"ts": time.time(), "models": ranked}
    return ([forced] + [m for m in ranked if m != forced]) if forced else ranked


def chat_completion(
    api_key: str,
    messages: List[Dict[str, str]],
    temperature: float = 0.4,
    max_tokens: int = 900,
) -> str:
    """Executes a Groq chat completion with automatic live-model discovery and fallback."""
    if not api_key:
        raise ValueError("GROQ_API_KEY is not configured.")

    client = Groq(api_key=api_key)
    candidates = get_ranked_chat_models(client, api_key)
    last_err: Optional[Exception] = None

    for model_id in candidates[:4]:
        try:
            resp = client.chat.completions.create(
                model=model_id,
                messages=messages,
                temperature=temperature,
                max_tokens=max_tokens,
            )
            content = resp.choices[0].message.content or ""
            if content.strip():
                return content
        except Exception as exc:
            last_err = exc
            err_str = str(exc).lower()
            if "model_not_found" in err_str or "404" in err_str or "decommissioned" in err_str:
                logger.warning(f"Model {model_id} unavailable ({exc}), trying next fallback...")
                continue
            raise

    raise RuntimeError(f"All candidate Groq models failed: {last_err}")
