# app/llm_summary.py
from __future__ import annotations
import os
from typing import Optional, List
from functools import lru_cache
from google import genai
from google.genai import types as gt

DEFAULT_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
DEBUG = os.getenv("LLM_DEBUG", "0") == "1"


def _log(*a):
    if DEBUG:
        print("[LLM]", *a)


@lru_cache(maxsize=2)
def _build_client(key: str) -> Optional[genai.Client]:
    # Cache by key value to avoid missing key
    if key.startswith("echo "): 
        key = key[5:]
    _log("build_client: key_present=", bool(key))
    return genai.Client(api_key=key) if key else None


def _get_client() -> Optional[genai.Client]:
    key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY") or ""
    return _build_client(key)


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
    client = _get_client()
    if client is None:
        _log("no client (missing API key?)")
        return None

    top_tokens = top_tokens or []
    prompt = (
        "Summarise in 2 short sentences using plain, non-technical language, why this message may be a scam (or not) "
        "based ONLY on the info below.\n\n"
        f"Label: {label}\nConfidence: {confidence:.2f}\n"
        f"Top tokens: {', '.join(top_tokens[:8]) or '—'}\n\n"
        f"Message:\n{text[:2000]}"
    )
    _log("model=", model, "prompt_len=", len(prompt))

    try:
        contents = [
            gt.Content(role="user", parts=[gt.Part.from_text(text=prompt)])
        ]

        cfg = gt.GenerateContentConfig(
            temperature=temperature,
            safety_settings=[
                gt.SafetySetting(category="HARM_CATEGORY_HARASSMENT", threshold="BLOCK_ONLY_HIGH"),
                gt.SafetySetting(category="HARM_CATEGORY_HATE_SPEECH", threshold="BLOCK_ONLY_HIGH"),
            ],
            # Per-request timeout (ms). Alternatively, set this on the Client.
            http_options=gt.HttpOptions(timeout=int(timeout_s * 1000)),
        )

        resp = client.models.generate_content(
            model=model,
            contents=contents,
            config=cfg,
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
        return None
