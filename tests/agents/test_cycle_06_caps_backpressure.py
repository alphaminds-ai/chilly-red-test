#!/usr/bin/env python3
"""Cycle 06 caps-backpressure (SPEC-063, issue #250) T-063-1/2."""
import pathlib, sys
root=pathlib.Path(__file__).resolve().parents[2]
fails=[]
def check(path, needles):
    p=root/path
    if not p.exists(): fails.append(f'missing {path}'); return
    t=p.read_text(errors='ignore')
    for n in needles:
        if n not in t: fails.append(f'{path} missing {n!r}')
check('docs/SEVEN-STAGE-ASSEMBLY-LINE.md', ['CONWIP', 'backpressure'])
check('docs/ASSEMBLY-LINE-OPTIMIZATION.md', ['WIP'])
# SPEC-062 supersedes cycle-only auto-merge: every agent/* PR (cycle
# branches included) is gated by pr_merge_gate.py before --auto.
check('.github/workflows/auto-merge.yml', ['--auto', 'agent/*', 'pr_merge_gate.py'])
check('.github/workflows/cycle-tag.yml', ['v0.1.', 'release.yml'])
check('.github/workflows/factory-dispatch.yml', ['Retry failed workflow once', 'run_attempt == 1'])
check('.github/workflows/seven-stage-ops.yml', ['workflow_run', 'Deploy staging'])
check('.github/workflows/deploy.yml', ['docs/cycles/**'])
check('scripts/factory_handover.py', ['chain_cycle_stage06', 'dispatch_workflow'])
check('.github/workflows/cycle-tag.yml', ['workflow_dispatch', 'schedule'])
check('docs/FACTORY-AUTOMATION.md', ['07 -> 01', 'ACK due +15m', 'Rollback'])
check('docs/cycles/cycle-06/requirements.md', ['Stage 01','T-063-1'])
check('docs/cycles/cycle-06/tasks.mmd', ['flowchart'])
print('FAIL',fails) if fails else print('cycle 06 caps-backpressure pass')
sys.exit(1 if fails else 0)
