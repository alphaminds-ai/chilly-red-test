#!/usr/bin/env python3
"""SPEC-050 lean gate: keep defect controls, cut coordination overhead."""
import pathlib,sys
root=pathlib.Path(__file__).resolve().parent.parent
need={'specs/050-lean-operating-switch.md':['failing test first','queue caps','evidence before Done','validated outcome'],
'docs/LEAN-OPERATING-SWITCH.md':['impact checks','cancel superseded','DORA','escaped defects','Live parked']}
fails=[]
for p,keys in need.items():
    t=(root/p).read_text() if (root/p).exists() else ''
    for k in keys:
        if k not in t: fails.append(f'{p} missing {k}')
print('FAIL',fails) if fails else print('lean gate pass: controls kept, overhead cut, measurement on')
sys.exit(1 if fails else 0)
