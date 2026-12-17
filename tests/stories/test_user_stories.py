#!/usr/bin/env python3
"""Validate SPEC-004 user stories: personas, As a/I want/So that, GWT, test IDs, P0/P1."""
import pathlib, re, sys
root = pathlib.Path(__file__).resolve().parents[2]
text = (root / 'specs/004-user-stories.md').read_text()
fails = []
for persona in ('## Customer', '## Reseller', '## Affiliate', '## Admin', '## Supplier ops'):
    if persona not in text: fails.append(f'missing persona {persona}')
stories = re.findall(r'^### (US-[A-Z]+\d+) \[(P[01])\]', text, re.M)
if len(stories) < 25: fails.append(f'only {len(stories)} stories')
ids = [s[0] for s in stories]
if len(ids) != len(set(ids)): fails.append('duplicate story IDs')
for sid in ids:
    block = text.split(f'### {sid}')[1].split('###')[0]
    if 'As a' not in block or 'I want' not in block or 'so that' not in block.lower():
        fails.append(f'{sid} missing As a/I want/So that')
    if 'Given' not in block or 'When' not in block or 'Then' not in block:
        fails.append(f'{sid} missing Given/When/Then')
    if not re.search(r'\(Test: T-', block):
        fails.append(f'{sid} missing test mapping')
p0 = sum(1 for _, p in stories if p == 'P0'); p1 = len(stories) - p0
if p0 == 0 or p1 == 0: fails.append('need both P0 and P1')
print('FAIL', fails) if fails else print(f'user stories pass: {len(stories)} stories P0={p0} P1={p1}')
sys.exit(1 if fails else 0)
