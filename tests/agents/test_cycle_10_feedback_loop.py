#!/usr/bin/env python3
"""Cycle 10 feedback-loop (SPEC-067, issue #250) T-067-1/2."""
import pathlib, sys
root=pathlib.Path(__file__).resolve().parents[2]
fails=[]
def check(path, needles):
    p=root/path
    if not p.exists(): fails.append(f'missing {path}'); return
    t=p.read_text(errors='ignore')
    for n in needles:
        if n not in t: fails.append(f'{path} missing {n!r}')
check('docs/SEVEN-STAGE-ASSEMBLY-LINE.md', ['07 -> 01', 'incident'])
check('.github/workflows/seven-stage-ops.yml', ['fingerprint', 'incident'])
check('docs/cycles/cycle-10/requirements.md', ['Stage 01','T-067-1'])
check('docs/cycles/cycle-10/tasks.mmd', ['flowchart'])
print('FAIL',fails) if fails else print('cycle 10 feedback-loop pass')
sys.exit(1 if fails else 0)
