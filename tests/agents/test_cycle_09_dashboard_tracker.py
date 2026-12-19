#!/usr/bin/env python3
"""Cycle 09 dashboard-tracker (SPEC-066, issue #250) T-066-1/2."""
import pathlib, sys
root=pathlib.Path(__file__).resolve().parents[2]
fails=[]
def check(path, needles):
    p=root/path
    if not p.exists(): fails.append(f'missing {path}'); return
    t=p.read_text(errors='ignore')
    for n in needles:
        if n not in t: fails.append(f'{path} missing {n!r}')
check('docs/SEVEN-STAGE-ASSEMBLY-LINE.md', ['dashboard'])
check('docs/PULL-WIRING.md', ['HANDOFF'])
check('docs/cycles/cycle-09/requirements.md', ['Stage 01','T-066-1'])
check('docs/cycles/cycle-09/tasks.mmd', ['flowchart'])
print('FAIL',fails) if fails else print('cycle 09 dashboard-tracker pass')
sys.exit(1 if fails else 0)
