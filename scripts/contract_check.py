#!/usr/bin/env python3
"""Contract-proof checker: every clause mapped to machine-checkable evidence.
Unmapped clause, missing section, or unapproved weakening -> exit 1 (handover blocked)."""
import pathlib, re, sys
FULL_RISKS={'payment','login','supplier','security','auth','secrets','provisioning','data-loss'}
KINDS={'test','static','playwright','security','staging'}
SECTIONS_FULL=['Requires','Ensures','Invariants','Forbidden','Failure-rollback','Evidence']
SECTIONS_SHORT=['Requires','Ensures','Forbidden','Failure-rollback','Evidence']
CLAUSE=re.compile(r'^-\s+(C-[A-Z]+-\d+):\s*(.+?)\s*\|\s*evidence:\s*([a-z]+):([^\s#]+)(?:#(\S+))?\s*$')
ANYCLAUSE=re.compile(r'^-\s+(C-[A-Z]+-\d+):')

def parse(text):
    tier=(re.search(r'^Tier:\s*(full|short)',text,re.M) or [None,None])[1]
    risk=(re.search(r'Risk:\s*([a-z-]+)',text) or [None,None])[1]
    sections={}; cur=None; clauses=[]; unmapped=[]
    for line in text.splitlines():
        m=re.match(r'^##\s+(.+)$',line)
        if m: cur=m.group(1).strip(); sections.setdefault(cur,[]); continue
        c=CLAUSE.match(line)
        if c:
            clauses.append(dict(id=c.group(1),section=cur,kind=c.group(3),path=c.group(4),anchor=c.group(5)))
            if cur: sections[cur].append(c.group(1))
        elif ANYCLAUSE.match(line):
            unmapped.append(ANYCLAUSE.match(line).group(1))
    approved=bool(re.search(r'^Contract-change approved:\s*(product|architect)\s+\S+\s+\d{4}-\d{2}-\d{2}',text,re.M))
    return tier,risk,sections,clauses,unmapped,approved

def check(path, root, base=None):
    text=pathlib.Path(path).read_text(); errors=[]
    tier,risk,sections,clauses,unmapped,approved=parse(text)
    if not tier: errors.append('missing Tier: full|short')
    if risk in FULL_RISKS and tier!='full': errors.append(f'risk {risk} requires full tier')
    need=SECTIONS_FULL if tier=='full' else SECTIONS_SHORT
    for s in need:
        if not sections.get(s): errors.append(f'section {s} missing or has no mapped clause')
    for u in unmapped: errors.append(f'{u} unmapped: no machine-checkable evidence')
    ids=[c['id'] for c in clauses]
    if len(ids)!=len(set(ids)): errors.append('duplicate clause ids')
    for c in clauses:
        if c['kind'] not in KINDS: errors.append(f"{c['id']} unknown evidence kind {c['kind']}")
        p=pathlib.Path(root)/c['path']
        if not p.exists(): errors.append(f"{c['id']} evidence path missing: {c['path']}")
        elif c['anchor'] and c['anchor'] not in p.read_text(errors='ignore'):
            errors.append(f"{c['id']} evidence anchor not found: {c['path']}#{c['anchor']}")
    if tier=='full':
        for s in ('Forbidden','Failure-rollback'):
            if not sections.get(s): errors.append(f'full tier needs negative clauses in {s}')
    if base:
        bt,_,_,bclauses,_,_=parse(pathlib.Path(base).read_text())
        removed={c['id'] for c in bclauses}-{c['id'] for c in clauses}
        weakened=bool(removed) or (bt=='full' and tier!='full')
        if weakened and not approved:
            errors.append(f'contract weakened {sorted(removed)} without product/architect approval')
    return errors

if __name__=='__main__':
    args=[a for a in sys.argv[1:] if not a.startswith('--')]
    base=sys.argv[sys.argv.index('--base')+1] if '--base' in sys.argv else None
    root=sys.argv[sys.argv.index('--root')+1] if '--root' in sys.argv else '.'
    errs=check(args[0],root,base)
    print('\n'.join('BLOCK '+e for e in errs) if errs else 'CONTRACT OK')
    sys.exit(1 if errs else 0)
