# Stage 05 Tests & Verification (SPEC-059)

Owner: qa-playwright. Agents: `qa-playwright` (owner), `pentest-security`, `defect-hunter`, `ui-ux-design` — parallel slices, never serial.
Index: `docs/SEVEN-STAGE-ASSEMBLY-LINE.md`. Live parked, dry-run ON.
Gemini retired/removed (2026-12-18, supersedes SPEC-056 dormant) — never owner/validator/next owner here.

## Purpose
Verify against acceptance criteria independently of the builder: functional, security, defect, and frontend slices in parallel (formerly Stage 6 parallel quality, `docs/STAGE6-PARALLEL-QUALITY.md`).

## Trigger
PR + HANDOFF comment with next-owner labels (SPEC-055); dispatcher spawns unacked validators.

## Agent execution
Test suites (`tests/run.py` full at PR gate), security scans (Gitleaks/Semgrep/Trivy/zizmor, ZAP staging), multimodal UI checks: Playwright CLI screenshots mobile/tablet/desktop, light + dark manual toggle, hard refresh, every visible control exercised, dummy/no-effect control fails naming the control.

## Inputs
Stage 04 PR, CI green, HANDOFF with pickup/verdict deadlines.

## Outputs
Test reports & coverage logs attached to the PR/issue (report paths, CI run IDs, screenshot defect list or zero defects).

## Versioned artifact
Test reports & coverage logs attached to the PR/issue (report paths, CI run IDs, screenshot defect list or zero defects).

## Entry gate
Stage 04 PR, CI green, HANDOFF with pickup/verdict deadlines.

## Exit gate
QA verdict PASS + Security verdict PASS, each with evidence ≤1h; defect-hunter retest of fixed defects; no Done without QA + Security evidence; FAIL returns a deduplicated defect to Line A via Stage 01.

## SLA
Pickup/ACK ≤15m, verdict ≤1h each parallel; validation queue cap 6, active cap 3, backpressure at cap.

## Evidence
Verdict comments, test report/coverage log paths, Playwright evidence, defect fingerprints. Unknown = unknown; no claim without a link/path/run ID.

## Handoff (all stages, SPEC-055 pull wiring)
Finisher, same turn the job is done: set status + next-owner agent labels,
post HANDOFF comment (handoff_at, next owners, pickup-ACK due +15m, verdict
due +1h), release lease, spawn/notify next owners — never wait for
tracker/coordinator. Receiver ACKs immediately (`ACK <agent> <time
Asia/Dubai> lease-30m` + heartbeat lease), updates ≤30m, verdict PASS/FAIL
+ evidence ≤1h. Blocked >30m escalates to Coordinator + Architect.
Gemini is retired/removed (2026-12-18, supersedes SPEC-056 dormant): never a next owner, validator, or escalation.
Live parked, dry-run ON.

## References
`docs/STAGE6-PARALLEL-QUALITY.md`, `docs/OWASP-DEVSECOPS-CHECKLIST.md`, `docs/FACTORY-SLA.md`, `docs/PULL-WIRING.md`.
