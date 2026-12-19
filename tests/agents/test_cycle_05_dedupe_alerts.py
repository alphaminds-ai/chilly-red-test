#!/usr/bin/env python3
"""Cycle 05 dedupe-alerts (SPEC-062, issue #250) T-062-1/2."""
import pathlib, sys
root=pathlib.Path(__file__).resolve().parents[2]
fails=[]
def check(path, needles):
    p=root/path
    if not p.exists(): fails.append(f'missing {path}'); return
    t=p.read_text(errors='ignore')
    for n in needles:
        if n not in t: fails.append(f'{path} missing {n!r}')
check('scripts/factory_handover.py', ['def alert_key', 'def comment_once', 'never resets'])
check('docs/cycles/cycle-05/requirements.md', ['Stage 01','T-062-1'])
check('docs/cycles/cycle-05/tasks.mmd', ['flowchart'])
print('FAIL',fails) if fails else print('cycle 05 dedupe-alerts pass')
sys.exit(1 if fails else 0)
