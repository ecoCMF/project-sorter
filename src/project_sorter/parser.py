from __future__ import annotations

import json
from pathlib import Path
from bs4 import BeautifulSoup
from .models import ChatRecord


def summarize_text(text: str, limit: int = 300) -> str:
    text = " ".join(text.split())
    return text[:limit] + ("..." if len(text) > limit else "")


def parse_input(path: str | Path) -> list[ChatRecord]:
    path = Path(path)
    if path.is_dir():
        records = []
        for child in sorted(path.rglob("*")):
            if child.suffix.lower() in {".json", ".html", ".htm"}:
                records.extend(parse_input(child))
        return records
    if path.suffix.lower() == ".json":
        return parse_json_file(path)
    if path.suffix.lower() in {".html", ".htm"}:
        return parse_html_file(path)
    raise ValueError(f"Unsupported input type: {path}")


def parse_json_file(path: Path) -> list[ChatRecord]:
    data = json.loads(path.read_text(encoding="utf-8"))
    if isinstance(data, dict) and "chats" in data:
        items = data["chats"]
    elif isinstance(data, list):
        items = data
    else:
        items = [data]
    records = []
    for i, item in enumerate(items, start=1):
        messages = item.get("messages") or item.get("conversation") or []
        transcript = "\n".join(
            f"{m.get('author', 'unknown')}: {m.get('text', '')}" for m in messages if isinstance(m, dict)
        ).strip()
        title = item.get("title") or f"Chat {i}"
        chat_id = str(item.get("id") or f"chat-{i:04d}")
        records.append(ChatRecord(
            chat_id=chat_id,
            title=title,
            created_at=item.get("created_at"),
            updated_at=item.get("updated_at"),
            source_path=str(path),
            transcript=transcript,
            summary=summarize_text(title + "\n" + transcript),
            metadata={k: v for k, v in item.items() if k not in {"messages", "conversation"}},
        ))
    return records


def parse_html_file(path: Path) -> list[ChatRecord]:
    soup = BeautifulSoup(path.read_text(encoding="utf-8"), "html.parser")
    body_text = soup.get_text("\n", strip=True)
    return [ChatRecord(
        chat_id=path.stem,
        title=path.stem.replace("-", " ").title(),
        created_at=None,
        updated_at=None,
        source_path=str(path),
        transcript=body_text,
        summary=summarize_text(body_text),
        metadata={},
    )]
