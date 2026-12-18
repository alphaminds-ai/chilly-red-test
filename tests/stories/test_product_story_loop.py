#!/usr/bin/env python3
"""T-STORY-LOOP-01: SPEC-017 loop + backlog ideas complete, decisions recorded."""
import pathlib, re, sys
root = pathlib.Path(__file__).resolve().parents[2]
spec = (root/'specs/017-product-story-gemini-loop.md').read_text()
backlog = (root/'docs/PRODUCT-STORY-BACKLOG.md').read_text()
fails=[]
for k in ('product','RETIRED/SUPERSEDED','SPEC-060','Notion','dashboard','Sohail approval','No build','daily'):
    if k.lower() not in spec.lower(): fails.append(f'spec missing {k}')
ideas=re.findall(r'^### (IDEA-\d+-\d+)', backlog, re.M)
if len(ideas)<5: fails.append(f'only {len(ideas)} ideas')
for iid in ideas:
    block=backlog.split(f'### {iid}')[1].split('###')[0]
    for k in ('Persona:','As a','Given','When','Then','(Test: T-','Recommend:'):
        if k not in block: fails.append(f'{iid} missing {k}')
for k in ('Status: Approved by Sohail','Status: Approved research-only by Sohail','Status: Deferred by Sohail','Status: Rejected by Sohail'):
    if k not in backlog: fails.append(f'decision missing {k}')
print('FAIL',fails) if fails else print(f'product story loop pass: {len(ideas)} ideas, Sohail decisions recorded')
sys.exit(1 if fails else 0)
