#!/usr/bin/env python3
"""Deterministic spec-writing gate (SPEC-058).

Usage:
  python3 scripts/spec_gate.py            # template + specs numbered >= 058
  python3 scripts/spec_gate.py <path>...  # named spec files

Checks shape, not truth (docs/SPEC-WRITING-STANDARD.md): one page
(<=60 lines, epics exempt), every required section, Given/When/Then
with a test ID, named owner/validators, risk-gate triggers, no
placeholder text, and Gemini never named owner/validator/reviewer/
escalation while retired/removed (Sohail 2026-12-18). Negation only
exempts when it binds to Gemini's own role (#256). Exit 1 on faults.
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
ROLE = r"(?:owner|validators?|reviewers?|escalat\w*|way-out|qa(?![-\w]))"
NEG = (r"(?:never|not|no|neither|isn't|aren't|wasn't|weren't"
       r"|doesn't|don't|reject\w*|forbid\w*|exclud\w*)")
# Naming verbs: a negation directly governing one of these before
# "Gemini" is an imperative prohibition ("never/do not assign Gemini
# as owner"), not an assertion (#256 retry3).
NAMING = ("named", "naming", "name", "assigned", "assigning", "assign",
          "call", "calling", "appointed", "appointing", "appoint",
          "selected", "selecting", "select", "chosen", "choosing",
          "choose", "listed", "listing", "list", "designated",
          "designating", "designate")
# Words that may sit between "Gemini" and a role still attributed to
# Gemini (copulas, naming verbs, negation, conjunctions, status).
# Any other word (e.g. another agent's name) breaks attribution.
TISSUE = {
    "is", "as", "named", "assigned", "the", "a", "an", "be", "been",
    "must", "shall", "will", "never", "not", "no", "neither", "nor",
    "longer",
    "and", "but", "or", "retired", "removed", "dormant",
    # Contrast/continuation markers carry Gemini's attribution to a
    # later role but never carry an earlier negation with it (#256
    # retry2: "never owner yet is escalation", "not owner, however
    # validator" assert the second role).
    "yet", "however", "nevertheless", "nonetheless", "whereas",
    "instead", "rather", "though", "also", "still", "now", "then",
    "it", "serves", "serving", "acts", "acting", "remains", "becomes",
    "appointed", "designated", "chosen", "selected", "listed",
    "isn't", "aren't", "wasn't", "weren't", "doesn't", "don't",
}
# Operative role bindings (scan is over whitespace-normalised text, so
# line breaks cannot hide a role): "Owner: gemini", "Validators:\n-
# gemini", "Gemini is/as/named owner", "owner gemini".
GEMINI_BINDINGS = [
    re.compile(r"\b" + ROLE + r"\s*[:=][^.;,]{0,80}?\bgemini\b",
               re.IGNORECASE),
    re.compile(r"\bgemini\b[^.;,]{0,40}?\b(?:as|is|named|assigned)\b"
               r"[^.;,]{0,30}?" + ROLE + r"\b", re.IGNORECASE),
    re.compile(r"\b" + ROLE + r"\b[^.;,]{0,40}?\bgemini\b", re.IGNORECASE),
    re.compile(r"\bgemini\b\s+(?:the\s+)?" + ROLE + r"\b", re.IGNORECASE),
]


def _bound_negation(clause, match):
    """True only if a negation binds to THIS Gemini-role binding (#256).

    Bound: negation inside the binding between Gemini and its role
    ("Gemini is not owner", "Validators: not gemini"), or immediately
    before the binding with only naming verbs between ("never named
    owner: gemini", "rejects Gemini as owner"). Not bound: negation
    aimed at another role ("Gemini is owner, not/never qa",
    "Not qa: Gemini is owner") — it sits after the role or across a
    comma/colon/other role, so it never exempts a positive binding.
    """
    inside = clause[match.start():match.end()]
    # A negation exempts only if it targets Gemini or Gemini's role:
    # the next content word after it (naming tissue aside) must be
    # "gemini" or a role word. "Owner is not architect but Gemini"
    # negates architect, so Gemini stays asserted (#256 retry2).
    for neg in re.finditer(r"\b" + NEG + r"\b", inside, re.IGNORECASE):
        words = re.findall(r"[a-z][a-z'-]*",
                           inside[neg.end():].lower())
        words = [w for w in words if w not in NAMING + (
            "the", "a", "an", "as", "is", "be", "been", "longer",
            "also")]
        if words and (words[0] == "gemini"
                      or re.fullmatch(ROLE, words[0], re.IGNORECASE)):
            return True
    # Hypothetical rejected naming: "naming Gemini as validator, ...
    # Then it fails" / "Gemini as owner is rejected". A positive
    # "Gemini is owner" assertion is never exempted this way.
    after = clause[match.end():match.end() + 90]
    if re.search(r"\bgemini\b[^.;,]{0,20}?\bas\b", inside, re.IGNORECASE) \
            and re.search(r"\b(?:fails?|rejected|rejects?)\b", after,
                          re.IGNORECASE):
        return True
    before = clause[max(0, match.start() - 40):match.start()]
    m = re.search(r"\b" + NEG + r"\b((?:\s+\w+){0,3})\s*$", before,
                   re.IGNORECASE)
    if m and not re.search(r"[,;:]", m.group(0)) and \
            not re.search(ROLE, m.group(1), re.IGNORECASE) and \
            all(w in NAMING + ("as", "the", "a", "an")
                for w in m.group(1).lower().split()):
        return True
    return False


def _role_mention_fault(clause):
    """Per-role-mention scan (#256): every role attributed to Gemini
    must be individually negated. A negation binds only to the role
    mention it immediately precedes (naming verbs aside) and then
    distributes over an or/nor/slash list ("never named owner or
    validator"); it never exempts a later asserted role ("Gemini is
    not owner but is validator", "...not owner and reviewer").
    Attribution ends at any non-tissue word, so another agent's role
    ("Gemini is not owner, architect is validator") is not Gemini's.
    Hypothetical rejected naming ("rejects Gemini as owner/...",
    "naming Gemini as validator ... Then it fails") stays exempt.
    """
    gems = [m.end() for m in re.finditer(r"\bgemini\b", clause,
                                         re.IGNORECASE)]
    prev_end, prev_exempt, prev_listed = None, False, False
    roles = list(re.finditer(ROLE, clause, re.IGNORECASE))
    for idx, role in enumerate(roles):
        before = [g for g in gems if g <= role.start()]
        if not before:
            continue  # role-before-Gemini: binding scan covers it
        span = clause[before[-1]:role.start()]
        words = re.findall(r"[a-z][a-z'-]*", span.lower())
        if any(w not in TISSUE and not re.fullmatch(ROLE, w, re.IGNORECASE)
               for w in words):
            prev_end, prev_exempt, prev_listed = None, False, False
            continue
        # Window since the previous attributed role (or Gemini): a
        # negation here binds to THIS role; one before an earlier
        # role bound to that role only.
        window = clause[(prev_end if prev_end is not None
                         else before[-1]):role.start()]
        joiner = window.strip().lower()
        neg = re.search(r"\b" + NEG + r"\b((?:\s+\w+)*)\s*$",
                        window, re.IGNORECASE)
        exempt = bool(neg) and all(
            w in TISSUE for w in neg.group(1).lower().split())
        listed = False
        if not exempt and prev_exempt and \
                re.fullmatch(r"(?:,?\s*(?:or|nor)\s*|/\s*)", joiner):
            exempt = listed = True  # negation distributes over or/nor/slash
        if not exempt and prev_exempt and joiner == ",":
            # Comma list under one negation ("never named owner,
            # validator or reviewer") distributes; a lone trailing
            # fragment ("not owner, validator.") does not.
            nxt = clause[role.end():roles[idx + 1].start()] \
                if idx + 1 < len(roles) else ""
            if prev_listed or re.fullmatch(
                    r"(?:,|,?\s*(?:or|nor))\s*", nxt.strip().lower()):
                exempt = listed = True
        if not exempt and re.search(
                r"\b" + NEG + r"\b(?:\s+(?:" + "|".join(NAMING)
                + r"))*\s*$",
                clause[:before[-1] - len("gemini")], re.IGNORECASE):
            exempt = True  # imperative prohibition: "never assign Gemini..."
        if not exempt and re.search(r"\bas\s*$", window, re.IGNORECASE) \
                and (re.search(r"\b(?:rejects?|rejected|forbids?)\b",
                               clause[:before[-1]], re.IGNORECASE)
                     or re.search(r"\b(?:fails?|rejected|rejects?)\b",
                                  clause[role.end():role.end() + 90],
                                  re.IGNORECASE)):
            exempt = True  # hypothetical rejected naming, not assertion
        if not exempt:
            return True
        prev_end, prev_exempt, prev_listed = role.end(), exempt, listed
    return False


def _role_list_fault(clause):
    """Role-header list scan (#256 retry2): in "Validators: qa, not
    architect, gemini" Gemini is a list item under the role header;
    commas must not hide it. A negated Gemini item ("Validators: qa,
    not gemini", "Owner is not Gemini but architect") is exempt, as
    is a status statement item ("gemini is retired/not validator").
    """
    for role in re.finditer(ROLE, clause, re.IGNORECASE):
        m = re.match(r"\s*(?:named\s*(?:\w+\s+){0,4}?:|named\s+|"
                     r":|=|\bis\b|\bare\b"
                     r"|\binclude[sd]?\b|\bincluding\b)\s*",
                     clause[role.end():], re.IGNORECASE)
        if not m:
            continue
        tail = clause[role.end() + m.end():]
        items = re.split(r"[,;]|\bbut\b|\byet\b|\bhowever\b|\band\b"
                         r"|\bor\b|\+|/", tail, flags=re.IGNORECASE)
        for item in items:
            if not re.search(r"\bgemini\b", item, re.IGNORECASE):
                continue
            if re.search(r"\b" + NEG + r"(?:\s+(?:named|assigned|the"
                         r"|a|an|as))*\s+gemini\b", item, re.IGNORECASE):
                continue  # negated Gemini item
            if re.match(r"\s*gemini\b(?:\s+\w+){0,3}?\s+"
                        r"(?:retired|removed|dormant)\b",
                        item, re.IGNORECASE):
                continue  # status statement, not a list assertion
            if re.match(r"\s*gemini\b[^,]*\b" + NEG + r"\b[^,]*"
                        + ROLE, item, re.IGNORECASE):
                continue  # "gemini is not validator" statement
            return True
    return False


def gemini_faults(text):
    """Multi-line Gemini-role scan; negation binds to its role (#256)."""
    faults = []
    flat = re.sub(r"\s+", " ", text)
    # A semicolon is clause-internal, never a sentence boundary: it
    # must not sever a role list ("Validators: qa; gemini") or an
    # asserted role ("Gemini is not owner; is validator") from the
    # Gemini mention it belongs to (#256 retry3). The mention/list
    # scans are negation-aware across it; the binding regexes still
    # stop at ";" so a later negated mention is not misread.
    for clause in re.split(r"(?<=\.)\s+|\s+##\s+", flat):
        if "gemini" not in clause.lower():
            continue
        # A comma/parenthesis-delimited negated-other segment is an
        # exclusion, not a subject change: "Gemini, not architect, is
        # owner" still asserts Gemini; "Validators: qa, not gemini,
        # architect" stays exempt because the negated item is removed.
        clause = re.sub(r",\s*(?:not|never|no|neither)\s+"
                        r"(?:[a-z][\w'-]*\s+)?[a-z][\w'-]*\s*,",
                        ",", clause, flags=re.IGNORECASE)
        clause = re.sub(r",\s*(?:rather than|instead of)\s+"
                        r"(?:[a-z][\w'-]*\s+)?[a-z][\w'-]*\s*,",
                        ",", clause, flags=re.IGNORECASE)
        clause = re.sub(r"\(\s*(?:not|never|no)\s+[^)]{1,40}\)",
                        " ", clause, flags=re.IGNORECASE)
        positive = _role_mention_fault(clause)             or _role_list_fault(clause) or any(
            not _bound_negation(clause, m)
            for pat in GEMINI_BINDINGS for m in pat.finditer(clause))
        if positive:
            faults.append(
                "Gemini named in an operative role while retired/removed "
                f"(Sohail 2026-12-18): ...{clause.strip()[:90]}...")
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
