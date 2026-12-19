#!/usr/bin/env python3
import pathlib, subprocess, sys
root=pathlib.Path(__file__).resolve().parents[2]
fails=[]
for p in ['specs/048-devsecops-evolution.md','docs/DEVSECOPS-EVOLUTION.md','scripts/policy_gate.py','scripts/dora_metrics.py']:
    if not (root/p).exists(): fails.append('missing '+p)
r=subprocess.run([sys.executable,'scripts/policy_gate.py'],cwd=root,capture_output=True,text=True)
if r.returncode: fails.append('policy_gate: '+r.stdout[-300:])
r=subprocess.run([sys.executable,'scripts/dora_metrics.py'],cwd=root,input='[{"lead_time_hours":2,"failed":false,"recovery_hours":1}]',capture_output=True,text=True)
if '"deployments": 1' not in r.stdout: fails.append('dora: '+r.stdout[-300:])
print('FAIL',fails) if fails else print('devsecops evolution pass')
sys.exit(1 if fails else 0)
