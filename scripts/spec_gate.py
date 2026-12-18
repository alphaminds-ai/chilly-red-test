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
ROLE = r"(?:owner|validators?|reviewers?|escalat\w*|way-out)"
# Operative assignment: "Owner: gemini", "Validators:\n- gemini" (scan is
# over whitespace-normalised text, so line breaks cannot hide a role).
GEMINI_ASSIGN = re.compile(
    r"\b" + ROLE + r"\s*[:=][^.;]{0,80}?\bgemini\b", re.IGNORECASE)
GEMINI_AS_ROLE = re.compile(
    r"\bgemini\b[^.;]{0,40}?\b(?:as|is|named|assigned)\b[^.;]{0,30}?"
    + ROLE + r"\b|\b" + ROLE + r"\b[^.;]{0,40}?\bgemini\b",
    re.IGNORECASE)
# Exemption only when negation/rejection governs Gemini itself, i.e. it
# precedes "gemini" ("never named owner: gemini", "rejects Gemini as
# owner") or Gemini is stated dormant with no role assignment. A stray
# "not" after Gemini ("Owner: gemini, not backend") never exempts.
GEMINI_NEGATED = re.compile(
    r"\b(?:never|not|no|reject\w*|forbid\w*|exclud\w*|dormant|"
    r"historical)\b[^.;]{0,80}?\bgemini\b", re.IGNORECASE)
GEMINI_DORMANT = re.compile(
    r"\bgemini\b[^.;]{0,40}?\b(?:dormant|never|not deleted)\b",
    re.IGNORECASE)
GEMINI_REJECTED = re.compile(r"\b(?:reject\w*|fail\w*|forbid\w*)\b",
                             re.IGNORECASE)


def gemini_faults(text):
    """Multi-line Gemini-role scan (SPEC-056 dormant; QA defect 6)."""
    faults = []
    flat = re.sub(r"\s+", " ", text)
    for clause in re.split(r"(?<=[.;])\s+|\s+##\s+", flat):
        if "gemini" not in clause.lower():
            continue
        assigned = bool(GEMINI_ASSIGN.search(clause))
        if not assigned and not GEMINI_AS_ROLE.search(clause):
            continue
        if not assigned and (GEMINI_NEGATED.search(clause)
                             or GEMINI_DORMANT.search(clause)
                             or GEMINI_REJECTED.search(clause)):
            continue
        if assigned and GEMINI_NEGATED.search(clause) and \
                not re.search(r"\b" + ROLE + r"\s*[:=]\s*(?:[-*+]\s*)?"
                              r"gemini\b", clause, re.IGNORECASE):
            continue  # e.g. "Validators: not gemini, qa-playwright"
        faults.append("Gemini named in an operative role while dormant "
                      f"(SPEC-056): ...{clause.strip()[:90]}...")
    return faults


def criterion_faults(text):
    """Per-criterion Given/When/Then + test ID (QA defect 7)."""
    faults = []
    m = re.search(r"^##\s+acceptance criteria[^\n]*\n(.*?)(?=^##\s|\Z)",
                  text, re.IGNORECASE | re.MULTILINE | re.DOTALL)
    if not m:
        return ["acceptance criteria section not found"]
    criteria, current = [], None
    for line in m.group(1).splitlines():
        if re.match(r"\s*[-*+]\s+", line):
            current = [line]
            criteria.append(current)
        elif current is not None and line.strip():
            current.append(line)
    if not criteria:
        return ["no acceptance criteria bullets (each needs "
                "Given/When/Then and a test ID)"]
    seen = {}
    for i, parts in enumerate(criteria, 1):
        body = " ".join(p.strip() for p in parts)
        label = (re.search(r"\bAC\d+\b", body) or [None])[0] \
            if re.search(r"\bAC\d+\b", body) else f"criterion {i}"
        for word in ("given", "when", "then"):
            if not re.search(r"\b" + word + r"\b", body, re.IGNORECASE):
                faults.append(f"{label}: missing {word.capitalize()} "
                              "(per-criterion Given/When/Then required)")
        ids = re.findall(r"\bT-[A-Z0-9]+-\d+\b", body)
        if not ids:
            faults.append(f"{label}: no test ID "
                          "(per-criterion T-<SPEC>-<n> required)")
        for tid in ids:
            if tid in seen:
                faults.append(f"{label}: test ID {tid} already used by "
                              f"{seen[tid]}")
            seen[tid] = label
    return faults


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
    faults.extend(gemini_faults(text))
    faults.extend(criterion_faults(text))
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
