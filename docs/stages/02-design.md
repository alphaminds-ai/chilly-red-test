# Stage 02 Design & Architecture (SPEC-059)

Owner: architect. Agents: `architect` (owner), `ui-ux-design`, `theme-build`, `backend`, `supplier-api`, `database-admin`, `data-engineering`; consult `pentest-security`.
Index: `docs/SEVEN-STAGE-ASSEMBLY-LINE.md`. Live parked, dry-run ON.
Gemini retired/removed (2026-12-18, supersedes SPEC-056 dormant) — never owner/validator/next owner here.

## Purpose
Draft architecture, database schemas, and API contracts against repo standards before build; responsive/error/empty/loading/security states defined, failing test named.

## Trigger
Stage 01 exit gate PASS + HANDOFF to `architect`.

## Agent execution
Design subagents draft in parallel by surface (experience, frontend, backend, integration, data) under Architect contract/ADR; single owner per file; native WordPress/WooCommerce first, custom code only for gaps.

## Inputs
Stage 01 requirements.md + acceptance criteria + named validators.

## Outputs
`specs.md` committed alongside code — in this repo that is `specs/NNN-*.md` (both names mean the same versioned artifact).

## Versioned artifact
`specs.md` committed alongside code — in this repo that is `specs/NNN-*.md` (both names mean the same versioned artifact).

## Entry gate
Stage 01 requirements.md + acceptance criteria + named validators.

## Exit gate
Architect contract/ADR signed off; schema/API contracts vs repo standards; design tokens/screens where UI; security states reviewed by `pentest-security` consult; failing test identified.

## SLA
Design ≤1h (SPEC-054); Design WIP cap 2; ACK ≤15m, verdict ≤1h.

## Evidence
specs/NNN commit, ADR/contract links, failing-test ID. Unknown = unknown; no claim without a link/path/run ID.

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
`docs/ARCHITECTURE-INTEGRATION.md`, `docs/TDD-SDD.md`, `docs/OWASP-CAPABILITY-PLAN.md`, `specs/000-template.md`.
