# Contract: coupon entry cart+custom checkout (issue #201, already in-review, no new pull)
Tier: full  Risk: payment
Owner: backend Validators: qa-playwright, pentest-security, defect-hunter
## Requires
- C-REQ-1: valid affiliate coupon exists and cart has an eligible item | evidence: test:tests/guards/test_checkout_routing_guards.py#need
## Ensures
- C-ENS-1: coupon applies on cart and total updates server-side | evidence: playwright:scripts/qa_gate.mjs#checkout-journey
- C-ENS-2: coupon applies on the custom checkout that replaces WooCommerce checkout block | evidence: test:tests/defects/test_issue201_coupon_custom_checkout.py#coupon_custom_checkout
## Invariants
- C-INV-1: displayed total always equals server total after coupon | evidence: static:tests/guards/test_checkout_routing_guards.py#forbid
## Forbidden
- C-FOR-1: invalid/expired coupon must never discount (negative) | evidence: security:tests/guards/test_checkout_routing_guards.py#forbid
- C-FOR-2: dry-run stays on, no real order or provisioning (negative) | evidence: staging:scripts/qa_gate.mjs#checkout
## Failure-rollback
- C-FAIL-1: coupon service error leaves cart unchanged and shows error, no partial discount (negative) | evidence: test:tests/guards/test_checkout_routing_guards.py#need
## Evidence
- C-EV-1: exact head, CI run, countable PASS verdicts on PR itself | evidence: test:tests/run.py#TDD
