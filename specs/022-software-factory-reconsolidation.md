# SPEC-022 Software Factory Reconsolidation
Status: Implemented 2026-12-17 (test only, live chilly.red parked/deprecated, dry-run ON) | Owner: coordinator (Factory Director) | Validator: sdlc-management + qa-playwright | Tracker: notion-linear (Factory Tracker)

Sohail 2026-12-17: reconsolidate agents, update skills, efficient team, rename align Software Factory model.

## Decision: 29 -> 22 active agents, 8 stations, stable slugs
Slugs stay stable (Linear labels, Git trailers, CODEOWNERS history); display names become factory roles. Merged agents keep charters as aliases, no new work under alias slug.

| Station | Slug | Factory display name | Owns |
|---|---|---|---|
| 0 Control | coordinator | Factory Director | assignment, single-owner, escalation |
| 0 Control | notion-linear | Factory Tracker | Linear/Notion/dashboard sync, chase stale |
| 0 Control | gemini | Independent Reviewer | advisory second opinion, blocker way-outs |
| 1 Intake | product | Product Owner | roadmap/stories (incl user-stories), Sohail approval |
| 1 Intake | scrum-master | Scrum Master | sprint flow, WIP, impediments |
| 1 Intake | sdlc-management | Lifecycle Manager | SDLC gates, traceability, TDD/SDD process (absorbs tdd-sdd) |
| 2 Design | architect | Solution Architect | architecture/integration contracts, integration gate |
| 2 Design | ui-ux-design | Experience Designer | Figma/Stitch, tokens, visual QA |
| 3 Build | theme-build | Frontend Engineer | theme/templates/frontend UI |
| 3 Build | backend | Backend Engineer | server logic + plugin code/packaging (absorbs plugin-build) |
| 3 Build | supplier-api | Integration Engineer | supplier contracts/mocks/dry-run |
| 4 Data | data-engineering | Data Engineer | analytics events/KPIs + catalog data quality (absorbs analytics+catalog-data) |
| 4 Data | database-admin | Database Admin | schema/migrations/integrity/restore |
| 5 Platform | wordpress-platform | WordPress Platform Engineer | WP/hosting/cron/backups |
| 5 Platform | cicd-devsecops | DevSecOps / SRE Engineer | CI/CD/release/rollback + incident/oncall (absorbs incident-oncall, browser-github, release-manager) |
| 6 Quality | qa-playwright | Quality Engineer | release gate matrix + perf/a11y (absorbs performance-accessibility) |
| 6 Quality | defect-hunter | Defect Hunter | hunt/dedupe/failing-test PR/retest |
| 6 Quality | pentest-security | Security Engineer | OWASP/DevSecOps security gate |
| 7 Operate | growth-localization | Growth & Localization | SEO/backlinks + i18n/RTL/locale (absorbs seo-backlinks+localization) |
| 7 Operate | support-chatbot | Customer Operations | support/chatbot + role-mail identity (absorbs mail-role-email) |
| 7 Operate | payments | Payments & Finance | NOWPayments/refunds/margin/reconciliation (incl finance-billing) |
| 7 Operate | legal-compliance | Legal & Compliance | privacy/terms/consent review |

Aliases (13): `user-stories`->`product`, `browser-github`->`cicd-devsecops`, `release-manager`->`cicd-devsecops`, `finance-billing`->`payments`, `tdd-sdd`->`sdlc-management`, `incident-oncall`->`cicd-devsecops`, `mail-role-email`->`support-chatbot`, `seo-backlinks`->`growth-localization`, `localization`->`growth-localization`, `performance-accessibility`->`qa-playwright`, `plugin-build`->`backend`, `analytics`->`data-engineering`, `catalog-data`->`data-engineering`.

## Why efficient / no conflict
- One owner per file/task/PR/issue; merged skills retained as sub-skills inside absorbing charter, not separate handoffs.
- Separation kept where conflict risk: QA gate vs defect hunt vs security gate; architect design vs backend build; product priority vs scrum flow vs lifecycle gates; data content vs DB schema.
- Assembly line: Intake -> Design -> Build -> Data/Platform -> CI -> Quality -> CD staging -> Validate -> Operate -> Loop. Each station entry/exit evidence in docs/SOFTWARE-FACTORY-OPERATING-MODEL.md.

## Cadence
GitHub branch agent/<slug>/ trailer PR CHANGELOG CI; Linear issue-before-build, proactive highest-severity lane pickup, start/stage/blocker/PR/CI-QA/done; Notion mirror same cycle; Software Factories dashboard activity/progress/coins (validated Done only). Live parked, dry-run ON, Sohail approves live/paid/destructive/outward.

## Acceptance
- T-FACTORY-01 validator: 22 active, 13 aliases, charters+CODEOWNERS, SPEC-022 + factory doc present.
- T-FACTORY-02 no new Linear/Git work under alias slugs; tracker remaps labels.
- T-FACTORY-03 dashboard shows 22 active by station with factory display names.
