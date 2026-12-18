# Assembly-Line Optimization (SPEC-043; seven-stage mapping SPEC-059)

Audit note 2026-12-18: this file was absent on main when SPEC-059 audited
the repo, so it is created here with the SPEC-043 rules as recorded in the
factory skill, remapped to the seven stages. Live parked, dry-run ON.
Gemini retired/removed (2026-12-18, supersedes SPEC-056 dormant): no way-out, review, or next-owner role;
blocker way-outs = Coordinator + Architect.

## Pull system (gates unchanged)
Pull not push; stop starting, start finishing. CONWIP max 9 active
packages. Downstream slot pulls defect > In Review > High. No new
Intake/Design while Build/Quality full; ready queue refills only to 6.
Validators named at Build start; QA/Security/Defect parallel shift-left on
PR diff + nightly full hunt; small PR, branch age ≤4h.

## Seven-stage mapping (SPEC-059, supersedes 8-station wording)
- Line A build queue, stages 01–04: 01 Requirements & Analysis (ready
  cap 6), 02 Design & Architecture (cap 2), 03 Planning & Decomposition,
  04 Implementation & Build (WIP cap 3, 1/lane, 1 expedite defect inside
  cap). Control/service roles (`coordinator`, `scrum-master`,
  `sdlc-management`, `notion-linear` tracker) are services, not queues.
- Line B validation, stage 05 Tests & Verification: queue cap 6, active
  cap 3, backpressure at cap — Line A stops starting new build artifacts,
  coordinator escalates oldest validation item.
- Line C release/operate, stages 06–07: 06 Deployment & Release (release
  queue cap 2, validated artifacts only, staging auto, live Sohail
  approval), 07 Operations & Maintenance (monitoring plan in
  `docs/stages/07-operations.md`, feedback 07 -> 01).

Old SPEC-049 numbering (Line A stages 1–5, Line B stage 6, Line C stage 7)
and SPEC-022 8 stations are superseded; caps and backpressure preserved.

## SLA
Ready ≤4h, Design ≤1h, Build ≤4h, review pickup/ACK ≤15m, verdict ≤1h,
internal blocked escalate 30m, dashboard refresh ≤10m, agent updates 30m
(`docs/FACTORY-SLA.md`). External blockers take no slot.

## Automation
Status -> spawn/lease, PR -> CI/QA/Security parallel, green + evidence ->
merge, deploy -> smoke + Playwright, fail -> defect + rollback, idle >60s
watchdog, dispatcher 5m (SPEC-055), tracker 30m park/age/sync, dashboard
stale >10m defect.

## Metrics
Throughput Done/day, cycle p50, WIP age/queue-vs-cap, first-pass CI,
defect escape/false-Done, SLA breaches, MTTD/MTTR, change-failure rate,
token per validated outcome (proxy labelled estimate,
`docs/TOKEN-MONITORING.md`). Unknown = unknown.

Index: `docs/SEVEN-STAGE-ASSEMBLY-LINE.md`. Spec:
`specs/059-seven-stage-assembly-line.md`. Validator:
`tests/agents/test_seven_stage_assembly_line.py`.
