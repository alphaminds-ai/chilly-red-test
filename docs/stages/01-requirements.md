# Stage 01 Requirements & Analysis (SPEC-059)

Owner: product. Agents: `product` (owner), `reverse-engineering`, `sdlc-management`, `coordinator`; consults `architect`, `legal-compliance`.
Index: `docs/SEVEN-STAGE-ASSEMBLY-LINE.md`. Live parked, dry-run ON.
Gemini retired/removed (2026-12-18, supersedes SPEC-056 dormant) — never owner/validator/next owner here.

## Purpose
Turn a request, defect, or Stage 07 feedback item into testable, unambiguous requirements before any design or build starts.

## Trigger
GitHub issue opened/updated (Issues trigger / webhook-style dispatch per SPEC-057, PR #251); Stage 07 incident ticket feedback 07 -> 01; Sohail direction.

## Agent execution
Design subagents (Stage 02) pull only when ambiguities are flagged upfront and either resolved or explicitly listed as open questions with an owner; lawful clean-room pattern research only (`reverse-engineering`: public behaviour/docs, no copying, no bypass, no decompilation, no secret extraction).

## Inputs
GitHub issue with problem, scope/non-goals, affected pages/controls/plugins.

## Outputs
`requirements.md` committed to the feature branch, or the repo equivalent per slice, versioned in Git (issue + commit SHA identify the version).

## Versioned artifact
`requirements.md` committed to the feature branch, or the repo equivalent per slice, versioned in Git (issue + commit SHA identify the version).

## Entry gate
GitHub issue with problem, scope/non-goals, affected pages/controls/plugins.

## Exit gate
Acceptance criteria in Given/When/Then with test IDs; ambiguity list empty or owned; Sohail approval recorded where paid/destructive/outward/live; named Stage 05 validators (`qa-playwright` + `pentest-security`).

## SLA
Ready ≤4h (SPEC-054); pickup/ACK ≤15m; verdict ≤1h.

## Evidence
Issue link, requirements.md commit, ambiguity list, approval record. Unknown = unknown; no claim without a link/path/run ID.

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
`docs/SEVEN-STAGE-ASSEMBLY-LINE.md`, `docs/SCRUM-SDLC-OPERATING-MODEL.md`, `docs/TDD-SDD.md`, `docs/PULL-WIRING.md`.
