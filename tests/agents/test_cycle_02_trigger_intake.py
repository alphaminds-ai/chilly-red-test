#!/usr/bin/env python3
"""Cycle 02 trigger-intake (SPEC-059, issue #250) T-059-1/2."""
import pathlib, sys
root=pathlib.Path(__file__).resolve().parents[2]
fails=[]
def check(path, needles):
    p=root/path
    if not p.exists(): fails.append(f'missing {path}'); return
    t=p.read_text(errors='ignore')
    for n in needles:
        if n not in t: fails.append(f'{path} missing {n!r}')
check('.github/workflows/factory-dispatch.yml', ['issues:', 'issue_comment:', 'pull_request:', 'ref: main', 'never execute PR-head code'])
check('docs/FACTORY-TRIGGERS.md', ['factory-handoff'])
check('docs/cycles/cycle-02/requirements.md', ['Stage 01','T-059-1'])
check('docs/cycles/cycle-02/tasks.mmd', ['flowchart'])
print('FAIL',fails) if fails else print('cycle 02 trigger-intake pass')
sys.exit(1 if fails else 0)
