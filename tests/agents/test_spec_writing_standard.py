#!/usr/bin/env python3
"""SPEC-058: spec-writing standard, template, gate and registry wiring."""
import pathlib
import subprocess
import sys
import tempfile

root = pathlib.Path(__file__).resolve().parents[2]
fails = []


def read(rel):
    p = root / rel
    return p.read_text() if p.exists() else ""


standard = read("docs/SPEC-WRITING-STANDARD.md")
template = read("specs/000-template.md")
spec = read("specs/058-spec-writing-upgrade.md")
registry = read("docs/AGENTS-REGISTRY.md")
run_py = read("tests/run.py")

REQUIRED = ["Problem", "Scope", "Non-scope", "Given/When/Then", "Test IDs",
            "Affected pages/controls/plugins", "Security/privacy",
            "Error/empty/loading", "Rollout/rollback", "Evidence",
            "Owner/validators", "Risk gate"]
for name, text in [("standard", standard), ("template", template),
                   ("spec058", spec)]:
    if not text:
        fails.append(f"{name} missing")
    for k in REQUIRED:
        if k.lower() not in text.lower():
            fails.append(f"{name} missing {k}")
for k in ["60 lines", "spec_gate.py", "dry-run", "live",
          "Gemini is dormant", "Coordinator + Architect",
          "qa-playwright", "pentest-security", "defect-hunter"]:
    if k.lower() not in standard.lower():
        fails.append(f"standard missing {k}")
if len(template.splitlines()) > 60:
    fails.append("template over one page (60 lines)")
if len(spec.splitlines()) > 60:
    fails.append("spec058 over one page (60 lines)")
for k in ["SPEC-058", "SPEC-WRITING-STANDARD", "spec_gate.py",
          "Gemini dormant"]:
    if k.lower() not in registry.lower():
        fails.append(f"registry missing {k}")
if "test_spec_writing_standard.py" not in run_py:
    fails.append("tests/run.py does not wire test_spec_writing_standard.py")


def gate(*args):
    return subprocess.run([sys.executable, "scripts/spec_gate.py", *args],
                          capture_output=True, text=True, cwd=root)


# T-058-1: template + this spec conform; default run passes.
r = gate()
if r.returncode:
    fails.append("spec_gate default fail: " + (r.stdout + r.stderr)[-500:])
r = gate("specs/000-template.md", "specs/058-spec-writing-upgrade.md")
if r.returncode:
    fails.append("spec_gate template/spec058 fail: " + r.stdout[-500:])

# T-058-2: thin, over-long and Gemini-as-validator specs are rejected.
with tempfile.TemporaryDirectory() as td:
    td = pathlib.Path(td)
    thin = td / "thin.md"
    thin.write_text("# SPEC-999 thin\n\n## Problem\nSomething broke.\n")
    r = gate(str(thin))
    if r.returncode == 0 or "missing required" not in r.stdout:
        fails.append("spec_gate accepted thin spec")
    long_spec = td / "long.md"
    long_spec.write_text(template + "\n".join(f"filler {i}" for i in range(40)))
    r = gate(str(long_spec))
    if r.returncode == 0 or "one page" not in r.stdout:
        fails.append("spec_gate accepted over-long spec")
    gem = td / "gemini.md"
    gem.write_text(template.replace(
        "Owner: <one agent lane>.", "Owner: gemini. Validators: gemini."))
    r = gate(str(gem))
    if r.returncode == 0 or "Gemini" not in r.stdout:
        fails.append("spec_gate accepted Gemini as owner/validator")
    r = gate(str(td / "does-not-exist.md"))
    if r.returncode == 0:
        fails.append("spec_gate accepted missing file")

# T-058-4: QA cycle1 defects 6-7 — multi-line / "not"-exempt Gemini role
# assignments and per-criterion test-ID/Given-When-Then are enforced.
with tempfile.TemporaryDirectory() as td:
    td = pathlib.Path(td)
    probes = {
        "gemini-next-line.md": template.replace(
            "Validators named at Build start: qa-playwright +",
            "Validators:\ngemini +"),
        "gemini-not-exempt.md": template.replace(
            "Owner: <one agent lane>.",
            "Owner: gemini, not backend. Validators: gemini, not qa."),
        "ac-no-test-id.md": template.replace(" (Test: T-XXX-2)", ""),
        "ac-no-then.md": template.replace(
            "Then <honest failure behaviour>", "<honest failure behaviour>"),
    }
    for name, body in probes.items():
        f = td / name
        f.write_text(body)
        r = gate(str(f))
        if r.returncode == 0:
            fails.append(f"spec_gate accepted probe {name}")
    ok = td / "gemini-dormant-ok.md"
    ok.write_text(template + "\nGemini is dormant, never named owner "
                  "or validator.\n")
    r = gate(str(ok))
    if r.returncode:
        fails.append("spec_gate rejected dormant-Gemini mention: "
                     + r.stdout[-300:])

# T-058-5 (#256): negation must bind to the role it negates. A negation
# aimed at another role ("not qa", "never qa", "Not qa: ...") must not
# exempt a positive Gemini role; a negation bound to Gemini's own role
# ("Gemini is not owner") must not false-positive.
with tempfile.TemporaryDirectory() as td:
    td = pathlib.Path(td)
    reject = [
        "Gemini is owner, not qa.",
        "Gemini is owner, never qa.",
        "Not qa: Gemini is owner.",
        "Gemini is owner, not validator.",
        "Gemini is reviewer, not owner.",
        "Owner: gemini, not qa.",
        "No qa role here: Gemini is validator.",
        # Negation bound to one role must not exempt a second role
        # asserted for Gemini later in the same clause (#256 retry1).
        "Gemini is not owner but is validator.",
        "Gemini is not qa but is owner.",
        "Gemini is not owner and reviewer.",
        "Gemini is not owner but reviewer.",
        "Gemini is never owner, but is escalation.",
        "Gemini is no longer owner but validator.",
        "Gemini is not owner, validator.",
        # List/contrast forms (#256 retry2): negation aimed at another
        # agent, or a contrast marker, must not exempt Gemini's role.
        "Validators: qa-playwright, not architect, gemini.",
        "Owner is not architect but Gemini.",
        "Gemini is never owner yet is escalation.",
        "Gemini is not owner, however validator.",
        "Validators: qa-playwright, architect, gemini.",
        "Validators: not architect, gemini.",
        "Owner: not architect but gemini.",
        "Gemini, not architect, is owner.",
        "Gemini is not owner, yet validator.",
        "Gemini is never validator, however owner.",
        "Escalation: coordinator, not architect, gemini.",
        "Gemini isn't owner, however validator.",
        "Gemini, rather than architect, is owner.",
        "Validators named: qa-playwright, gemini.",
        # Semicolon forms (#256 retry3): a semicolon is clause-internal,
        # it must not sever a role list or an asserted role from Gemini.
        "Validators: qa-playwright; gemini.",
        "Gemini is not owner; nevertheless is validator.",
        "Gemini is not owner; is validator.",
        "Validators: qa-playwright; architect; gemini.",
        "Validators: qa-playwright; not architect; gemini.",
        "Owner: architect; gemini.",
        "Gemini is not validator; nevertheless is owner.",
        "Assign Gemini as owner.",
    ]
    accept = [
        "Gemini is not owner, architect is owner.",
        "Gemini is not qa, architect is owner.",
        "Gemini is not owner, architect is validator.",
        "Gemini is neither owner nor validator.",
        "Gemini is not owner or validator.",
        "Gemini is not owner/validator.",
        "Gemini is never named owner, validator or reviewer.",
        "Gemini is retired and removed, never named owner or validator.",
        "Validators: not gemini, qa-playwright.",
        "Validators: qa-playwright, not gemini.",
        "Owner is architect, not Gemini.",
        "Owner is not Gemini but architect.",
        "Gemini is not owner, however architect is validator.",
        "Gemini is never owner yet is not validator.",
        "Gemini, not architect, is not owner.",
        # Semicolon neighbours + imperative negation (#256 retry3):
        # bound negation after a semicolon, and "never/do not assign
        # Gemini as <role>", are prohibitions, not assertions.
        "Validators: qa-playwright; not gemini.",
        "Gemini is not owner; is not validator.",
        "Gemini is retired; architect is owner.",
        "Owner: architect; Gemini is not validator.",
        "Never assign Gemini as owner.",
        "Do not assign Gemini as owner.",
        "Never name Gemini validator.",
        "Do not assign Gemini as owner or validator.",
    ]
    for i, sentence in enumerate(reject):
        f = td / f"neg-reject-{i}.md"
        f.write_text(template + "\n" + sentence + "\n")
        r = gate(str(f))
        if r.returncode == 0 or "Gemini" not in r.stdout:
            fails.append(f"spec_gate accepted negated-other-role: {sentence}")
    for i, sentence in enumerate(accept):
        f = td / f"neg-accept-{i}.md"
        f.write_text(template + "\n" + sentence + "\n")
        r = gate(str(f))
        if r.returncode:
            fails.append(f"spec_gate rejected bound negation: {sentence}: "
                         + r.stdout[-300:])

print("FAIL", fails) if fails else print(
    "spec writing standard pass (T-058-1/2/3/4/5)")
sys.exit(1 if fails else 0)
