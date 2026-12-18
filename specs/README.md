# Spec-Driven Development (SDD)

Every feature/fix starts with a spec. No spec = no code.

Loop: **Spec → Test (failing) → Build → Test (pass) → Validation → Fix → Validated → Next step**

## Structure
- `specs/000-template.md` — copy for each feature
- `specs/001-*.md` — numbered, one feature per file, status Draft/Approved/Implemented/Validated
- Acceptance criteria use Given/When/Then, each mapped to a test ID.

## Rules
- Spec states problem, scope, non-goals, UX (mobile/tablet/desktop, light/dark), API/data, roles/permissions, security, acceptance criteria, test plan, rollback.
- Sohail approves scope before build for paid/destructive/outward work.
- Catalog data-driven, no hardcoded products/prices. Supplier access super-admin only. Dry-run ON until Sohail approves controlled paid order.
- `specs/004-user-stories.md` — user stories customer/reseller/affiliate/admin/supplier-ops, P0/P1, Given/When/Then mapped to test IDs (validated by tests/stories/test_user_stories.py)
- `specs/005-notion-linear-pipeline.md` — Notion mirror + Linear issue/status sync, Git source of truth, no secrets
- `specs/007-agent-registry.md` — 25 permanent agents, single-owner, stay-in-lane, Git tracking
- `specs/008-product-wave1-2.md` — Wave 1-2 plan approved 2026-12-17 (DEC-2026-12-17-01), owners among 25 agents, acceptance tests; decisions in `docs/DECISION-LOG.md`, incident rules in `docs/incident-standard-rules.md`
- 013-autonomous-devsecops-github-loop.md
- `specs/014-continuous-qa-activity-tracker.md` — QA continuously tests all aspects; all agents update Linear/Notion/dashboard activity, tracker 30m/coordinator 2h

- `specs/015-defect-hunting-strategy.md` — dedicated defect-hunter, automated bug->Linear/Notion->test PR->developer fix->retest cycle
- `specs/017-product-story-gemini-loop.md` — HISTORICAL/RETIRED (SPEC-060): product daily proactive stories, batched Sohail approval per story; review owners Coordinator + Architect/Product/Quality
- `specs/060-gemini-retired.md` — Gemini retired/removed from roster/assignment/next-owner/watchdog (Sohail 2026-12-18 18:02 Asia/Dubai, supersedes SPEC-056)

- `specs/018-architect-integration-ownership.md` — architect agent, integration ownership, story RACI

- `specs/019-scrum-sdlc-management.md` — scrum-master + sdlc-management agents, flow vs lifecycle gates

- `specs/020-database-admin.md` — database-admin agent, data-layer ownership/controls

- `specs/021-backend-agent.md` — backend agent, server-side ownership/controls
- `specs/023-owasp-security-engineer.md` — OWASP capability in Security Engineer, production authorization gates
