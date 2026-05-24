from __future__ import annotations

import json
import requests
from .config import Settings
from .models import Assignment
from .prompts import SYSTEM_PROMPT, build_batch_prompt


API_URL = "https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"


def categorize_batch(batch: list[dict], settings: Settings) -> list[Assignment]:
    if not settings.gemini_api_key:
        raise RuntimeError("GEMINI_API_KEY is required unless using --dry-run")
    url = API_URL.format(model=settings.gemini_model)
    payload = {
        "system_instruction": {"parts": [{"text": SYSTEM_PROMPT}]},
        "contents": [{"parts": [{"text": build_batch_prompt(batch)}]}],
        "generationConfig": {"temperature": 0.2, "responseMimeType": "application/json"},
    }
    response = requests.post(
        url,
        params={"key": settings.gemini_api_key},
        json=payload,
        timeout=120,
    )
    response.raise_for_status()
    data = response.json()
    text = data["candidates"][0]["content"]["parts"][0]["text"]
    parsed = json.loads(text)
    return [Assignment(**item) for item in parsed.get("assignments", [])]
