#!/usr/bin/env python3
import pathlib, subprocess, sys
root=pathlib.Path(__file__).resolve().parents[2]
fails=[]
for p in ["specs/047-stage6-parallel-quality.md","docs/STAGE6-PARALLEL-QUALITY.md","scripts/stage6_gate.py"]:
    if not (root/p).exists(): fails.append(p)
ci=(root/".github/workflows/ci.yml").read_text()
if "needs: quality" in ci: fails.append("serial qa")
for s in ["qa-playwright","pentest-security","defect-hunter","ui-ux-design","mini PC","30000"]:
    if s not in (root/"docs/STAGE6-PARALLEL-QUALITY.md").read_text() and s not in (root/"scripts/stage6_gate.py").read_text(): fails.append(s)
r=subprocess.run([sys.executable,"scripts/stage6_gate.py"],cwd=root,capture_output=True,text=True)
if r.returncode: fails.append(r.stdout[-500:])
print("FAIL",fails) if fails else print("stage6 parallel quality pass")
sys.exit(1 if fails else 0)
