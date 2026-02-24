"""
Ollama LLM: extract structured trip from chat message (no streaming, 5s timeout).
Uses OLLAMA_URL from env (default http://localhost:11434).
"""
import json
import logging
import os
import re
from typing import Any

import httpx

logger = logging.getLogger(__name__)

OLLAMA_BASE = os.getenv("OLLAMA_URL", "http://localhost:11434").rstrip("/")
GENERATE_URL = f"{OLLAMA_BASE}/api/generate"
TIMEOUT = 5.0
MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")


def generate_trip_from_chat(message: str) -> dict[str, Any]:
    """
    Send message to Ollama, get one non-streaming response, parse for destination/days/budget/interests.
    Returns dict with keys: reply (str), destination, days, budget, people, interests (list).
    On failure returns reply with fallback and empty/zero trip fields.
    """
    prompt = """Extract a travel plan from this message. Reply in one short friendly sentence, then output a JSON object on the next line with exactly these keys: "destination", "days", "budget", "people", "interests".
- destination: one word or short name (e.g. Goa, Kerala, Bangalore). Use lowercase.
- days: number of days (integer).
- budget: number in INR (integer) or 0 if not mentioned.
- people: number of travelers (integer), default 1.
- interests: array of strings (e.g. ["beaches", "food"]).

Message: """
    prompt += (message or "").strip() or "Plan a trip."
    out: dict[str, Any] = {
        "reply": "I couldn't process that. Please try: '3 day Goa trip budget 20000'.",
        "destination": "",
        "days": 0,
        "budget": 0,
        "people": 1,
        "interests": [],
    }
    try:
        with httpx.Client(timeout=TIMEOUT) as client:
            r = client.post(
                GENERATE_URL,
                json={"model": MODEL, "prompt": prompt, "stream": False},
            )
            r.raise_for_status()
            data = r.json()
            response_text = (data.get("response") or "").strip()
            if not response_text:
                return out
            # First line = friendly reply; rest may contain JSON
            lines = [s.strip() for s in response_text.split("\n") if s.strip()]
            if lines:
                out["reply"] = lines[0]
            # Find JSON block (one line or ```json ... ```)
            json_str = None
            for i, line in enumerate(lines):
                if line.startswith("{"):
                    json_str = line
                    break
                if "```json" in line or "```" in line:
                    start = i + 1 if "```" in line else i
                    end = start
                    for j in range(start, len(lines)):
                        if lines[j].strip() == "```":
                            break
                        end = j + 1
                    json_str = "\n".join(lines[start:end])
                    break
            if json_str:
                # Clean trailing commas/extra chars
                json_str = re.sub(r",\s*}", "}", json_str)
                json_str = re.sub(r",\s*]", "]", json_str)
                parsed = json.loads(json_str)
                if isinstance(parsed.get("destination"), str):
                    out["destination"] = parsed["destination"].strip().lower() or "goa"
                if isinstance(parsed.get("days"), (int, float)):
                    out["days"] = max(0, int(parsed["days"]))
                if isinstance(parsed.get("budget"), (int, float)):
                    out["budget"] = max(0, int(parsed["budget"]))
                if isinstance(parsed.get("people"), (int, float)):
                    out["people"] = max(1, int(parsed["people"]))
                if isinstance(parsed.get("interests"), list):
                    out["interests"] = [str(x).strip() for x in parsed["interests"] if str(x).strip()]
    except httpx.ConnectError:
        logger.warning("Ollama not reachable at %s", GENERATE_URL)
        out["reply"] = "Trip assistant is offline. You can still use the form above to generate your plan."
    except Exception as e:
        logger.warning("Ollama generate failed: %s", e)
    return out
