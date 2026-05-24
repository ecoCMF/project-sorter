from __future__ import annotations

import json
from collections import defaultdict
from .models import ChatRecord, Assignment


def render_dashboard(chats: list[ChatRecord], assignments: list[Assignment]) -> str:
    by_chat = {c.chat_id: c for c in chats}
    grouped = defaultdict(list)
    for a in assignments:
        grouped[a.slug].append(a)
    cards = []
    for slug, items in sorted(grouped.items()):
        title = items[0].project_name
        rows = "".join(
            f"<li><strong>{by_chat[i.chat_id].title}</strong><span>{i.reason}</span></li>"
            for i in items if i.chat_id in by_chat
        )
        cards.append(f"<section class='card'><h2>{title}</h2><p>{slug} &middot; {len(items)} chats</p><ul>{rows}</ul></section>")
    data_json = json.dumps([{a.chat_id: a.slug} for a in assignments])
    return f"""<!doctype html>
<html lang='en'>
<head>
<meta charset='utf-8'>
<meta name='viewport' content='width=device-width, initial-scale=1'>
<title>Project Sorter Dashboard</title>
<link href='https://api.fontshare.com/v2/css?f[]=satoshi@400,500,700&display=swap' rel='stylesheet'>
<style>
:root{{--bg:#f7f6f2;--surface:#ffffff;--text:#1f1d19;--muted:#6e6b64;--border:#ddd7cf;--accent:#01696f;--accent-2:#e9f4f3;}}
body{{margin:0;font-family:'Satoshi',sans-serif;background:var(--bg);color:var(--text);}}
header{{padding:32px;border-bottom:1px solid var(--border);background:rgba(255,255,255,.8);backdrop-filter:blur(8px);position:sticky;top:0;}}
main{{padding:24px;display:grid;grid-template-columns:repeat(auto-fit,minmax(320px,1fr));gap:20px;}}
.card{{background:var(--surface);border:1px solid var(--border);border-radius:18px;padding:20px;box-shadow:0 8px 24px rgba(0,0,0,.04);}}
h1{{margin:0 0 8px;font-size:clamp(1.5rem,2vw,2rem);}} h2{{margin:0 0 8px;font-size:1.1rem;}} p{{color:var(--muted);}}
ul{{list-style:none;padding:0;margin:16px 0 0;display:grid;gap:12px;}} li{{padding:12px;border-radius:12px;background:var(--accent-2);}} li span{{display:block;color:var(--muted);margin-top:4px;}}
code{{background:#f0ece5;padding:2px 6px;border-radius:999px;}}
</style>
</head>
<body>
<header>
<h1>Project Sorter</h1>
<p>Organized Gemini chats into reusable project buckets.</p>
<p><code>{len(assignments)} assignments</code> <code>{len(grouped)} projects</code></p>
</header>
<main>{''.join(cards)}</main>
<script>window.projectSorterData={data_json};</script>
</body>
</html>"""
