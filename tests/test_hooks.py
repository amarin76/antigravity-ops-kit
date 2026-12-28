#!/usr/bin/env python3
"""Unit tests for Antigravity PreToolUse and Stop hooks."""
import json
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

def run_hook(script_name: str, payload: dict, env=None) -> dict:
    out = subprocess.check_output(
        ["python3", str(ROOT / ".agents" / script_name)],
        input=json.dumps(payload).encode("utf-8"),
        env=env,
    ).decode("utf-8").strip()
    return json.loads(out)

def main() -> int:
    # 1. Em dash blocked before disk
    r1 = run_hook("check_no_em_dash.py", {"toolCall": {"args": {"Path": "draft.md", "Content": "Bad \u2014 dash"}}})
    assert r1["decision"] == "deny"
    r2 = run_hook("check_no_em_dash.py", {"toolCall": {"args": {"Path": "draft.md", "Content": "Clean text."}}})
    assert r2 == {}

    # 2. Client leak blocked before disk
    r3 = run_hook("check_client_leak.py", {"toolCall": {"args": {"Path": "draft.md", "Content": "Call 555-123-4567"}}})
    assert r3["decision"] == "deny"
    r4 = run_hook("check_client_leak.py", {"toolCall": {"args": {"Path": "draft.md", "Content": "Built 3 hooks today."}}})
    assert r4 == {}

    # 3. Stop gate enforces 280-char limit and respects USER_CANCELED
    with tempfile.TemporaryDirectory() as td:
        p = Path(td) / "week1-x-thread.txt"
        p.write_text("POST 1:\n" + ("x" * 290) + "\n", encoding="utf-8")
        r5 = run_hook("stop_quality_gate.py", {"terminationReason": "NO_TOOL_CALL"}, env={"ANTIGRAVITY_WORKSPACE": td})
        assert r5["decision"] == "continue"
        r6 = run_hook("stop_quality_gate.py", {"terminationReason": "USER_CANCELED"}, env={"ANTIGRAVITY_WORKSPACE": td})
        assert r6 == {}
        p.write_text("POST 1:\nShort clean post.\n", encoding="utf-8")
        r7 = run_hook("stop_quality_gate.py", {"terminationReason": "NO_TOOL_CALL"}, env={"ANTIGRAVITY_WORKSPACE": td})
        assert r7 == {}

    print("ALL 7 PUBLIC KIT TESTS PASSED")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
