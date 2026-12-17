# SPEC-007 Permanent Agent Registry
Status: Implemented (test repo only, live parked/deprecated, dry-run ON)
Date: 2026-12-17

## Problem
Ad-hoc agents caused concurrent edits, churn, unclear ownership.

## Scope
25 permanent agents (15 original + 9 added 2026-12-17: product, analytics, support-chatbot, legal-compliance, finance-billing, release-manager, performance-accessibility, localization, incident-oncall + gemini advisory review agent added 2026-12-17), registry docs/AGENTS-REGISTRY.md, charters agents/<slug>.md, CODEOWNERS path mapping per agent (approver @sohail-adnan), Git branch/trailer/PR/Linear-label tracking, validator test. Non-goals: live changes, new GitHub users/teams, paid tools.

## Acceptance
- Given a task, When Coordinator assigns, Then exactly one owning agent + owned paths recorded (T-AGENT-01).
- Given an agent commit, When reviewed, Then branch agent/<slug>/, trailer Agent: <slug>, PR [<slug>] present (T-AGENT-02).
- Given cross-lane need, When discovered, Then handoff via Coordinator/Linear, no direct edit (T-AGENT-03).
- Given registry, When validator runs, Then 25 agents, charters, CODEOWNERS sections all present (T-AGENT-04).

## Rollback
Revert registry commit; no runtime/deploy impact (docs/tests only, deploy paths wp-content only).
