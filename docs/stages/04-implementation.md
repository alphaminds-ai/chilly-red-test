# Stage 04 Implementation & Build (SPEC-059)

Owner: lane owner per task (single owner). Agents: `theme-build`, `backend`, `supplier-api`, `wordpress-platform`, `data-engineering`, `payments`, `growth-localization`, `support-chatbot` (lane owners, single-owner per task/file).
Index: `docs/SEVEN-STAGE-ASSEMBLY-LINE.md`. Live parked, dry-run ON.
Gemini retired/removed (2026-12-18, supersedes SPEC-056 dormant) — never owner/validator/next owner here.

## Purpose
Implement one atomic task at a time per lane, test-first, small PR, branch age ≤4h.

## Trigger
Stage 03 task pulled when a downstream slot is free (Line A cap) + HANDOFF/lease.

## Agent execution
Parallel workers on isolated branches/worktrees where supported; independent tasks run simultaneously within Build WIP cap 3 (1 per lane, 1 expedite defect inside cap); developer runs impact tests + lint + secret scan + changed-page Playwright before review; dry-run ON, no live orders/spend.

## Inputs
Stage 03 exit: atomic task, owner, failing test, named validators.

## Outputs
Feature branch per atomic task (`agent/<slug>/<short-task>`), versioned commits with `Agent: <slug>` trailer.

## Versioned artifact
Feature branch per atomic task (`agent/<slug>/<short-task>`), versioned commits with `Agent: <slug>` trailer.

## Entry gate
Stage 03 exit: atomic task, owner, failing test, named validators.

## Exit gate
PR open referencing the issue/spec; CI green (lint, secret scan, tests/run.py, security gate); red→green wired test; HANDOFF to Stage 05 validators same turn.

## SLA
Build slice/branch ≤4h, heartbeat 30m, updates ≤30m; blocked escalate 30m.

## Evidence
PR link, CI run, test IDs, screenshot/report paths for UI slices. Unknown = unknown; no claim without a link/path/run ID.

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
`docs/TDD-SDD.md`, `docs/CICD.md`, `docs/OWASP-DEVSECOPS-CHECKLIST.md`, `docs/PULL-WIRING.md`.
