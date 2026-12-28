# antigravity-ops-kit

Prompts are suggestions. Hooks are enforcement.

This starter kit gives you deterministic `PreToolUse` and `Stop` hooks for **Google Antigravity CLI (`agy`)**, plus a stateless loop pattern for 24/7 scheduled runs on macOS or Linux.

## What's Inside

- `.agents/hooks.json`: Native Antigravity hook config using top-level hook groups.
- `.agents/check_no_em_dash.py` (`PreToolUse`): Denies file writes containing em dashes or en dashes before they hit disk.
- `.agents/check_client_leak.py` (`PreToolUse`): Denies writes containing private client tokens or phone numbers.
- `.agents/stop_quality_gate.py` (`Stop`): Blocks agent exit (`{"decision": "continue"}`) if any draft contains banned phrases or X thread posts over 280 characters (while respecting `USER_CANCELED`).
- `examples/stateless_loop.sh`: Unattended `agy -p ... --sandbox` loop for `cron` or `launchd`.
- `tests/test_hooks.py`: Zero-dependency unit test suite.

## Quickstart

```bash
git clone https://github.com/<your-handle>/antigravity-ops-kit.git
cd antigravity-ops-kit
python3 tests/test_hooks.py
agy
```

Inside `agy`, run `/hooks` to confirm `PreToolUse` and `Stop` are loaded.

## Customize Client-Leak Tokens

Set `ANTIGRAVITY_BANNED_TOKENS` in your shell environment (comma-separated) or edit `DEFAULT_TOKENS` in `.agents/check_client_leak.py`.
