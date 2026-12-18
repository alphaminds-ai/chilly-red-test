#!/usr/bin/env python3
"""Deterministic spec-writing gate (SPEC-058).

Usage:
  python3 scripts/spec_gate.py            # template + specs numbered >= 058
  python3 scripts/spec_gate.py <path>...  # named spec files

Checks shape, not truth (docs/SPEC-WRITING-STANDARD.md): one page
(<=60 lines, epics exempt), every required section, Given/When/Then
with a test ID, named owner/validators, risk-gate triggers, no
placeholder text, and Gemini never named owner/validator/reviewer/
escalation while dormant (SPEC-056). Exit 1 listing every fault.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
MAX_LINES = 60
FIRST_GATED_SPEC = 58

# (label, accepted heading/text patterns, case-insensitive)
REQUIRED = [
    ("problem", [r"^##\s+problem\b"]),
    ("scope", [r"^##\s+scope\b"]),
    ("non-scope", [r"non-scope", r"non-goals"]),
    ("acceptance criteria", [r"acceptance criteria"]),
    ("given/when/then", [r"given\b.*\bwhen\b.*\bthen\b"]),
    ("test ids", [r"\bT-[A-Z0-9]+-\d+\b"]),
    ("affected pages/controls/plugins",
     [r"affected pages/controls/plugins", r"affected.*\bpages\b.*\bcontrols\b.*\bplugins\b"]),
    ("security/privacy", [r"security/privacy", r"security.*privacy"]),
    ("error/empty/loading states",
     [r"error/empty/loading", r"error.*empty.*loading"]),
    ("rollout/rollback", [r"rollout/rollback", r"rollout.*rollback"]),
    ("evidence", [r"^##\s+evidence\b"]),
    ("owner/validators", [r"owner/validators", r"owner.*validators"]),
    ("risk gate", [r"risk gate"]),
]
RISK_TRIGGERS = ["live", "dry-run", "sohail"]
VALIDATOR_HINTS = ["qa-playwright", "pentest-security", "defect-hunter",
                   "quality", "security"]
ROLE = r"(?:owners?|validators?|reviewers?|escalat\w*|way-out)"
# Operative role only (#256): "Gemini is owner"/"Owner: gemini" incl.
# split across lines (joined text). Descriptive/bound-negation pass;
# "Gemini is owner, not qa" fails.
GEMINI_BAD = [
    re.compile(r"gemini\b(?P<mid>\s+(?:is\s+)?(?:the\s+)?)"+ROLE+r"\b", re.I),
    re.compile(r"\b"+ROLE+r"\b(?P<mid>\s*[:=]\s*[^.]{0,40}?)\bgemini\b", re.I),
]
NEG = re.compile(r"\b(dormant|historical|never|not|no)\b", re.I)


def check(path):
    faults = []
    text = path.read_text(errors="replace")
    lines = text.splitlines()
    low = text.lower()
    if not re.search(r"type:\s*epic\b", low) and len(lines) > MAX_LINES:
        faults.append(f"{len(lines)} lines > {MAX_LINES} (one page; "
                      "split the slice or mark Type: epic)")
    for label, patterns in REQUIRED:
        if not any(re.search(p, text, re.IGNORECASE | re.MULTILINE)
                   for p in patterns):
            faults.append(f"missing required section/content: {label}")
    for trigger in RISK_TRIGGERS:
        if trigger not in low:
            faults.append(f"risk gate does not mention: {trigger}")
    if not any(h in low for h in VALIDATOR_HINTS):
        faults.append("no validator named (qa-playwright/pentest-security/"
                      "defect-hunter/quality/security)")
    if re.search(r"\b(TBD|TODO)\b", text):
        faults.append("placeholder text present (TBD/TODO)")
    joined = " ".join(lines)
    for pat in GEMINI_BAD:
        for m in pat.finditer(joined):
            if not NEG.search(m.group("mid")):
                faults.append("Gemini named in an operative role while "
                              "dormant (SPEC-056): " + m.group(0)[:80])
                break
    ac = re.split(r"(?m)^- AC\d+\b", text)[1:]
    for i, block in enumerate(ac, 1):
        block = block.split("\n- ")[0].split("\n##")[0]
        if re.search(r"given\b.*when\b.*then\b", block, re.I|re.S) \
                and not re.search(r"\bT-[A-Z0-9]+-\d+\b", block):
            faults.append(f"AC{i} Given/When/Then has no test ID")
    return faults


def default_targets():
    targets = []
    template = ROOT / "specs" / "000-template.md"
    if template.exists():
        targets.append(template)
    for p in sorted((ROOT / "specs").glob("[0-9]*.md")):
        m = re.match(r"(\d+)", p.name)
        if m and int(m.group(1)) >= FIRST_GATED_SPEC:
            targets.append(p)
    return targets


def main(argv):
    targets = [pathlib.Path(a) for a in argv] or default_targets()
    if not targets:
        print("FAIL spec_gate: no spec files found (empty is a failure)")
        return 1
    failed = 0
    for path in targets:
        if not path.exists():
            print(f"FAIL {path}: file not found")
            failed += 1
            continue
        faults = check(path)
        if faults:
            failed += 1
            for fault in faults:
                print(f"FAIL {path}: {fault}")
        else:
            print(f"PASS {path}")
    print(f"spec_gate: {len(targets) - failed}/{len(targets)} pass")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
