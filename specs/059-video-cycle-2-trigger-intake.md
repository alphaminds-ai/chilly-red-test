# SPEC-59 Video cycle 2: Trigger intake
Status: Ready | Owner: coordinator | Date: 2026-12-18 | Issue: #250 | Type: slice

## Problem
Cycle 2 of 10 must prove GitHub issues/issue_comment/pull_request triggers record the event and never execute PR-head code end to end, not by intention.

## Scope
In: trigger, this spec, wired test, build, PR, CI/Security, validators,
merge, staging smoke, Done or defect. Non-scope: live, spend, new product UI.

## Acceptance criteria (Given/When/Then)
- AC1 Given the cycle trigger fires, When the slice runs, Then GitHub issues/issue_comment/pull_request triggers record the event and never execute PR-head code. (Test: T-59-1)
- AC2 Given CI or a validator fails, When verdict is recorded, Then a defect is filed and Done is withheld. (Test: T-59-2)

## Test IDs / test plan
T-59-1/2 via tests/agents/test_factory_handover.py wired in tests/run.py, plus spec_gate on this file.

## Affected pages/controls/plugins
Affected pages/controls/plugins: none (factory docs/scripts only, no UI).

## Security/privacy
No secrets, no PR-head code with a write token, least-privilege permissions.
Gemini is retired/removed and never owner or validator (SPEC-056).

## Error/empty/loading states
Error/empty/loading: empty evidence is a failure; unknown stays unknown.

## Rollout/rollback
Rollout/rollback: staging test.blackbyte.net only; rollback by revert PR.
Live chilly.red parked, provisioning dry-run ON.

## Evidence
Issue, PR, CI/Security run IDs, validator verdict comments, staging smoke
result recorded in the cycle table. Unknown stated as unknown.

## Owner/validators
Owner: coordinator. Validators named at Build start: qa-playwright +
pentest-security + defect-hunter in parallel. Ack + heartbeat + evidence.

## Risk gate
Stop for Sohail approval before live change, spend or dry-run OFF,
destructive step, credentials, legal/pricing, outward communication.
