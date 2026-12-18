#!/usr/bin/env python3
import pathlib,sys
root=pathlib.Path(__file__).resolve().parents[2]
active="coordinator product scrum-master sdlc-management architect ui-ux-design theme-build backend supplier-api data-engineering database-admin wordpress-platform cicd-devsecops qa-playwright defect-hunter pentest-security growth-localization support-chatbot payments legal-compliance notion-linear".split()
aliases={"user-stories":"product","browser-github":"cicd-devsecops","release-manager":"cicd-devsecops","finance-billing":"payments","tdd-sdd":"sdlc-management","incident-oncall":"cicd-devsecops","mail-role-email":"support-chatbot","seo-backlinks":"growth-localization","localization":"growth-localization","performance-accessibility":"qa-playwright","plugin-build":"backend","analytics":"data-engineering","catalog-data":"data-engineering"}
reg=(root/"docs/AGENTS-REGISTRY.md").read_text(); co=(root/".github/CODEOWNERS").read_text(); fails=[]
assert len(active)==21  # SPEC-060 Gemini retired/removed (22 -> 21)
for s in active:
    if s not in reg: fails.append(f"{s} not in registry")
    if not (root/f"agents/{s}.md").exists(): fails.append(f"{s} charter missing")
    if f"# Agent: {s}" not in co: fails.append(f"{s} not in CODEOWNERS")
for a,t in aliases.items():
    if f"`{a}`->`{t}`" not in reg: fails.append(f"alias {a}->{t} missing")
    if ("SPEC-016" not in (root/f"agents/{a}.md").read_text() and "SPEC-022" not in (root/f"agents/{a}.md").read_text()): fails.append(f"alias charter {a} not marked")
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
for phrase in ["SPEC-022","Software Factory","21 active","Factory Director","Quality Engineer","data-engineering","growth-localization"]:
    if phrase not in reg: fails.append(f"factory phrase {phrase} missing registry")
if not (root/"specs/022-software-factory-reconsolidation.md").exists(): fails.append("SPEC-022 missing")
if not (root/"docs/SOFTWARE-FACTORY-OPERATING-MODEL.md").exists(): fails.append("factory doc missing")
print("FAIL",fails) if fails else print("agent registry pass: 21 active agents (SPEC-060), 13 merged aliases")
sys.exit(1 if fails else 0)
