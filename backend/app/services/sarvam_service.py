"""
Sarvam AI: language detection and translation (multilingual support).
Uses SARVAM_API_KEY from env; optional - if missing, text is treated as English.
"""
import os
import logging
from typing import Any

import httpx

logger = logging.getLogger(__name__)

SARVAM_BASE = "https://api.sarvam.ai"
LID_URL = f"{SARVAM_BASE}/text-lid"
TRANSLATE_URL = f"{SARVAM_BASE}/translate"
TIMEOUT = 5.0


def _headers() -> dict[str, str]:
    key = os.getenv("SARVAM_API_KEY", "").strip()
    if not key:
        return {}
    return {"api-subscription-key": key, "Content-Type": "application/json"}


def detect_language(text: str) -> str | None:
    """
    Detect language of text. Returns language_code (e.g. en-IN, hi-IN) or None if API unavailable.
    """
    if not (text and text.strip()):
        return "en-IN"
    headers = _headers()
    if not headers:
        return "en-IN"
    try:
        with httpx.Client(timeout=TIMEOUT) as client:
            r = client.post(LID_URL, json={"input": text[:1000]}, headers=headers)
            r.raise_for_status()
            data: dict[str, Any] = r.json()
            return (data.get("language_code") or "en-IN") if isinstance(data.get("language_code"), str) else "en-IN"
    except Exception as e:
        logger.warning("Sarvam LID failed: %s", e)
        return "en-IN"


def translate_to_english(text: str, source_language_code: str | None = None) -> str:
    """
    Translate text to English. If Sarvam unavailable or source is already en-IN, returns original.
    """
    if not (text and text.strip()):
        return text
    headers = _headers()
    if not headers:
        return text
    source = source_language_code or "auto"
    if source == "en-IN":
        return text
    try:
        with httpx.Client(timeout=TIMEOUT) as client:
            r = client.post(
                TRANSLATE_URL,
                json={
                    "input": text[:1000],
                    "source_language_code": source,
                    "target_language_code": "en-IN",
                },
                headers=headers,
            )
            r.raise_for_status()
            data: dict[str, Any] = r.json()
            out = data.get("translated_text") or data.get("output") or text
            return out if isinstance(out, str) else text
    except Exception as e:
        logger.warning("Sarvam translate failed: %s", e)
        return text
