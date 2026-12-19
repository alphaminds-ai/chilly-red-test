#!/usr/bin/env python3
"""SPEC-069 stall-fix operating rules are documented and wired.

Docs-only guard: the stall fix (watchdog minute checks, caps,
ack/heartbeat, dashboard freshness, quota budgets, runner queue,
spawn/escalate dedup with alert recovery, Stage 05 gate, Daily Bugs,
focus lifted, honest 10/10 caveat) must stay stated in one spec and
one operating doc, with PR #316 recorded as pending verdicts, never
as merged. No secrets or personal data.
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
fails = []


def check(cond, msg):
    if not cond:
        fails.append(msg)


spec_path = ROOT / "specs/069-stall-fix-operating-rules.md"
doc_path = ROOT / "docs/STALL-FIX.md"
check(spec_path.is_file(), "specs/069-stall-fix-operating-rules.md missing")
check(doc_path.is_file(), "docs/STALL-FIX.md missing")
spec = spec_path.read_text() if spec_path.is_file() else ""
doc = doc_path.read_text() if doc_path.is_file() else ""
both = " ".join((spec + "\n" + doc).split())

for phrase in [
    "every minute",            # watchdog minute checks
    "idle over 60 seconds",
    "active 9", "build 3", "validation 3", "ready 6", "design 2",
    "staging 2",               # caps
    "acknowledge", "heartbeat", "verdict",
    "pickup", "15 minutes",    # ack SLA
    "dashboard", "10 minutes", "stale",
    "quota", "4,000", "5,000", "hard stop",
    "runner queue", "ubuntu-latest", "cancel superseded",
    "fingerprint", "dedupe", "alert recovery", "escalate once",
    "Stage 05", "PR #316", "pending verdicts", "not merged",
    "Daily Bugs", "finder", "severity", "validator", "age",
    "focus lifted", "backlog",
    "10/10", "caveat", "merged/tagged",
    "live chilly.red parked", "dry-run ON",
    "HANDOFF",
]:
    check(phrase.lower() in both.lower(), f"missing phrase: {phrase}")

check("PR #316 is merged" not in both, "PR #316 must not be claimed merged")
run = (ROOT / "tests/run.py").read_text()
check("test_stall_fix_docs.py" in run, "test not wired in tests/run.py")
readme = (ROOT / "README.md").read_text()
check("STALL-FIX" in readme, "README does not point at docs/STALL-FIX.md")
changelog = (ROOT / "CHANGELOG.md").read_text()
check("SPEC-069" in changelog, "CHANGELOG missing SPEC-069 entry")

if fails:
    print("FAIL stall_fix_docs:", fails)
    sys.exit(1)
print("stall_fix_docs ok")
