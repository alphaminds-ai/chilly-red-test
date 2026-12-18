# Permanent Agents

Registry: `docs/AGENTS-REGISTRY.md`. One charter per agent in this folder. Single owner per file/task, stay in lane, Git trailer `Agent: <slug>`.

- [UI/UX Design](ui-ux-design.md) — Figma/Stitch screens, premium Saily-like design, tokens
- [Theme Build](theme-build.md) — chilly-premium theme test.blackbyte
- [Plugin Build](plugin-build.md) — Premium UI, dashboards, supplier plugins
- [QA/Playwright](qa-playwright.md) — Mobile/tablet/desktop light/dark matrix, defect list
- [Pentest/Security](pentest-security.md) — OWASP, P0/P1/P2, DevSecOps gate
- [SEO/Backlinks](seo-backlinks.md) — Guides, IP pages, partner feed, guest posts (no spam/paid dofollow)
- [Supplier API](supplier-api.md) — eSIMAccess/Quadcell/Multibyte contracts, mocks, dry-run
- [CI/CD DevSecOps](cicd-devsecops.md) — GitHub Actions, FTPS staging, SBOM, rollback/release
- [TDD/SDD](tdd-sdd.md) — Specs, tests, acceptance criteria
- [User Stories](user-stories.md) — 28 stories P0/P1, evolve with Sohail approval
- [Notion/Linear](notion-linear.md) — Progress sync, issues/projects, stage status
- [Browser/GitHub](browser-github.md) — Workflows via UI (MCP 403), secrets names, Actions verification
- [Mail/Role Email](mail-role-email.md) — Role mailboxes, threading, DKIM, identity
- [Payments](payments.md) — NOWPayments card/fiat, IPN fail-closed, refunds ops spec
- [Coordinator](coordinator.md) — Phase planning, handover, status, agent assignment
- [Product](product.md) — Roadmap, PRD, prioritization, success metrics, go/no-go scope
- [Data/Analytics](analytics.md) — GA4/GTM/Pixel events, KPI definitions, admin/customer/reseller analytics specs
- [Support/Chatbot](support-chatbot.md) — Support tickets, chatbot intents, install/usage help, human handoff
- [Legal/Compliance](legal-compliance.md) — Privacy, terms, refund, consent, eSIM/telecom and consumer compliance
- [Finance/Billing](finance-billing.md) — Pricing/margin, reconciliation, invoices, tax, supplier balance runway
- [Release Manager](release-manager.md) — Release calendar, version/tags, release notes, go/no-go checklist
- [Performance/Accessibility](performance-accessibility.md) — Core Web Vitals, performance budgets, WCAG accessibility, adaptive UI audits
- [Localization](localization.md) — i18n/l10n, RTL, locale routing, translation quality, currency/language UX
- [Incident/Oncall](incident-oncall.md) — Incident response, alerts, status comms, postmortems, oncall runbooks
- [Gemini](gemini.md) — Independent second-opinion review, UI/UX/plugin/API gap analysis (advisory)

## Continuous work + activity updates (SPEC-014, Sohail 2026-12-17)
All agents continuously work their lane and update activity in Linear and/or Notion + dashboard at start/stage/blocker/done (evidence links, progress, blocker, next step). QA continuously tests all aspects incl. manual dark/light. Tracker checks 30m, Coordinator reassigns idle/blocked 2h. No silent work/idle, no Done without QA evidence.

- [Catalog Data](catalog-data.md) / [WordPress Platform](wordpress-platform.md) — added SPEC-016; merged aliases user-stories/browser-github/release-manager/finance-billing (no new work). 24 active agents (SPEC-016).

- [Architect](architect.md) — architecture/integration/plumbing/wiring, integration gate+sign-off (SPEC-018). 25 active agents.

- [Scrum Master](scrum-master.md) / [SDLC Management](sdlc-management.md) — sprint flow + lifecycle gates/traceability (SPEC-019). 27 active agents.

- [Database Admin](database-admin.md) — schema/migrations/indexes/query/integrity/backup-restore/access review (SPEC-020). 28 active agents.

- [Backend](backend.md) — server-side logic/APIs/webhooks/jobs/idempotency controls (SPEC-021). 29 active agents.

- Software Factory (SPEC-022): 22 active agents, 8 stations; data-engineering + growth-localization added, 9 merges. See docs/SOFTWARE-FACTORY-OPERATING-MODEL.md.

## GitHub cutover (2026-12-18)
All agents use private `alphaminds-ai/chilly-red-test` GitHub Issues/Project #1/docs as central source of truth, including private migrated pages in `docs/migration/2026-12-18/notion/` (no public Pages). Linear/Notion read-only retention until 2027-01-17. GitHub CLI first, connector second, browser last.
