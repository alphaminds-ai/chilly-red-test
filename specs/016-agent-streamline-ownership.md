# SPEC-016 Agent Streamline + Ownership + Update Cadence
Status: Implemented 2026-12-17 (test only, live parked, dry-run ON)
Owner: coordinator

## Review finding
26 agents had overlap: product/user-stories, cicd/browser-github/release-manager, payments/finance-billing, plugin-build too broad, no owner for catalog data quality or WordPress platform/hosting/DB/backup.

## Decision: 24 active agents
Merged (slug kept as deprecated alias, charter retained for history, no new work assigned):
- user-stories -> product (stories are product scope)
- browser-github -> cicd-devsecops (workflow sync is pipeline work)
- release-manager -> cicd-devsecops (release execution/checklist; coordinator go/no-go, Sohail live approval)
- finance-billing -> payments (money in/out one owner: gateway, margin, reconciliation, refunds)

Added:
- catalog-data: Woo catalog integrity, destination/category, pricing display data, partner-feed data quality, replica draft integrity. No supplier contracts (supplier-api), no plugin code (plugin-build).
- wordpress-platform: WP core/hosting/DirectAdmin MCP, DB, cron, backups/restore, PHP/MySQL, multisite platform. No theme/plugin feature code, no pipeline (cicd).

Kept separate (non-conflicting): qa-playwright=release gate, defect-hunter=hunt/triage, pentest-security=security gate, performance-accessibility=budgets/audit, gemini=advisory only, notion-linear=tracker/sync only, tdd-sdd=process/test structure only (feature spec owned by lane agent).

## Ownership rules
- Exactly one active owner per file/task/PR/Linear issue. Owned paths in registry/CODEOWNERS.
- Specialist only: no agent edits another lane; handoff via Coordinator + Linear, linked issue, owner implements.
- plugin-build narrowed: plugin code only; supplier contracts supplier-api, catalog data catalog-data, platform wordpress-platform, design ui-ux-design.

## Regular updates (binding, all active agents)
- GitHub: branch agent/<slug>/<task>, commit trailer Agent: <slug> + Linear ID, PR [<slug>], CHANGELOG/README when behavior/docs change, CI evidence linked. Every change tracked in Git, no untracked work.
- Linear: issue before build; update at pickup/start, stage change, blocker (Gemini way-out), PR opened, CI/QA result, done. Proactive pickup: highest severity ready issue in own lane first (urgent>high>medium>low), no idle waiting.
- Notion: mirror spec/decision/runbook changes same cycle; daily digest by notion-linear; no duplicate pages, search-before-create.
- Dashboard: activity/progress/blocker/next/evidence updated via tracker sync; stale >2h chased by notion-linear, reassigned by coordinator.
- Rewards (dashboard): coins only on validated Done (QA evidence), tier stars; no coins for activity alone.

## Acceptance
- T-AGENT-05 validator: 24 active, 4 aliases mapped, charters+CODEOWNERS present.
- T-AGENT-06 registry contains update cadence + proactive severity pickup.
