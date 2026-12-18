# SPEC-058: Spec-writing upgrade (architect/product, 2026-12-18)
Status: In review | Owner: architect | Date: 2026-12-18 | Type: slice

## Problem
Specs varied in shape; acceptance, states, security, evidence and
validators were sometimes missing, so defects and false Done escaped
to validation or to Sohail. No deterministic check caught a thin spec.

## Scope / Non-scope
In: docs/SPEC-WRITING-STANDARD.md, specs/000-template.md upgrade,
scripts/spec_gate.py, wired test, registry section binding all lanes.
Non-scope: rewriting historical specs, editing 23 charters
individually (registry section covers all), any product/UI code.

## Acceptance criteria (Given/When/Then)
- AC1 Given a new spec from the template, When spec_gate.py runs,
  Then it passes only with every required section present. (Test: T-058-1)
- AC2 Given a spec missing a section, over 60 lines, or naming Gemini
  as validator, When the gate runs, Then it fails naming the fault. (Test: T-058-2)
- AC3 Given CI runs tests/run.py, When the wired test executes, Then
  standard, template, registry and gate behaviour are all asserted. (Test: T-058-3)
- AC4 Given multi-line or "not"-worded Gemini role assignment, or a
  criterion without Given/When/Then/test ID, When the gate runs, Then
  it fails per criterion; dormant mentions pass. (Test: T-058-4)

## Test IDs / test plan
T-058-1/2/3/4 in tests/agents/test_spec_writing_standard.py, wired in
tests/run.py; gate exercised on template, this spec, synthetic bad specs.

## Affected pages/controls/plugins
Pages: none (docs/tooling only). Controls: none. Plugins/theme: none.
No UI change, so no Playwright matrix for this slice.

## Security/privacy
No data, credentials or supplier access. Gate rejects Gemini as
owner/validator/reviewer/escalation (SPEC-056 dormant reassignment).

## Error/empty/loading states
Error: gate exits 1 listing each fault per file. Empty: no spec files
found is a failure, never a silent pass. Loading: not applicable (CLI).

## Rollout/rollback
Staging repo only via PR; rollback = revert PR. Live chilly.red
parked, provisioning dry-run ON, no spend, no credentials.

## Evidence
PR number, CI/Security run IDs and test output reported on the PR and
to the coordinator; unknown stated as unknown.

## Owner/validators
Owner: architect (with product). Validators: qa-playwright +
pentest-security + defect-hunter in parallel; architect sign-off.

## Risk gate
Stop for Sohail approval before: live change, spend/dry-run OFF,
destructive step, credentials/scopes, legal/pricing, outward send.
Triggers in this slice: none.
