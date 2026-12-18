# Scrum + SDLC Operating Model — Software Factory (SPEC-019)
Test only: test.blackbyte.net / chilly-red-test. Live chilly.red parked/deprecated, dry-run ON.

## Why both agents (gap analysis)
Existing: coordinator assigns/escalates, notion-linear syncs/chases, product owns priority/stories, tdd-sdd owns spec/test structure, architect owns integration, cicd-devsecops owns pipeline, qa-playwright owns release gate.
Missing: (1) sprint flow, ceremonies, WIP/impediment management, retro improvement -> `scrum-master`. (2) lifecycle phase gates, end-to-end traceability, change control, audit evidence -> `sdlc-management`. Neither replaces coordinator/tracker; they make the assembly line flow (Scrum) and prove each stage completed correctly (SDLC).

## Assembly line with gates
| Stage | Owner | Scrum-master | SDLC gate |
|---|---|---|---|
| Ideate/approve story | product + Coordinator/Architect/Quality, Sohail approves (SPEC-060) | refinement, DoR check | G0 approval recorded |
| Spec + AC + test IDs | tdd-sdd + lane | sprint-ready sizing | G1 spec traceable |
| Architecture/integration design | architect | impediment watch | G2 integration note |
| Failing test -> Build | lane agent | WIP limit, daily flow | G3 TDD evidence |
| PR + CI/security/QA | cicd-devsecops, pentest, qa | blocked PR chase | G4 PR traceability + green CI |
| CD staging + smoke/DAST | cicd-devsecops | sprint goal tracking | G5 staging evidence |
| Validate + integration sign-off | qa-playwright + architect | review demo readiness | G6 exit gate, no Done without |
| Report/sync | notion-linear + all agents | sprint review/retro, velocity | G7 lifecycle audit complete |
| Release/live proposal | cicd + coordinator, Sohail approves | — | G8 release checklist (live parked until Sohail) |

## Scrum-master responsibilities
Sprint/cycle planning facilitation, backlog refinement + Definition of Ready, WIP limits, daily flow/impediment board, impediment removal (Coordinator + Architect way-out + owner + next action, never dead-end blocker; SPEC-060), sprint review + retrospective + improvement actions, velocity/flow metrics (lead time, blocked time, closure rate). Owned: `docs/scrum* specs/019*`. No priority/scope decisions (product/Sohail), no assignment override (coordinator), no code.

## SDLC-management responsibilities
SDLC phase model + entry/exit gates G0-G8, traceability matrix requirements->spec->test->PR->CI/QA->release, change control (scope change = spec update + Sohail approval if paid/destructive/outward), lifecycle audit weekly, evidence completeness, release readiness checklist. Owned: `docs/sdlc* docs/SCRUM-SDLC* specs/019*`. No ceremonies, no architecture, no pipeline execution, no QA/security gate replacement.

## Cadence
Daily: scrum flow check. Per PR: sdlc traceability. Weekly: sprint review/retro (scrum) + lifecycle audit (sdlc). Tracker 30m (notion-linear), coordinator loop 2h, defect-hunter 2h, product story daily — unchanged. All updates GitHub/Linear/Notion/dashboard; coins only validated Done.
