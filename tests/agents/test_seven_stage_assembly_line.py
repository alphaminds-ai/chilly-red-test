#!/usr/bin/env python3
"""SPEC-059 seven-stage assembly line validator (wired into tests/run.py)."""
import pathlib, re, sys
root = pathlib.Path(__file__).resolve().parents[2]
fails = []
def read(p):
    f = root / p
    if not f.exists():
        fails.append(f"missing {p}")
        return ""
    return f.read_text()
STAGES = [
    ("01", "Requirements & Analysis", "docs/stages/01-requirements.md", "requirements.md"),
    ("02", "Design & Architecture", "docs/stages/02-design.md", "specs.md"),
    ("03", "Planning & Decomposition", "docs/stages/03-planning.md", "tasks.mmd"),
    ("04", "Implementation & Build", "docs/stages/04-implementation.md", "feature branch"),
    ("05", "Tests & Verification", "docs/stages/05-tests.md", "test reports"),
    ("06", "Deployment & Release", "docs/stages/06-deployment.md", "release tag"),
    ("07", "Operations & Maintenance", "docs/stages/07-operations.md", "incident ticket"),
]
# Operative roster: registry agent labels minus retired/removed gemini (supersedes SPEC-056 dormant).
ACTIVE = ["architect","backend","cicd-devsecops","coordinator","data-engineering",
 "database-admin","defect-hunter","growth-localization","legal-compliance",
 "notion-linear","payments","pentest-security","product","qa-playwright",
 "reverse-engineering","scrum-master","sdlc-management","supplier-api",
 "support-chatbot","theme-build","ui-ux-design","wordpress-platform"]
index = read("docs/SEVEN-STAGE-ASSEMBLY-LINE.md")
rows = [l for l in index.splitlines() if re.match(r"\| 0[1-7] \|", l)]
if len(rows) != 7:
    fails.append(f"index must list exactly 7 stages, found {len(rows)}")
for num, name, md, artifact in STAGES:
    if name not in index: fails.append(f"index missing stage {name}")
    if md not in index: fails.append(f"index missing {md}")
    if artifact not in index: fails.append(f"index missing artifact {artifact}")
    txt = read(md)
    for needle in ("## Trigger", "## Agent execution", "## Versioned artifact",
                   "## Entry gate", "## Exit gate", "## SLA", "## Evidence",
                   "HANDOFF", "ACK", "heartbeat", "verdict", artifact):
        if needle.lower() not in txt.lower(): fails.append(f"{md} missing {needle}")
for agent in ACTIVE:
    if f"`{agent}`" not in index:
        fails.append(f"active agent {agent} not assigned in index")
for line in index.splitlines():
    low = line.lower()
    if "gemini" in low and not any(w in low for w in
            ("retired", "removed", "never", "excluded", "minus", "not ")):
        fails.append(f"gemini not marked retired/removed/excluded: {line[:90]}")
if "07 -> 01" not in index: fails.append("index missing feedback 07 -> 01")
for needle in ("Line A", "stages 01–04", "Line B", "stage 05", "Line C",
               "stages 06–07", "cap 6", "active", "cap 3", "cap 2",
               "backpressure", "supersedes the 8-station"):
    if needle not in index: fails.append(f"index missing three-lines {needle}")
ops = read("docs/stages/07-operations.md")
for needle in ("staging-only", "production", "Sohail", "synthetic", "TLS",
               "DNS", "DAST", "cache/session", "dashboard", "token budget",
               "restore", "DKIM", "webhook dry-run", "5–10m", "30m", "2h",
               "Daily", "Weekly", "fingerprint", "ACK ≤30m", "root cause",
               "rollback", "07 -> 01", "Minutes", "MTTD", "MTTR",
               "change-failure", "escaped defects"):
    if needle.lower() not in ops.lower():
        fails.append(f"07-operations missing monitoring {needle}")
spec = read("specs/059-seven-stage-assembly-line.md")
for needle in ("SPEC-059", "#250", "requirements.md", "tasks.mmd",
               "07 -> 01", "retired/removed"):
    if needle not in spec: fails.append(f"spec missing {needle}")
for doc in ("docs/AGENTS-REGISTRY.md",
            "docs/SOFTWARE-FACTORY-OPERATING-MODEL.md",
            "docs/ASSEMBLY-LINE-OPTIMIZATION.md"):
    txt = read(doc)
    if "SEVEN-STAGE-ASSEMBLY-LINE" not in txt:
        fails.append(f"{doc} missing seven-stage mapping")
    if "07" not in txt or "Operations" not in txt:
        fails.append(f"{doc} missing stage 07 Operations")
run = read("tests/run.py")
if "test_seven_stage_assembly_line.py" not in run:
    fails.append("tests/run.py does not wire seven-stage test")

ci = read(".github/workflows/ci.yml")
for needle in ("PHP lint, secret scan, TDD, OWASP and asset build",
               "QA gate (Playwright)", "Stage 01-03", "Stage 04", "Stage 05",
               "stage01-03-requirements-specs-tasks", "pull_request"):
    if needle not in ci: fails.append(f"ci.yml missing {needle}")
ops_wf = read(".github/workflows/seven-stage-ops.yml")
for needle in ("Stage 07", "schedule", "workflow_dispatch", "stage07-incident-report", "fingerprint", "HANDOFF"):
    if needle not in ops_wf: fails.append(f"seven-stage-ops.yml missing {needle}")
deploy = read(".github/workflows/deploy.yml")
for needle in ("Stage 06", "stage06-release-changelog", "Deploy to staging via FTPS"):
    if needle not in deploy: fails.append(f"deploy.yml missing {needle}")
if "seven_stage_gate.py" not in ci: fails.append("ci.yml missing seven_stage_gate")
print("FAIL", fails) if fails else print("seven-stage assembly line checks pass: 7 stages, 22 agents, gemini retired/removed, 07->01")
sys.exit(1 if fails else 0)
