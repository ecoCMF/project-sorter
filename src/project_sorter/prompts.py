import json

SYSTEM_PROMPT = """
You categorize chat conversations into stable user projects.
Return strict JSON with this schema:
{
  "assignments": [
    {
      "chat_id": "string",
      "project_name": "string",
      "slug": "kebab-case-string",
      "confidence": 0.0,
      "reason": "short explanation"
    }
  ]
}
Rules:
- Group related chats under the same project when they clearly belong together.
- Use concise project names.
- Use slug 'uncategorized' when confidence is low or no project is clear.
- Confidence must be between 0 and 1.
- Output JSON only.
""".strip()


def build_batch_prompt(items: list[dict]) -> str:
    return "Categorize the following chat summaries into projects:\n" + json.dumps(items, ensure_ascii=False)
