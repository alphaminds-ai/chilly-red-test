# Contract: <slice> (issue #N, PR #N)
Tier: full|short  Risk: payment|login|supplier|security|auth|secrets|provisioning|data-loss|ui|content
Owner: <builder> Validators: qa-playwright, pentest-security, defect-hunter
## Requires
- C-REQ-1: <precondition> | evidence: test:<path>#<id>
## Ensures
- C-ENS-1: <postcondition> | evidence: playwright:<path>#<id>
## Invariants (full tier)
- C-INV-1: <always true> | evidence: static:<path>#<id>
## Forbidden
- C-FOR-1: <must never happen, negative> | evidence: security:<path>#<id>
## Failure-rollback
- C-FAIL-1: <failure mode -> safe state/rollback, negative> | evidence: staging:<path>#<id>
## Evidence
- C-EV-1: exact head + CI run + countable verdicts recorded | evidence: test:<path>#<id>
Contract-change approved: <only if weakening vs base: product|architect name date>
