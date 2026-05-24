from __future__ import annotations

import os
from dataclasses import dataclass
from dotenv import load_dotenv


@dataclass
class Settings:
    gemini_api_key: str | None
    gemini_model: str


def load_settings(model_override: str | None = None) -> Settings:
    load_dotenv()
    return Settings(
        gemini_api_key=os.getenv("GEMINI_API_KEY"),
        gemini_model=model_override or os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
    )
