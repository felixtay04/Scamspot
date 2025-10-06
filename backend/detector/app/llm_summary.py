from __future__ import annotations
import os
from typing import Optional, List
from functools import lru_cache
import google.generativeai as genai

DEFAULT_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.0-flash-exp")
DEBUG = os.getenv("LLM_DEBUG", "0") == "1"


def _log(*a):
    if DEBUG:
        print("[LLM]", *a)


@lru_cache(maxsize=2)
def _configure_client(key: str) -> None:
    """
    Configure the global genai client with the given API key.
    Cached by key to avoid repeated configuration.
    """
    if key.startswith("echo "):
        key = key[5:]
    _log("configure_client: key_present=", bool(key))
    if key:
        genai.configure(api_key=key)


def _get_client() -> bool:
    """
    Returns True if client is configured, False if no key.
    """
    key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") or ""
    if not key:
        return False
    _configure_client(key)
    return True


def explain_summary(
    *,
    text: str,
    label: str,
    confidence: float,
    top_tokens: Optional[List[str]] = None,
    model: str = DEFAULT_MODEL,
    timeout_s: float = 20.0,
    temperature: float = 0.2,
) -> Optional[str]:
    """
    Return a short explanation or None. Safe if key missing or API errors.
    """
    if not _get_client():
        _log("no client (missing API key?)")
        return None

    top_tokens = top_tokens or []
    prompt = (
        "Summarise in 2 short sentences using plain, non-technical language, "
        "why this message may be a scam (or not) based ONLY on the info below.\n\n"
        f"Label: {label}\nConfidence: {confidence:.2f}\n"
        f"Top tokens: {', '.join(top_tokens[:8]) or '—'}\n\n"
        f"Message:\n{text[:2000]}"
    )
    _log("model=", model, "prompt_len=", len(prompt))

    try:
        # Use the simpler API that works across versions
        model_instance = genai.GenerativeModel(model)
        
        generation_config = {
            "temperature": temperature,
            "max_output_tokens": 200,
        }
        
        safety_settings = [
            {
                "category": "HARM_CATEGORY_HARASSMENT",
                "threshold": "BLOCK_ONLY_HIGH"
            },
            {
                "category": "HARM_CATEGORY_HATE_SPEECH",
                "threshold": "BLOCK_ONLY_HIGH"
            },
        ]

        resp = model_instance.generate_content(
            prompt,
            generation_config=generation_config,
            safety_settings=safety_settings,
        )

        out = (getattr(resp, "text", "") or "").strip()
        
        if not out:
            # Defensive: dig into candidates/parts
            for cand in getattr(resp, "candidates", []) or []:
                content = getattr(cand, "content", None)
                for part in getattr(content, "parts", []) or []:
                    t = getattr(part, "text", "") or ""
                    if t.strip():
                        out = t.strip()
                        break
                if out:
                    break

        if not out:
            _log("empty response (possibly safety block or empty text)")
            return None

        _log("resp_len=", len(out))
        return out

    except Exception as e:
        _log("error:", repr(e))
        import traceback
        _log("traceback:", traceback.format_exc())
        return None