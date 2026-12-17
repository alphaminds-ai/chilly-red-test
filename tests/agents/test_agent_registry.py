#!/usr/bin/env python3
import pathlib,sys
root=pathlib.Path(__file__).resolve().parents[2]
slugs="ui-ux-design theme-build plugin-build qa-playwright pentest-security seo-backlinks supplier-api cicd-devsecops tdd-sdd user-stories notion-linear browser-github mail-role-email payments coordinator product analytics support-chatbot legal-compliance finance-billing release-manager performance-accessibility localization incident-oncall gemini defect-hunter".split()
reg=(root/"docs/AGENTS-REGISTRY.md").read_text(); co=(root/".github/CODEOWNERS").read_text(); fails=[]
for s in slugs:
    if s not in reg: fails.append(f"{s} not in registry")
    if not (root/f"agents/{s}.md").exists(): fails.append(f"{s} charter missing")
    if f"# Agent: {s}" not in co: fails.append(f"{s} not in CODEOWNERS")
charter=(root/"agents/ui-ux-design.md").read_text()
if "custom.google-stitch" not in charter or "custom.google-stitch" not in reg: fails.append("ui-ux-design Stitch access not recorded")
print("FAIL",fails) if fails else print(f"agent registry pass: {len(slugs)} agents")
sys.exit(1 if fails else 0)
