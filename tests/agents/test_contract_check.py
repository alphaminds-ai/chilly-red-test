#!/usr/bin/env python3
import pathlib, sys, tempfile
sys.path.insert(0,'scripts')
from contract_check import check
ROOT=pathlib.Path(__file__).resolve().parents[2]
def run(text, base=None):
    with tempfile.TemporaryDirectory() as d:
        p=pathlib.Path(d)/'c.md'; p.write_text(text)
        b=None
        if base:
            b=pathlib.Path(d)/'b.md'; b.write_text(base)
        return check(p, ROOT, b)
FULL="""# Contract: x
Tier: full  Risk: payment
## Requires
- C-REQ-1: a | evidence: test:tests/run.py#TDD
## Ensures
- C-ENS-1: b | evidence: playwright:scripts/qa_gate.mjs#checkout
## Invariants
- C-INV-1: c | evidence: static:tests/run.py#specs
## Forbidden
- C-FOR-1: never d | evidence: security:scripts/security_gate.py#secret
## Failure-rollback
- C-FAIL-1: fail safe | evidence: staging:scripts/qa_gate.mjs#checkout
## Evidence
- C-EV-1: exact head | evidence: test:tests/run.py#TDD
"""
assert run(FULL)==[], run(FULL)
assert any('unmapped' in e for e in run(FULL.replace(' | evidence: test:tests/run.py#TDD','',1)))
assert any('missing' in e for e in run(FULL.replace('tests/run.py#TDD','tests/nope.py#x',1)))
assert any('full tier' in e for e in run(FULL.replace('Tier: full','Tier: short')))
assert any('weakened' in e for e in run(FULL.replace('- C-FOR-1: never d | evidence: security:scripts/security_gate.py#secret\n',''), base=FULL))
assert not any('weakened' in e for e in run(FULL.replace('- C-FOR-1: never d | evidence: security:scripts/security_gate.py#secret\n','')+'Contract-change approved: architect sohail 2026-12-19\n', base=FULL))
SHORT="""# Contract: ui
Tier: short  Risk: ui
## Requires
- C-REQ-1: a | evidence: test:tests/run.py#TDD
## Ensures
- C-ENS-1: b | evidence: playwright:scripts/qa_gate.mjs#checkout
## Forbidden
- C-FOR-1: never | evidence: static:tests/run.py#specs
## Failure-rollback
- C-FAIL-1: revert | evidence: staging:scripts/qa_gate.mjs#checkout
## Evidence
- C-EV-1: head | evidence: test:tests/run.py#TDD
"""
assert run(SHORT)==[], run(SHORT)
# Pilot #201 must BLOCK until coupon custom-checkout test exists (honest missing proof)
pilot=check(ROOT/'specs/contract-pilot-issue-201.md', ROOT)
assert any('C-ENS-2' in e for e in pilot), pilot
print('contract_check tests pass; pilot201 blocked as expected:', pilot)
