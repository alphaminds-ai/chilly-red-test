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


# cycle1 probes (#256)
with tempfile.TemporaryDirectory() as td:
    td = pathlib.Path(td)
    for name, repl in [("neg-after-role","Owner: gemini, not backend. Validators: gemini, not qa."),
                       ("is-owner-not-qa","Gemini is owner, not qa."),
                       ("multiline","Validators:\n  gemini.")]:
        f = td/(name+".md"); f.write_text(template.replace("Owner: <one agent lane>.", repl))
        if gate(str(f)).returncode == 0: fails.append(f"spec_gate accepted {name}")
    f = td/"ac-no-id.md"; f.write_text(template.replace("(Test: T-XXX-2)",""))
    if gate(str(f)).returncode == 0: fails.append("spec_gate accepted AC without test ID")

print("FAIL", fails) if fails else print(
    "spec writing standard pass (T-058-1/2/3)")
sys.exit(1 if fails else 0)
