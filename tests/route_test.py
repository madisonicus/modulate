#!/usr/bin/env python3
"""Routing gate: feed each fixture turn through the router and assert the
emitted mode matches the expectation.

This is the behavioral test. It needs an API key:

    pip install anthropic
    export ANTHROPIC_API_KEY=sk-...
    python tests/route_test.py

Model defaults to a small/cheap one on purpose — correct routing on a cheap
model is the claim (this is a prompt pattern, not a frontier-model trick).
Override with MODULATE_TEST_MODEL.
"""
import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MODEL = os.environ.get("MODULATE_TEST_MODEL", "claude-haiku-4-5-20251001")


def router_block() -> str:
    """Extract the system-prompt block between the BEGIN/END markers."""
    text = (ROOT / "router.md").read_text()
    m = re.search(r"BEGIN ROUTER ---8<---\n(.*?)\n---8<--- END ROUTER", text, re.S)
    if not m:
        sys.exit("could not find router block markers in router.md")
    return m.group(1).strip()


def parse_mode(reply: str):
    m = re.search(r"\[mode:\s*([A-Z]+)", reply)
    return m.group(1) if m else None


def main():
    try:
        import anthropic
    except ImportError:
        sys.exit("pip install anthropic")
    if not os.environ.get("ANTHROPIC_API_KEY"):
        sys.exit("set ANTHROPIC_API_KEY")

    client = anthropic.Anthropic()
    system = router_block() + "\n\nVERIFY=on. Begin every reply with the [mode: NAME] line."
    fx = json.loads((ROOT / "tests" / "fixtures.json").read_text())["turns"]

    passed = failed = 0
    for t in fx:
        resp = client.messages.create(
            model=MODEL, max_tokens=200, system=system,
            messages=[{"role": "user", "content": t["turn"]}],
        )
        got = parse_mode(resp.content[0].text)
        ok = got == t["expected"]
        passed, failed = (passed + 1, failed) if ok else (passed, failed + 1)
        mark = "ok  " if ok else "FAIL"
        print(f"  [{mark}] {t['id']:28} expected {t['expected']:11} got {got}")

    print(f"\n{passed}/{passed + failed} routed correctly on {MODEL}")
    sys.exit(0 if failed == 0 else 1)


if __name__ == "__main__":
    main()
