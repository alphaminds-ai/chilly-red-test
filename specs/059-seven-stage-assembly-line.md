# SPEC-059 Seven-stage assembly line
Issue #250. Sohail directed 2026-12-18. Live parked, dry-run ON, private
`alphaminds-ai/chilly-red-test` only, Linear/Notion read-only, personal
GitHub never. Gemini retired/removed (2026-12-18, supersedes SPEC-056 dormant): no call, no next-owner role.

## Problem
Factory docs used 8-station wording (SPEC-022) and old stage numbering
(SPEC-049: validation = Stage 6, operate = Stage 7), which no longer match
Sohail's seven-stage line. Stage ownership, artifacts, gates, and the
operations monitoring plan were not in one auditable place.

## Scope
In: index `docs/SEVEN-STAGE-ASSEMBLY-LINE.md`; stage MDs
`docs/stages/01-requirements.md` … `07-operations.md`, each naming trigger,
agent execution, versioned artifact, gate/evidence, SLA, handoff;
`docs/ASSEMBLY-LINE-OPTIMIZATION.md` (absent on main at audit, created);
seven-stage mapping appended to `docs/AGENTS-REGISTRY.md` and
`docs/SOFTWARE-FACTORY-OPERATING-MODEL.md`; wired validator
`tests/agents/test_seven_stage_assembly_line.py`; CI stage mapping
(`ci.yml` Stage 01-03 gate + Stage 04/05 steps, `deploy.yml` Stage 06,
`seven-stage-ops.yml` Stage 07 schedule/dispatch, stable required
job names, per-stage artifacts, deduplicated failure incident ticket).
Out: Muse Code subscription/API key (not approved — adaptation to the
current Muse factory, dispatcher fix per SPEC-055/SPEC-057); live deploy
or live monitoring claim; Gemini reactivation without Sohail explicit new-agent approval plus latest-model verification; weakening protected roles.

## Seven stages and artifacts
01 Requirements & Analysis — `requirements.md` per slice, ambiguity
flagging upfront, GitHub Issues trigger/webhook-style dispatch (SPEC-057).
02 Design & Architecture — `specs.md` = `specs/NNN-*.md` alongside code,
architecture/DB schema/API contracts vs repo standards.
03 Planning & Decomposition — `tasks.mmd` dependency graph, atomic
dependency-ordered parallel-ready tasks.
04 Implementation & Build — feature branch per atomic task, parallel
workers on isolated branches/worktrees where supported, WIP caps kept.
05 Tests & Verification — test reports & coverage logs, security scans,
multimodal UI checks vs acceptance criteria.
06 Deployment & Release — release tag & changelog, deterministic GitHub
Actions CI/CD, staging auto, live only after Sohail approval, dry-run ON.
07 Operations & Maintenance — auto-generated incident ticket, deduplicated,
named owner; continuous monitoring plan in `docs/stages/07-operations.md`
(staging-only while live parked, production-ready gate named); feedback
07 -> 01.

## Three lines, caps preserved
Line A stages 01–04 build queue (CONWIP 9, Build WIP 3, ready cap 6,
Design cap 2); Line B stage 05 validation (queue cap 6, active cap 3,
backpressure); Line C stages 06–07 release/operate (release queue cap 2,
validated artifacts only). Supersedes SPEC-049 stage numbering and
SPEC-022 8-station wording; caps/backpressure unchanged.

## Acceptance criteria
- AC1 Given the index, when read, then exactly seven stages are listed,
  each with owner, validators, agents, stage MD, artifact, entry/exit
  gates, and SLA. (Test: T-059-1)
- AC2 Given each stage MD, when checked, then trigger, agent execution,
  versioned artifact name, gate/evidence, SLA, and HANDOFF ACK/heartbeat/
  verdict are present. (Test: T-059-2)
- AC3 Given the operative roster (22 agents, retired/removed `gemini` excluded),
  when mapped, then every agent holds ≥1 stage or control/service role and
  Gemini is never owner/validator/next owner. (Test: T-059-3)
- AC4 Given Stage 07, when an incident occurs, then a deduplicated ticket
  with severity/owner/ACK ≤30m is created and feedback 07 -> 01 is opened;
  monitoring is labelled staging-only until Sohail approves live.
  (Test: T-059-4)
- AC5 Given the three lines, when caps are hit, then backpressure applies
  exactly as SPEC-049 (queue 6 / active 3 / release 2). (Test: T-059-5)

## Test plan
`tests/agents/test_seven_stage_assembly_line.py` wired into `tests/run.py`;
full `python3 tests/run.py` in CI; QA + Security verdicts on the PR.

## Rollback
Revert the PR; docs/test only, no runtime, staging, or live effect.
