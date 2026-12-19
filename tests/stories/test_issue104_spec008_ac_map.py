#!/usr/bin/env python3
"""Issue #104: every SPEC-008 Wave 1-2 acceptance row maps to a test ID,
no orphan AC, and no stale Linear/Notion/Gemini source references."""
import pathlib, re, sys
root = pathlib.Path(__file__).resolve().parents[2]
spec = (root / 'specs/008-product-wave1-2.md').read_text()
fails = []
# Acceptance rows: table rows between Entry gate and Wave 2 exit sections.
body = spec.split('## Entry gate')[1].split('Wave 2 exit')[0]
rows = [l for l in body.splitlines()
        if l.startswith('|') and '---' not in l and 'Acceptance test' not in l]
if len(rows) != 17:
    fails.append(f'expected 17 acceptance rows, found {len(rows)}')
for r in rows:
    if not re.search(r'T-(E2E|INT|API|SEC)-[A-Z0-9]+', r):
        fails.append('orphan AC (no test ID): ' + r[:90])
# The five orphans found 2026-12-19 must carry their assigned IDs.
for tid in ('T-INT-G04', 'T-INT-W1AC', 'T-INT-DEP01', 'T-E2E-RTL01', 'T-E2E-PERF01'):
    if tid not in spec:
        fails.append(f'missing assigned test ID {tid}')
# Stale sources: Linear/Notion/Gemini only in the superseded/retired note.
for i, line in enumerate(spec.splitlines(), 1):
    low = line.lower()
    if any(w in low for w in ('linear', 'notion', 'gemini')):
        if not any(k in low for k in ('superseded', 'retired', 'disconnected')):
            fails.append(f'stale reference line {i}: {line[:90]}')
if fails:
    print('FAIL issue104_spec008_ac_map'); [print(' -', f) for f in fails]; sys.exit(1)
print(f'issue104_spec008_ac_map ok ({len(rows)} acceptance rows, 0 orphans)')
