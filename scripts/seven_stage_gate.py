#!/usr/bin/env python3
"""SPEC-059 deterministic gate for stages 01-03 artifacts.

01 requirements/spec artifact, 02 design contract, 03 planning tasks.mmd.
Writes seven-stage-report.json (uploaded as CI artifact). No network.
"""
import json, pathlib, sys
root = pathlib.Path(__file__).resolve().parents[1]
checks = []
def check(stage, name, ok, detail=""):
    checks.append({"stage": stage, "check": name, "ok": bool(ok), "detail": detail})
index = root / "docs/SEVEN-STAGE-ASSEMBLY-LINE.md"
check("01", "requirements index + stage MD", index.exists() and
      (root / "docs/stages/01-requirements.md").exists())
specs = sorted((root / "specs").glob("[0-9]*.md"))
check("01", "spec artifact present (specs.md = specs/NNN-*.md)", len(specs) >= 3,
      f"{len(specs)} specs")
check("02", "design contract docs", (root / "docs/ARCHITECTURE-INTEGRATION.md").exists()
      and (root / "docs/stages/02-design.md").exists())
latest = specs[-1].read_text() if specs else ""
check("02", "latest spec has acceptance criteria",
      "Acceptance" in latest or "acceptance" in latest, specs[-1].name if specs else "")
tasks = list(root.rglob("tasks.mmd"))
bad = [str(t.relative_to(root)) for t in tasks
       if not t.read_text().lstrip().startswith(("graph", "flowchart", "sequenceDiagram"))]
check("03", "tasks.mmd dependency graph valid when present", not bad,
      f"{len(tasks)} tasks.mmd, bad={bad}")
check("03", "planning stage MD", (root / "docs/stages/03-planning.md").exists())
report = {"spec": "SPEC-059", "stages": ["01", "02", "03"], "checks": checks,
          "ok": all(c["ok"] for c in checks)}
(root / "seven-stage-report.json").write_text(json.dumps(report, indent=2))
print(json.dumps(report, indent=2))
sys.exit(0 if report["ok"] else 1)
