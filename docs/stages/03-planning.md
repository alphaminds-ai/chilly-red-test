# Stage 03 Planning & Decomposition (SPEC-059)

Owner: scrum-master + sdlc-management. Agents: `scrum-master`, `sdlc-management`, `product`, `coordinator`, `architect`; named validators `qa-playwright` + `pentest-security`.
Index: `docs/SEVEN-STAGE-ASSEMBLY-LINE.md`. Live parked, dry-run ON.
Gemini retired/removed (2026-12-18, supersedes SPEC-056 dormant) — never owner/validator/next owner here.

## Purpose
Break the spec into atomic, dependency-ordered, parallel-ready tasks so independent work runs simultaneously inside WIP caps and nothing starts that cannot finish.

## Trigger
Stage 02 exit gate PASS + HANDOFF to `scrum-master`/`sdlc-management`.

## Agent execution
Orchestrator (`coordinator` with Scrum/SDLC) decomposes: one owner per task/file/PR, dependencies explicit, validators named at build start (shift-left), epics are containers never In Progress, CONWIP max 9, Build WIP 3.

## Inputs
Stage 02 specs.md (`specs/NNN-*.md`) + acceptance/test IDs.

## Outputs
`tasks.mmd` dependency graph (Mermaid) committed with the slice, versioned in Git.

## Versioned artifact
`tasks.mmd` dependency graph (Mermaid) committed with the slice, versioned in Git.

## Entry gate
Stage 02 specs.md (`specs/NNN-*.md`) + acceptance/test IDs.

## Exit gate
Every task atomic with owner, dependency order, parallel-ready marking, entry/exit gate, and named validators; ready queue ≤6; no new Intake/Design while Build/Quality full (pull, not push).

## SLA
Ready queue ≤4h; ACK ≤15m; verdict ≤1h; tracker 30m parks excess WIP.

## Evidence
tasks.mmd commit, queue/cap snapshot, validator names on the issue. Unknown = unknown; no claim without a link/path/run ID.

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
`docs/SCRUM-SDLC-OPERATING-MODEL.md`, `docs/ASSEMBLY-LINE-OPTIMIZATION.md`, `docs/FACTORY-SLA.md`, `docs/PULL-WIRING.md`.
