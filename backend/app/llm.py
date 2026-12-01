"""Optional AI review via the Anthropic Messages API. Returns [] on any failure."""
import json
import os

import httpx

PROMPT = """You are a senior code reviewer. Review the code below for bugs, security
problems, and readability. Respond ONLY with a JSON array (no prose, no markdown).
Each item must look like:
{{"line": <int>, "severity": "high" | "medium" | "low", "message": "<short explanation>"}}
Return [] if there are no meaningful issues.

Language: {language}
Code:
{code}
"""


def ai_review(code: str, language: str) -> list[dict]:
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        return []
    try:
        resp = httpx.post(
            "https://api.anthropic.com/v1/messages",
            headers={
                "x-api-key": api_key,
                "anthropic-version": "2023-06-01",
                "content-type": "application/json",
            },
            json={
                "model": os.getenv("ANTHROPIC_MODEL", "claude-haiku-5-5"),
                "max_tokens": 1024,
                "messages": [{"role": "user",
                              "content": PROMPT.format(language=language, code=code)}],
            },
            timeout=30,
        )
        resp.raise_for_status()
        text = "".join(b.get("text", "") for b in resp.json()["content"]
                       if b.get("type") == "text").strip()
        text = text.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        items = json.loads(text)
        issues = []
        for item in items:
            if not isinstance(item, dict):
                continue
            severity = item.get("severity", "low")
            issues.append({
                "line": int(item.get("line", 0) or 0),
                "severity": severity if severity in ("high", "medium", "low") else "low",
                "rule": "ai-review",
                "message": str(item.get("message", "")),
            })
        return issues
    except Exception:
        return []
