#!/usr/bin/env python3
"""PreToolUse hook: deny writes containing private client names, domains, or phone numbers."""
import json
import os
import re
import sys

# Customize via env var ANTIGRAVITY_BANNED_TOKENS (comma-separated) or edit defaults below
DEFAULT_TOKENS = ["example-client-corp", "private-client.com", "confidential-mrr"]
ENV_TOKENS = [t.strip().lower() for t in os.environ.get("ANTIGRAVITY_BANNED_TOKENS", "").split(",") if t.strip()]
BANNED_TOKENS = ENV_TOKENS or DEFAULT_TOKENS
PHONE_RE = re.compile(r"(?:\+?1[\s.-]?)?\(?\d{3}\)?[\s.-]\d{3}[\s.-]\d{4}")

def extract_text(args: dict) -> str:
    parts = []
    for k in ("Content", "content", "Replacement", "replacement", "ReplacementContent", "text_content"):
        v = args.get(k)
        if isinstance(v, str):
            parts.append(v)
    edits = args.get("Edits") or args.get("edits")
    if isinstance(edits, list):
        for e in edits:
            if isinstance(e, dict):
                for k in ("Replacement", "replacement", "new_text"):
                    v = e.get(k)
                    if isinstance(v, str):
                        parts.append(v)
    return "\n".join(parts)

def main() -> int:
    raw = sys.stdin.read().strip()
    if not raw:
        print("{}")
        return 0
    try:
        payload = json.loads(raw)
    except json.JSONDecodeError:
        print("{}")
        return 0

    args = (payload.get("toolCall") or {}).get("args") or {}
    path = str(args.get("Path") or args.get("path") or args.get("TargetFile") or "").lower()
    if "/.agents/" in path or path.endswith("agents.md"):
        print("{}")
        return 0

    text = extract_text(args)
    low = text.lower()
    hits = [tok for tok in BANNED_TOKENS if tok in low]
    if PHONE_RE.search(text):
        hits.append("phone_number")

    if hits:
        print(json.dumps({
            "decision": "deny",
            "reason": f"Private client token blocked ({', '.join(hits)}). Strip all client data before writing."
        }))
        return 0

    print("{}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
