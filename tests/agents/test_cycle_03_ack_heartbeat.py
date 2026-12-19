#!/usr/bin/env python3
"""Cycle 03 ack-heartbeat (SPEC-060, issue #250) T-060-1/2."""
import pathlib, sys
root=pathlib.Path(__file__).resolve().parents[2]
fails=[]
def check(path, needles):
    p=root/path
    if not p.exists(): fails.append(f'missing {path}'); return
    t=p.read_text(errors='ignore')
    for n in needles:
        if n not in t: fails.append(f'{path} missing {n!r}')
check('scripts/factory_handover.py', ['ACK_DUE_MIN, ACK_CEILING_MIN, VERDICT_DUE_MIN = 15, 30, 60', 'VALIDATORS'])
check('docs/PULL-WIRING.md', ['ACK', 'HANDOFF head=<40-hex-sha>',
      'ACK <agent> <time Asia/Dubai> lease-30m head=<40-hex-sha>',
      'VERDICT PASS <agent> head=<40-hex-sha>',
      'VERDICT FAIL <agent> head=<40-hex-sha>',
      'ACK and VERDICT go on', 'Pickup <=15m, ACK ceiling <=30m, verdict'])
check('docs/DISPATCHER.md', ['Spawn on HANDOFF',
      'fingerprint item+lane+head', 'No countable `ACK <agent>'])
check('docs/cycles/cycle-03/requirements.md', ['Stage 01','T-060-1'])
check('docs/cycles/cycle-03/tasks.mmd', ['flowchart'])
print('FAIL',fails) if fails else print('cycle 03 ack-heartbeat pass')
sys.exit(1 if fails else 0)
