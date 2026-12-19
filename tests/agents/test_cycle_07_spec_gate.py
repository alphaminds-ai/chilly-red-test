#!/usr/bin/env python3
"""Cycle 07 spec-gate (SPEC-064, issue #250) T-064-1/2."""
import pathlib, sys
root=pathlib.Path(__file__).resolve().parents[2]
fails=[]
def check(path, needles):
    p=root/path
    if not p.exists(): fails.append(f'missing {path}'); return
    t=p.read_text(errors='ignore')
    for n in needles:
        if n not in t: fails.append(f'{path} missing {n!r}')
check('specs/000-template.md', ['Acceptance'])
check('docs/SEVEN-STAGE-ASSEMBLY-LINE.md', ['requirements.md', 'specs.md', 'tasks.mmd'])
check('docs/cycles/cycle-07/requirements.md', ['Stage 01','T-064-1'])
check('docs/cycles/cycle-07/tasks.mmd', ['flowchart'])
print('FAIL',fails) if fails else print('cycle 07 spec-gate pass')
sys.exit(1 if fails else 0)
