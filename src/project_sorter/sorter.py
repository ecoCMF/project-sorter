from __future__ import annotations

from itertools import islice
from .config import load_settings
from .llm import categorize_batch
from .models import Assignment, ChatRecord
from .parser import parse_input
from .writer import write_outputs


def chunked(iterable, size: int):
    iterator = iter(iterable)
    while chunk := list(islice(iterator, size)):
        yield chunk


def run_sort(
    input_path: str,
    output_path: str,
    dry_run: bool = False,
    limit: int | None = None,
    model: str | None = None,
) -> None:
    chats = parse_input(input_path)
    if limit is not None:
        chats = chats[:limit]
    settings = load_settings(model_override=model)
    assignments: list[Assignment] = []

    if dry_run:
        for chat in chats:
            assignments.append(Assignment(
                chat_id=chat.chat_id,
                project_name="uncategorized",
                slug="uncategorized",
                confidence=0.0,
                reason="Dry run; no model call made",
            ))
    else:
        for batch in chunked(
            [{"chat_id": c.chat_id, "title": c.title, "summary": c.summary} for c in chats],
            20,
        ):
            assignments.extend(categorize_batch(batch, settings))

    assigned_ids = {a.chat_id for a in assignments}
    for chat in chats:
        if chat.chat_id not in assigned_ids:
            assignments.append(Assignment(
                chat_id=chat.chat_id,
                project_name="uncategorized",
                slug="uncategorized",
                confidence=0.0,
                reason="No assignment returned by model",
            ))

    write_outputs(output_path, chats, assignments)
    print(f"\n✅ Done. {len(chats)} chats → {output_path}")
    print(f"   Open {output_path}/dashboard.html in your browser.")
