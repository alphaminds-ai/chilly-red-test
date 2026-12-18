#!/usr/bin/env python3
import pathlib, re, sys
root=pathlib.Path(__file__).resolve().parent.parent
fails=[]
for p in [root/'specs/048-devsecops-evolution.md',root/'docs/DEVSECOPS-EVOLUTION.md']:
    if not p.exists(): fails.append(f'missing {p.relative_to(root)}')
text=(root/'docs/DEVSECOPS-EVOLUTION.md').read_text() if (root/'docs/DEVSECOPS-EVOLUTION.md').exists() else ''
for term in ['Trunk-based','Policy as code','provenance','self-service','observability','DORA','Live parked','dry-run ON']:
    if term.lower() not in text.lower(): fails.append(f'missing term {term}')
for p in (root/'.github/workflows').glob('*.yml'):
    for line in p.read_text().splitlines():
        m=re.search(r'uses:\s*([^@\s]+)@([^\s#]+)',line)
        if m and not re.fullmatch(r'[0-9a-f]{40}',m.group(2)): fails.append(f'unpinned action {p.name}: {line.strip()}')
print('FAIL',fails) if fails else print('policy gate pass')
sys.exit(1 if fails else 0)
