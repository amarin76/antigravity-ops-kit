#!/usr/bin/env python3
"""PreToolUse hook: deny writes containing em dashes (U+2014) or en dashes (U+2013) before hitting disk."""
import json
import sys

EM_DASH = "\u2014"
EN_DASH = "\u2013"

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
    if "/.agents/" in path:
        print("{}")
        return 0

    text = extract_text(args)
    if EM_DASH in text or EN_DASH in text:
        print(json.dumps({
            "decision": "deny",
            "reason": "Banned em dash or en dash detected in write payload. Replace with commas, colons, or parentheses."
        }))
        return 0

    print("{}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
