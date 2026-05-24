from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path
from .dashboard import render_dashboard
from .models import ChatRecord, Assignment


def slugify(value: str) -> str:
    value = value.lower().strip()
    value = re.sub(r"[^a-z0-9]+", "-", value)
    return value.strip("-") or "uncategorized"


def write_outputs(
    base: str | Path,
    chats: list[ChatRecord],
    assignments: list[Assignment],
) -> None:
    base = Path(base)
    transcripts_dir = base / "transcripts"
    projects_dir = base / "projects"
    transcripts_dir.mkdir(parents=True, exist_ok=True)
    projects_dir.mkdir(parents=True, exist_ok=True)

    by_chat = {c.chat_id: c for c in chats}
    grouped = defaultdict(list)

    for chat in chats:
        (transcripts_dir / f"{chat.chat_id}.txt").write_text(chat.transcript, encoding="utf-8")

    for assignment in assignments:
        grouped[assignment.slug].append(assignment)

    review_queue = []
    for slug, items in grouped.items():
        project_name = items[0].project_name
        project_dir = projects_dir / slugify(slug)
        chats_dir = project_dir / "chats"
        chats_dir.mkdir(parents=True, exist_ok=True)
        readme_lines = [f"# {project_name}", "", f"Chats in this project: {len(items)}", ""]
        for item in items:
            chat = by_chat.get(item.chat_id)
            if not chat:
                continue
            src = transcripts_dir / f"{chat.chat_id}.txt"
            dst = chats_dir / src.name
            dst.write_text(src.read_text(encoding="utf-8"), encoding="utf-8")
            readme_lines.append(f"- {chat.title} ({item.confidence:.2f})")
            if item.confidence < 0.6 or item.slug == "uncategorized":
                review_queue.append({
                    "chat_id": item.chat_id,
                    "title": chat.title,
                    "project_name": item.project_name,
                    "confidence": item.confidence,
                    "reason": item.reason,
                })
        (project_dir / "README.md").write_text("\n".join(readme_lines), encoding="utf-8")

    (base / "projects.json").write_text(
        json.dumps([a.__dict__ for a in assignments], indent=2), encoding="utf-8"
    )
    (base / "review_queue.json").write_text(
        json.dumps(review_queue, indent=2), encoding="utf-8"
    )
    (base / "projects.md").write_text(
        render_markdown(chats, assignments), encoding="utf-8"
    )
    (base / "dashboard.html").write_text(
        render_dashboard(chats, assignments), encoding="utf-8"
    )


def render_markdown(chats: list[ChatRecord], assignments: list[Assignment]) -> str:
    by_chat = {c.chat_id: c for c in chats}
    lines = ["# Project Sorter Output", ""]
    for a in assignments:
        title = by_chat[a.chat_id].title if a.chat_id in by_chat else a.chat_id
        lines.append(f"- **{a.project_name}** · {title} · confidence {a.confidence:.2f} · {a.reason}")
    return "\n".join(lines) + "\n"
