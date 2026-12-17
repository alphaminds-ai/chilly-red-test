# SPEC-019 Scrum Master + SDLC Management Agents
Status: Implemented 2026-12-17 (test only, live chilly.red parked/deprecated, dry-run ON) | Owners: scrum-master, sdlc-management | Coordinator: coordinator | Tracker: notion-linear

Sohail 2026-12-17: "Do we also need Scrum Master and probably Software Defined Life Cycle Management agent also?"
Answer: Yes, both — distinct, non-overlapping gaps in the Software Factory assembly line. Coordinator assigns/escalates and notion-linear tracks/syncs, but nobody owned sprint flow/ceremonies/impediment removal (Scrum) or lifecycle phase gates/traceability/change control (SDLC). Adding both: 25 active (SPEC-018) -> 27 active. Aliases unchanged.

## Decision / boundaries (no conflict)
| Agent | Owns | Does NOT own |
|---|---|---|
| `scrum-master` | Sprint/cycle planning facilitation, backlog refinement readiness (DoR), daily flow/WIP limits, impediment removal, sprint review/retro, velocity/flow metrics, Definition of Done facilitation | Product priority/scope (product + Sohail), assignment/escalation decisions (coordinator), status sync (notion-linear), code/tests |
| `sdlc-management` | SDLC phase model + entry/exit gates (Plan->Spec->Test->Build->PR/CI->Review->CD staging->Validate->Release->Operate), requirements->spec->test->PR->release traceability, change control, lifecycle audit/evidence completeness, release readiness gate checklist | Sprint ceremonies/flow (scrum-master), architecture/integration (architect), pipeline execution (cicd-devsecops), QA gate (qa-playwright), security gate (pentest-security) |
| `coordinator` (existing) | Assigns single owner, sequencing decisions, escalation to Sohail, status synthesis | Ceremonies, lifecycle audit |
| `notion-linear` (existing) | Linear/Notion/dashboard sync, stale chase, dedupe | Flow decisions, gate sign-off |
| `tdd-sdd` (existing) | Spec/test structure and acceptance mapping | Lifecycle governance, sprint flow |

## Assembly-line placement
Plan (product+scrum-master refinement, Sohail story approval) -> Spec (tdd-sdd, sdlc gate G-SPEC) -> Architecture gate (architect) -> Test failing (lane+defect-hunter) -> Build (lane) -> PR/CI (cicd-devsecops, sdlc traceability check) -> Review (QA/pentest/architect) -> CD staging (cicd) -> Validate (QA+architect, sdlc exit gate) -> Report (notion-linear) -> Sprint review/retro (scrum-master) -> Loop. Scrum-master runs flow daily/weekly; sdlc-management audits gates per PR/release and weekly lifecycle evidence.

## Cadence / updates (binding, SPEC-014)
- scrum-master: daily flow check (WIP, blocked>24h, impediments -> Gemini way-out + owner), sprint planning/review/retro notes in `docs/scrum*`, Linear cycle hygiene, dashboard activity.
- sdlc-management: per-PR traceability check (Linear ID + spec ID + test IDs + evidence), weekly lifecycle audit in `docs/sdlc*`, gate checklist before any release/live proposal.
- Both: GitHub branch `agent/<slug>/`, trailer, PR `[<slug>]`, Linear label `agent:<slug>`, Notion mirror, dashboard activity at start/stage/blocker/done; proactive highest-severity ready lane pickup; coins only validated Done.
- Guardrails: live parked, dry-run ON, no secrets/PII, no paid/destructive/outward without Sohail; neither agent edits feature code or other agents' paths.

## Acceptance
- T-SCRUM-01 validator: scrum-master + sdlc-management in registry/charters/CODEOWNERS, 27 active, 4 aliases, SPEC-019 + docs/SCRUM-SDLC-OPERATING-MODEL.md present.
- T-SCRUM-02: every sprint item has DoR (story+AC+spec+owner+test IDs) before build; WIP/blocked impediments logged Linear with owner+way-out.
- T-SDLC-01: every PR traces Linear->spec->tests->CI/QA evidence; no Done/release without sdlc exit-gate checklist + QA + architect sign-off.
- Updates: GitHub commit/PR, Linear labels + issues, Notion mirror comment, Software Factories dashboard agent activity.
