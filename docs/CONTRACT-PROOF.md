# Contract-proof (lean, Rattle principle, not Rattle)
One contract per slice, reusing the acceptance-test map. No contract, no handover.
Checker: `python3 scripts/contract_check.py <contract.md> [--base <old.md>]` (exit 1 = blocked).
## Risk tiers
- FULL: payment, login, supplier, security, auth, secrets, provisioning, data-loss.
  All sections + at least one negative clause per section group (forbidden/failure).
- SHORT: UI/content only. Requires/Ensures/Forbidden/Failure-rollback/Evidence.
## Clause format (machine-checkable)
`- C-REQ-1: <clause> | evidence: test:<path>#<test-id>`
Evidence kinds: test, static, playwright, security, staging. Path must exist in repo;
`#id` if present must appear in that file. Unmapped/unknown/missing = handover blocked.
## Rules
- Builder cannot weaken: removing a clause, downgrading tier, or dropping a negative
  vs `--base` fails unless line `Contract-change approved: product|architect <name> <date>`.
- Validators check two things separately: (1) is this the right contract, including
  negatives; (2) does evidence at the exact head prove each clause. PASS needs both.
- Evidence-before-Done unchanged: exact head, red->green, CI, countable verdicts.
## Template
See docs/CONTRACT-TEMPLATE.md. Pilot: specs/contract-pilot-issue-201.md (already in-review).
## Measurement (honest)
Baseline before pilot: escaped defects / rework rounds / lead time / tokens-per-Done
are UNKNOWN (no per-agent metering). Record pilot values; claim improvement only
after >=5 contract slices vs comparable non-contract slices. Unknown stays unknown.
Live parked, provisioning dry-run ON. Staging only.
