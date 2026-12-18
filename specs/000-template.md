# SPEC-XXX: Title (one page, max 60 lines; standard: docs/SPEC-WRITING-STANDARD.md)
Status: Draft | Owner: <agent-slug> | Date: YYYY-MM-DD | Issue: #NNN | Type: slice

## Problem
Who hurts and what breaks, with evidence (issue/defect/data). Plain sentences.

## Scope / Non-scope
In: the one slice being built.
Non-scope: explicitly out, including anything a reader might assume is in.

## Acceptance criteria (Given/When/Then)
- AC1 Given <starting state>, When <action>, Then <observable result>. (Test: T-XXX-1)
- AC2 Given <error/edge state>, When <action>, Then <honest failure behaviour>. (Test: T-XXX-2)

## Test IDs / test plan
Failing test first (red), then build (green). Wired test: tests/<area>/test_<name>.py
in tests/run.py. Unit/integration/API-mock/Playwright QA gate as applicable.

## Affected pages/controls/plugins
Pages: <paths or none + why>. Controls: <every interactive control exercised>.
Plugins/theme: <surfaces>. UI: mobile/tablet/desktop, light + dark, hard refresh.

## Security/privacy
Capability/nonce/ownership, validation, fail-closed, PII/data handling, secrets
never in Git/chat/logs, rate limit; or explicit none + why.

## Error/empty/loading states
Error: <what user sees>. Empty: <what user sees>. Loading: <what user sees>.
Honest states only; no dummy/no-effect controls, no fabricated data.

## Rollout/rollback
Staging first (test.blackbyte.net); flag/host gate if any; rollback = revert or
previous artifact; data/migration note. Live parked, dry-run ON.

## Evidence
PR number, CI/Security run IDs, wired test output red->green, Playwright
screenshots + defect list (UI), staging smoke. Unknown stated as unknown.

## Owner/validators
Owner: <one agent lane>. Validators named at Build start: qa-playwright +
pentest-security + defect-hunter in parallel (+ ui-ux-design for UI,
architect sign-off for integration/UI). Ack + heartbeat + evidence.

## Risk gate
Stop for Sohail approval before: live change, spend/dry-run OFF, destructive or
irreversible step, credentials/scopes, legal/pricing, outward communication.
Triggers in this slice: <none, or list them>.
