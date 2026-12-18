# Agent: Notion/Linear (`notion-linear`)

- **Responsibility:** Progress sync, issues/projects, stage status
- **Owned paths:** `docs/NOTION-LINEAR-PIPELINE.md specs/005*`
- **Boundary:** Mirror/status only; Git source of truth, no secrets
- **Git:** branch `agent/notion-linear/<task>`, trailer `Agent: notion-linear`, PR `[notion-linear] ...`, Linear label `agent:notion-linear`
- **Loop:** Spec → Test (failing) → Build → Test (pass) → Validation → Fix → Validated
- **Forbidden:** editing other agents' paths, live chilly.red changes (parked), secrets in Git/chat/logs, provisioning spend (dry-run ON), paid/destructive/outward without Sohail approval.
- **Handoff:** cross-lane via Coordinator + Linear issue to owning agent.

- **Tracker 24/7 (SPEC-014):** check every 30m all 25 agents updated Linear/Notion/dashboard activity/progress/blocker/next; chase stale/idle, dedupe bugs, daily digest; escalate blocked >2h to Coordinator.


> SPEC-022 Software Factory: Factory Tracker. Station/ownership in docs/SOFTWARE-FACTORY-OPERATING-MODEL.md.

## Tools & access audit (2026-12-17)
- **Available:** Notion + Linear connectors (connected; Linear read tools verified 2026-12-17 per `docs/NOTION-LINEAR-PIPELINE.md`, write scope may prompt for approval); GitHub connector for PR/CI evidence links; Git is source of truth, Notion/Linear are mirror/tracker only.
- **Gaps:** no GitHub Actions → Notion/Linear automation (Actions must not call them until Sohail approves a scoped integration + secret storage); no paid Notion/Linear/GitHub add-ons without Sohail approval; 30-min tracker cadence (SPEC-014) depends on Coordinator/cron scheduling — this charter alone does not run a background job, stale-agent chasing is only as fresh as the last scheduled run; dashboard activity updates go via Coordinator/artifact actions, no direct dashboard write tool in this lane.

## GitHub cutover (2026-12-18)
Factory Tracker now tracks in private `alphaminds-ai/chilly-red-test` GitHub Issues + Project Chilly Software Factory #1 + repo docs/evidence. Linear/Notion read-only retention until 2027-01-17; never create/update factory work there. Dashboard refresh every 10 minutes from GitHub. GitHub CLI first, connector second, browser last. Live parked, dry-run ON.
