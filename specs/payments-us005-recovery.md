# US-005 payments slice — gateway visibility + failed/expired recovery (#145, ALP-62)
Story: #145 | Owner: payments -> Validators: qa-playwright, pentest-security, architect | Budget: S
Problem: crypto/card-via-wallet must never show-then-fail, and a failed/expired
payment must be recoverable without double-charge or double-provisioning.
Scope in: fail-closed gateway visibility guard, recovery state/summary/retry
decision, idempotency key, IPN verification decision (simulated payloads only).
Scope out: live charge/order/provisioning (dry-run ON, live parked), NOWPayments
eligibility/card claims (unresolved — no live-money claim), reading/printing keys.
AC1 Given gateway disabled or not configured, when checkout renders, then the
  NOWPayments option is absent and no order is created for it.
  (Test: us005_gateway_hidden_when_disabled_or_unconfigured)
AC2 Given a simulated failed/expired payment, when the customer returns, then
  exact plan/days/qty/total, a clear failed/expired state and an idempotent
  retry path are shown; paid/processing orders are never retryable.
  (Test: us005_recovery_state_and_summary, us005_retry_idempotency_key)
AC3 Given an IPN callback, when signature, amount, currency, payment-id or
  idempotency does not match, then it is rejected fail-closed (no state change).
  (Test: us005_ipn_fail_closed)
Files: wp-content/plugins/chilly-payments-nowpayments/ (guard only; the gateway
  itself stays the vendor/WooCommerce integration), tests/payments/.
  Configured=true is supplied by backend via the
  `chilly_payments_nowpayments_configured` filter only after Sohail-entered
  keys exist and eligibility is confirmed; default is false (fail-closed).
Gate: red->green wired test (tests/run.py) + CI PHP lint; Playwright visual and
  security verdicts are the named validators' step, not claimed here.
Rollback: deactivate/remove the guard plugin; no data migration, no orders touched.
