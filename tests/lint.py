#!/usr/bin/env python3
"""Structural checks for modulate. No API key, no network. Fast.

Verifies the invariants the pattern depends on:
  - the four task modes plus DEFAULT are all named in the router stanza
  - the precedence line is a total order over the four task modes
  - the override guard is present
  - the self-tag protocol is documented
  - each task mode has a real skill: valid frontmatter (name matches its dir)
    and a Non-negotiables section (a mode with no teeth is just a costume)
  - every mode named in the test fixtures is a real mode
Exits non-zero on any failure so it can gate a commit or CI step.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ROUTER = (ROOT / "router.md").read_text()
TASK_MODES = ["ANALYTICAL", "BUILDER", "CREATIVE", "COOKING"]
ALL_MODES = TASK_MODES + ["DEFAULT"]

errors = []


def check(cond, msg):
    if not cond:
        errors.append(msg)


# 1. every mode is named as a bold heading in the stanza
for m in ALL_MODES:
    check(re.search(rf"\*\*{m}\*\*", ROUTER), f"mode not named in router.md stanza: {m}")

# 2. each task mode has a real skill: frontmatter name matches dir, has teeth
for m in TASK_MODES:
    slug = f"{m.lower()}-mode"
    skill = ROOT / "skills" / slug / "SKILL.md"
    if not skill.exists():
        errors.append(f"missing skill file: skills/{slug}/SKILL.md")
        continue
    text = skill.read_text()
    fm = re.match(r"---\n(.*?)\n---", text, re.S)
    check(fm is not None, f"{slug}: no YAML frontmatter block")
    if fm:
        name = re.search(r"^name:\s*(\S+)", fm.group(1), re.M)
        check(name is not None and name.group(1) == slug,
              f"{slug}: frontmatter 'name' must equal '{slug}'")
        check(re.search(r"^description:\s*\S", fm.group(1), re.M),
              f"{slug}: frontmatter needs a non-empty 'description'")
    check("## Non-negotiables" in text,
          f"{slug}: no '## Non-negotiables' section (a mode without teeth is a costume)")

# 3. precedence is a total order over the task modes
prec = re.search(r"\*\*\s*(" + r"\s*>\s*".join([r"[A-Z]+"] * len(TASK_MODES)) + r")\s*\*\*", ROUTER)
check(prec is not None, "no precedence chain of the form 'A > B > C > D' found")
if prec:
    chain = [t.strip() for t in prec.group(1).split(">")]
    check(sorted(chain) == sorted(TASK_MODES),
          f"precedence chain {chain} is not a total order over {TASK_MODES}")
    check(chain[0] == "ANALYTICAL", f"highest-stakes mode should lead precedence, got {chain[0]}")

# 4. the override guard exists
check(re.search(r"guard.*overrides?", ROUTER, re.I), "override guard not described in router.md")

# 5. self-tag protocol is documented
check("[mode:" in ROUTER, "self-tag protocol ([mode: ...]) not documented in router.md")

# 6. fixtures reference only real modes
fx = json.loads((ROOT / "tests" / "fixtures.json").read_text())
for t in fx["turns"]:
    check(t["expected"] in ALL_MODES, f"fixture {t['id']}: bad expected mode {t['expected']}")
    for c in t.get("considered", []):
        check(c in ALL_MODES, f"fixture {t['id']}: bad considered mode {c}")

if errors:
    print("LINT FAILED:")
    for e in errors:
        print(f"  - {e}")
    sys.exit(1)
print(f"lint ok: {len(ALL_MODES)} modes, {len(TASK_MODES)} skills with teeth, "
      f"precedence total, {len(fx['turns'])} fixtures valid")
