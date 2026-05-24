from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class ChatRecord:
    chat_id: str
    title: str
    created_at: str | None
    updated_at: str | None
    source_path: str
    transcript: str
    summary: str
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class Assignment:
    chat_id: str
    project_name: str
    slug: str
    confidence: float
    reason: str
