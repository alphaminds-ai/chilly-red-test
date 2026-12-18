# Seven-Stage Assembly Line (SPEC-059, 2026-12-18)

Issue #250. Private `alphaminds-ai/chilly-red-test` only. Live chilly.red
parked, provisioning dry-run ON, Linear/Notion read-only retention,
personal GitHub never.

## Honest adaptation label

Sohail directed a seven-stage assembly line (video-aligned mapping supplied
2026-12-18) adapted to the **current Muse factory**: keep the current
factory, fix the dispatcher (SPEC-055 pull wiring, SPEC-057 triggers in
PR #251). No Muse Code subscription or API key is approved, and this
document makes no claim about Muse Code, Ember, or any 1M-context
feature. Stage artifact names below (`requirements.md`, `specs.md`,
`tasks.mmd`, feature branches, test reports, release tag, incident ticket)
are Sohail's mapping, implemented with this repo's equivalents
(`specs/NNN-*.md`, GitHub Issues/PRs, GitHub Actions) where named.

Gemini is RETIRED/REMOVED (2026-12-18, supersedes SPEC-056 dormant): never called, never a stage owner, validator,
next owner, reviewer, or escalation. Protected roles are not weakened:
Quality (`qa-playwright`), Security (`pentest-security`), Defect Hunter
(`defect-hunter`), Frontend (`ui-ux-design`/`theme-build`), Integration
(`supplier-api`/`backend`), Architect (`architect`) sign-off.

This model supersedes the 8-station wording (SPEC-022 stations
0 Control–7 Operate) and the old stage numbering in SPEC-049
(Line A stages 1–5, Line B stage 6, Line C stage 7). Queue caps and
backpressure from SPEC-049 are preserved under the new mapping below.

## The seven stages

| Stage | Name | Owner | Validators / consults | Agents | Stage MD | Versioned artifact | Entry gate | Exit gate | SLA |
|---|---|---|---|---|---|---|---|---|---|
| 01 | Requirements & Analysis | `product` | `architect`, `legal-compliance` consult | `product`, `reverse-engineering`, `sdlc-management`, `coordinator` | `docs/stages/01-requirements.md` | `requirements.md` per slice | GitHub issue opened | Ambiguities flagged/resolved, acceptance criteria testable, Sohail approval where paid/destructive/outward | Ready ≤4h |
| 02 | Design & Architecture | `architect` | `pentest-security` consult | `architect`, `ui-ux-design`, `theme-build`, `backend`, `supplier-api`, `database-admin`, `data-engineering` | `docs/stages/02-design.md` | `specs.md` = `specs/NNN-*.md` | Stage 01 exit | Contract/ADR, schema/API design vs repo standards, failing test named | Design ≤1h |
| 03 | Planning & Decomposition | `scrum-master` + `sdlc-management` | `qa-playwright`, `pentest-security` named validators | `scrum-master`, `sdlc-management`, `product`, `coordinator`, `architect` | `docs/stages/03-planning.md` | `tasks.mmd` dependency graph | Stage 02 exit | Atomic dependency-ordered parallel-ready tasks, single owner each, WIP caps respected | Ready queue ≤4h |
| 04 | Implementation & Build | lane owner per task | `architect` integration | `theme-build`, `backend`, `supplier-api`, `wordpress-platform`, `data-engineering`, `payments`, `growth-localization`, `support-chatbot` | `docs/stages/04-implementation.md` | feature branch per atomic task | Stage 03 exit, downstream slot free | PR open, CI green, red→green wired test | Build slice/branch ≤4h, heartbeat 30m |
| 05 | Tests & Verification | `qa-playwright` | `pentest-security`, `defect-hunter`, `ui-ux-design` parallel | `qa-playwright`, `pentest-security`, `defect-hunter`, `ui-ux-design` | `docs/stages/05-tests.md` | test reports & coverage logs | PR + HANDOFF (SPEC-055) | QA + Security verdict PASS with evidence, defect retest | Pickup/ACK ≤15m, verdict ≤1h |
| 06 | Deployment & Release | `cicd-devsecops` | `qa-playwright` smoke, `pentest-security` gate | `cicd-devsecops`, `wordpress-platform`, `qa-playwright`, `pentest-security` | `docs/stages/06-deployment.md` | release tag & changelog | Stage 05 PASS, checks green, no conflicts | Staging deploy + smoke PASS; live only after Sohail approval | Release queue cap 2 |
| 07 | Operations & Maintenance | `cicd-devsecops` (DevSecOps/SRE) | `pentest-security`, `qa-playwright` | `cicd-devsecops`, `defect-hunter`, `support-chatbot`, `payments`, `data-engineering`, `wordpress-platform`, `coordinator`, `notion-linear` tracker service | `docs/stages/07-operations.md` | auto-generated incident ticket (deduplicated, named owner) | Release on staging | Incident closed with root cause, or healthy cadence evidence | Incident ACK ≤30m, verdict per severity |

Feedback loop: **07 -> 01**. Every incident, defect escape, and support
theme from Stage 07 opens or updates a Stage 01 requirements item; nothing
is fixed straight from operations without re-entering the line.

## Three mechanisms embedded in all phases

Interpretation label: the three mechanisms were not named as a set in the
existing repo docs audited on main (2026-12-18), so they are defined here
from the binding docs that do exist:

1. **Handoff / ACK** — SPEC-055 pull wiring (`docs/PULL-WIRING.md`) +
   SPEC-057 triggers (PR #251, `docs/FACTORY-TRIGGERS.md` when merged):
   finisher sets status + next-owner labels + HANDOFF comment same turn,
   receiver ACKs ≤15m with heartbeat lease, verdict ≤1h. Assignment alone
   is not execution; ack + heartbeat + evidence is.
2. **Evidence gates** — `docs/TDD-SDD.md`, `docs/OWASP-DEVSECOPS-CHECKLIST.md`,
   `docs/FACTORY-SLA.md`: red→green wired test, CI, Playwright
   mobile/desktop light/dark, QA + Security verdicts. No Done without
   evidence; unknown = unknown.
3. **Observability / feedback** — `docs/TOKEN-MONITORING.md`,
   `docs/KEEP-FIX-REBUILD-DECISION-TREE.md`, Stage 07 monitoring plan:
   dashboard freshness ≤10m, token budgets per stage (proxy labelled
   estimate), incident/defect feedback 07 -> 01, keep/fix/rebuild tripwires
   escalate to Coordinator + Architect + Product (never Gemini, retired/removed).

## Three lines (queues) mapped to seven stages

Caps/backpressure preserved from SPEC-049 / SPEC-043; only the stage
numbering changes:

- **Line A — build queue: stages 01–04.** Continuous pull, CONWIP max 9
  active packages, Build WIP cap 3 (1 per lane, 1 expedite defect inside
  cap), Intake-ready cap 6, Design cap 2. Versioned artifact per slice
  committed to GitHub; Line A never waits for Stage 05 to prepare work.
- **Line B — validation: stage 05.** Independent parallel slices
  (functional, security, defect, frontend), build-to-validation queue
  cap 6, active validation cap 3 (separate from Build WIP 3),
  backpressure at cap: Line A stops starting new build artifacts and the
  coordinator escalates the oldest validation item. Oldest-first with
  expedite defect.
- **Line C — release/operate: stages 06–07.** Only validated artifacts
  enter; release queue cap 2. Staging auto-deploy + smoke; live only
  after Sohail approval; dry-run ON. Failed validation returns a defect
  to Line A via Stage 01; no bypass.

## Agent coverage

Every operative agent (22, registry labels minus retired/removed `gemini`) is
assigned to at least one stage above or a control/service role:
control = `coordinator`, `scrum-master`, `sdlc-management`; tracker service
= `notion-linear` (GitHub-first tracking; Linear/Notion read-only).
Validator: `tests/agents/test_seven_stage_assembly_line.py` wired into
`tests/run.py`.

## References (verified on main 2026-12-18)

`docs/AGENTS-REGISTRY.md`, `docs/SOFTWARE-FACTORY-OPERATING-MODEL.md`,
`docs/ARCHITECTURE-INTEGRATION.md`, `docs/SCRUM-SDLC-OPERATING-MODEL.md`,
`docs/TDD-SDD.md`, `docs/OWASP-DEVSECOPS-CHECKLIST.md`,
`docs/OWASP-CAPABILITY-PLAN.md`, `docs/CICD.md`, `docs/RELEASE.md`,
`docs/KEEP-FIX-REBUILD-DECISION-TREE.md`, `docs/FACTORY-SLA.md`,
`docs/PULL-WIRING.md`, `docs/TOKEN-MONITORING.md`,
`docs/THREE-INTERCONNECTED-ASSEMBLY-LINES.md` (caps; stage numbering
superseded by this document), `docs/STAGE6-PARALLEL-QUALITY.md` (parallel
validation slices; now Stage 05), `specs/056-gemini-dormant.md` (superseded; Gemini retired/removed).
Audit note: `docs/ASSEMBLY-LINE-OPTIMIZATION.md` and
`docs/SLICE-SPEC-TEMPLATE.md` were absent on main at audit time; the former
is created by SPEC-059, the latter is not referenced as existing.

## CI mapping (SPEC-059, seven stages in GitHub Actions)
Required job names/contexts kept stable (no protection weakening):
`PHP lint, secret scan, TDD, OWASP and asset build` and
`QA gate (Playwright)` unchanged; stage labels added in step/job names.
- 01 Requirements: `ci.yml` job `Stage 01-03 requirements design planning
  gate` (`scripts/seven_stage_gate.py`), artifact
  `stage01-03-requirements-specs-tasks`. Trigger: pull_request/push.
- 02 Design: same gate, design contract/spec acceptance check.
- 03 Planning: same gate, `tasks.mmd` dependency check when present.
- 04 Implementation: `ci.yml` quality job Stage 04 lint/unit/build steps.
- 05 Tests: QA gate (Playwright), Stage 05 security/OWASP steps,
  `security.yml`, stage6 slices (= Stage 05), artifact `qa-artifacts`
  (test reports/coverage logs).
- 06 Deployment: `deploy.yml` Stage 06 staging FTPS + smoke, artifact
  `stage06-release-changelog`; `release.yml` tag build. Live manual only
  after Sohail approval, dry-run ON.
- 07 Operations: `seven-stage-ops.yml` schedule (30m) + workflow_dispatch
  synthetic/monitoring staging-only, artifact `stage07-incident-report`,
  failure creates deduplicated incident ticket (fingerprint, owner
  `cicd-devsecops`, ACK 30m); HANDOFF next-owner via PR/issue comment + dispatcher (SPEC-055/057;
  `workflow_run` trigger rejected by zizmor dangerous-triggers). Gemini retired/removed, never next owner.
