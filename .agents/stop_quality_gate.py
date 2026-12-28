#!/usr/bin/env python3
"""Stop hook: enforce zero em/en dashes, banned phrases, and 280-char X post limits before exit."""
import json
import os
import re
import sys
from pathlib import Path

WORKSPACE = Path(os.environ.get("ANTIGRAVITY_WORKSPACE", os.getcwd()))
EXTENSIONS = {".md", ".txt", ".html"}
EM_DASH = "\u2014"
EN_DASH = "\u2013"
BANNED_PHRASES = [r"\bhonestly\b", r"\bjump on a quick call\b"]

def check_x_thread_lengths(text: str, filename: str) -> list:
    issues = []
    blocks = re.split(r"(?m)^POST\s+\d+[^\n]*:\s*$", text)
    if len(blocks) <= 1:
        return issues
    for idx, body in enumerate(blocks[1:], start=1):
        clean = body.strip()
        if len(clean) > 280:
            issues.append(f"{filename} POST {idx} is {len(clean)} chars (max 280)")
    return issues

def main() -> int:
    raw = sys.stdin.read().strip()
    if raw:
        try:
            payload = json.loads(raw)
            if payload.get("terminationReason") == "USER_CANCELED" or payload.get("continuationActive") is True:
                print("{}")
                return 0
        except json.JSONDecodeError:
            pass

    issues = []
    if WORKSPACE.exists():
        for p in sorted(WORKSPACE.rglob("*")):
            if not p.is_file() or p.suffix.lower() not in EXTENSIONS:
                continue
            if ".agents" in p.parts or ".git" in p.parts or p.name.startswith("."):
                continue
            try:
                text = p.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            if EM_DASH in text:
                issues.append(f"Em dash in {p.name}")
            if EN_DASH in text:
                issues.append(f"En dash in {p.name}")
            for pat in BANNED_PHRASES:
                if re.search(pat, text, flags=re.IGNORECASE):
                    issues.append(f"Banned phrase ({pat}) in {p.name}")
            if "x-thread" in p.name.lower() or "x_thread" in p.name.lower():
                issues.extend(check_x_thread_lengths(text, p.name))

    if issues:
        print(json.dumps({
            "decision": "continue",
            "reason": "Quality gate failed: " + "; ".join(issues[:8]) + ". Fix and re-verify before stopping."
        }))
        return 0

    print("{}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
