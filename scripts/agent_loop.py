#!/usr/bin/env python3
"""Validate autonomous loop wiring: registry, GitHub Actions, spec, guardrails."""
import pathlib,sys
r=pathlib.Path(__file__).resolve().parent.parent
checks={".github/workflows/deploy.yml": ["FTPS"], ".github/workflows/security.yml": ["Semgrep"], "specs/013-autonomous-devsecops-github-loop.md":["dry-run"], "docs/DEVSECOPS-AUTONOMOUS-LOOP.md":["25 agents"]}
bad=[]
for f,keys in checks.items():
 t=(r/f).read_text() if (r/f).exists() else ""
 bad += [f"{f}:{k}" for k in keys if k not in t]
agents=list((r/"agents").glob("*.md")); agents=[a for a in agents if a.name!="README.md"]
print(f"agent_loop: agents={len(agents)} missing={bad}")
sys.exit(1 if bad or len(agents)<25 else 0)
