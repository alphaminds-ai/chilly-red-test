#!/usr/bin/env python3
"""SPEC-060: Gemini retired/removed — not in roster, assignment, next-owner, watchdog."""
import ast, pathlib, sys
root=pathlib.Path(__file__).resolve().parents[2]
fails=[]
if (root/"agents/gemini.md").exists(): fails.append("agents/gemini.md still exists")
reg=(root/"docs/AGENTS-REGISTRY.md").read_text()
if "Active 21:" not in reg or "SPEC-060" not in reg: fails.append("registry active-21/SPEC-060 missing")
active_line=[l for l in reg.splitlines() if l.startswith("Active 21:")]
if not active_line or "gemini" in active_line[0]: fails.append("gemini in active roster line")
if "| `gemini` |" in reg: fails.append("gemini registry row present")
co=(root/".github/CODEOWNERS").read_text()
if "gemini" in co.lower(): fails.append("gemini in CODEOWNERS")
readme=(root/"agents/README.md").read_text()
if "gemini.md" in readme: fails.append("gemini charter linked in agents/README")
# watchdog: KNOWN excludes gemini, DORMANT empty, never spawn/notify it
wd=root/"scripts/idle_watchdog.py"
if not wd.exists(): fails.append("scripts/idle_watchdog.py missing")
else:
    tree=ast.parse(wd.read_text()); vals={}
    for node in tree.body:
        if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name):
            try: vals[node.targets[0].id]=ast.literal_eval(node.value)
            except Exception:
                if node.targets[0].id=="KNOWN":
                    # set("...".split()) form
                    vals["KNOWN"]=set(node.value.args[0].func.value.value.split())
    if "gemini" in vals.get("KNOWN",set()): fails.append("gemini in watchdog KNOWN")
    if vals.get("DORMANT"): fails.append(f"watchdog DORMANT not empty: {vals.get('DORMANT')}")
    if "gemini" in wd.read_text().lower().replace("gemini retired/removed",""): fails.append("operative gemini mention in watchdog")
# pull wiring / operative docs: never next owner, replacement owners named
for doc in ("docs/PULL-WIRING.md","docs/KEEP-FIX-REBUILD-DECISION-TREE.md","docs/SOFTWARE-FACTORY-OPERATING-MODEL.md"):
    t=(root/doc).read_text()
    if "SPEC-060" not in t: fails.append(f"{doc} missing SPEC-060")
    if "Coordinator + Architect" not in t: fails.append(f"{doc} missing replacement owners")
pw=(root/"docs/PULL-WIRING.md").read_text()
if "never a next owner" not in pw: fails.append("pull-wiring next-owner ban missing")
# no operative charter assigns Gemini
for f in sorted((root/"agents").glob("*.md")):
    for line in f.read_text().splitlines():
        low=line.lower()
        if "gemini" in low and "retired" not in low and "historical" not in low:
            fails.append(f"{f.name}: operative gemini line: {line[:90]}")
print("FAIL",fails) if fails else print("gemini retired pass: roster 21, no charter/CODEOWNERS/watchdog/next-owner")
sys.exit(1 if fails else 0)
