#!/usr/bin/env python3
"""T-STORY-LOOP-01: SPEC-017 loop + backlog ideas complete, none pre-approved."""
import pathlib, re, sys
root = pathlib.Path(__file__).resolve().parents[2]
spec = (root/'specs/017-product-story-gemini-loop.md').read_text()
backlog = (root/'docs/PRODUCT-STORY-BACKLOG.md').read_text()
fails=[]
for k in ('product','gemini','Notion','dashboard','Sohail approval','No build','daily'):
    if k.lower() not in spec.lower(): fails.append(f'spec missing {k}')
ideas=re.findall(r'^### (IDEA-\d+-\d+)', backlog, re.M)
if len(ideas)<5: fails.append(f'only {len(ideas)} ideas')
for iid in ideas:
    block=backlog.split(f'### {iid}')[1].split('###')[0]
    for k in ('Persona:','As a','Given','When','Then','(Test: T-','Recommend:'):
        if k not in block: fails.append(f'{iid} missing {k}')
if 'Status: Approved' in backlog: fails.append('idea pre-approved')
print('FAIL',fails) if fails else print(f'product story loop pass: {len(ideas)} ideas awaiting Sohail')
sys.exit(1 if fails else 0)
