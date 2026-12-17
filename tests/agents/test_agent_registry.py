#!/usr/bin/env python3
import pathlib,sys
root=pathlib.Path(__file__).resolve().parents[2]
active="ui-ux-design theme-build plugin-build qa-playwright pentest-security seo-backlinks supplier-api cicd-devsecops tdd-sdd notion-linear mail-role-email payments coordinator product analytics support-chatbot legal-compliance performance-accessibility localization incident-oncall gemini defect-hunter catalog-data wordpress-platform architect scrum-master sdlc-management database-admin backend".split()
aliases={"user-stories":"product","browser-github":"cicd-devsecops","release-manager":"cicd-devsecops","finance-billing":"payments"}
reg=(root/"docs/AGENTS-REGISTRY.md").read_text(); co=(root/".github/CODEOWNERS").read_text(); fails=[]
assert len(active)==29
for s in active:
    if s not in reg: fails.append(f"{s} not in registry")
    if not (root/f"agents/{s}.md").exists(): fails.append(f"{s} charter missing")
    if f"# Agent: {s}" not in co: fails.append(f"{s} not in CODEOWNERS")
for a,t in aliases.items():
    if f"`{a}`->`{t}`" not in reg: fails.append(f"alias {a}->{t} missing")
    if "SPEC-016" not in (root/f"agents/{a}.md").read_text(): fails.append(f"alias charter {a} not marked")
for phrase in ["Regular updates","highest-severity","GitHub","Linear","Notion"]:
    if phrase not in reg: fails.append(f"cadence phrase {phrase} missing")
for phrase in ["architect","SPEC-018","ARCHITECTURE-INTEGRATION"]:
    if phrase not in reg: fails.append(f"architect phrase {phrase} missing registry")
if not (root/"specs/018-architect-integration-ownership.md").exists(): fails.append("SPEC-018 missing")
if not (root/"docs/ARCHITECTURE-INTEGRATION.md").exists(): fails.append("architecture doc missing")
for phrase in ["scrum-master","sdlc-management","SPEC-019","SCRUM-SDLC"]:
    if phrase not in reg: fails.append(f"scrum/sdlc phrase {phrase} missing registry")
if not (root/"specs/019-scrum-sdlc-management.md").exists(): fails.append("SPEC-019 missing")
if not (root/"docs/SCRUM-SDLC-OPERATING-MODEL.md").exists(): fails.append("scrum/sdlc doc missing")
for phrase in ["database-admin","SPEC-020","DATABASE-ADMIN"]:
    if phrase not in reg: fails.append(f"database-admin phrase {phrase} missing registry")
if not (root/"specs/020-database-admin.md").exists(): fails.append("SPEC-020 missing")
if not (root/"docs/DATABASE-ADMIN-OPERATING-MODEL.md").exists(): fails.append("database-admin doc missing")
for phrase in ["backend","SPEC-021","BACKEND-OPERATING"]:
    if phrase not in reg: fails.append(f"backend phrase {phrase} missing registry")
if not (root/"specs/021-backend-agent.md").exists(): fails.append("SPEC-021 missing")
if not (root/"docs/BACKEND-OPERATING-MODEL.md").exists(): fails.append("backend doc missing")
charter=(root/"agents/ui-ux-design.md").read_text()
if "custom.google-stitch" not in charter: fails.append("Stitch access not recorded")
print("FAIL",fails) if fails else print("agent registry pass: 29 active agents, 4 merged aliases")
sys.exit(1 if fails else 0)
