#!/usr/bin/env python3
"""Cycle 08 staging-smoke (SPEC-065, issue #250) T-065-1/2."""
import pathlib, sys
root=pathlib.Path(__file__).resolve().parents[2]
fails=[]
def check(path, needles):
    p=root/path
    if not p.exists(): fails.append(f'missing {path}'); return
    t=p.read_text(errors='ignore')
    for n in needles:
        if n not in t: fails.append(f'{path} missing {n!r}')
check('.github/workflows/seven-stage-ops.yml', ['test.blackbyte.net', 'synthetic', 'dry-run ON'])
check('.github/workflows/deploy.yml', ['Deploy staging', 'smoke'])
check('docs/cycles/cycle-08/requirements.md', ['Stage 01','T-065-1'])
check('docs/cycles/cycle-08/tasks.mmd', ['flowchart'])
print('FAIL',fails) if fails else print('cycle 08 staging-smoke pass')
sys.exit(1 if fails else 0)
