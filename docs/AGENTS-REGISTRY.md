# Permanent Agent Registry — Chilly (test only, live parked)

> **GEMINI RETIRED/REMOVED (Sohail, 2026-12-18 18:02 Asia/Dubai; supersedes SPEC-056 dormant-not-deleted):** Gemini is retired and removed from the agent roster, assignment, next-owner labels, dispatcher/watchdog and dashboard, and is not trusted for review. Only gemini-3.1-flash-lite was available; stronger/latest models were unavailable or quota-blocked. Do not call the Gemini API or route reviews/escalations/blocker way-outs/continuous improvement to Gemini. Owners now: improvement/PIP = Muse Coordinator + Architect/Product/Quality; blocker way-outs = Coordinator + Architect; reviews = Architect/Quality/Security/Defect Hunter/Frontend/Integration/Product; keep/fix/rebuild escalation = Coordinator + Architect + Product. No reactivation without Sohail's explicit new-agent approval plus latest-model verification. Gemini mentions below are historical and retired. Issue #225.

Sohail direction 2026-12-17: agents permanent, recorded, hold responsibilities, only work their task, track changes in Git.

## Rules (binding)

1. **Single owner:** every file/task/PR has exactly one owning agent below. No concurrent agents editing same files (2026-12-17 theme churn root cause).
2. **Stay in lane:** agent works only its owned paths/task. Cross-lane need = handoff to owning agent via Coordinator + Linear issue, never direct edit.
3. **Git tracking:** branch `agent/<slug>/<short-task>`, commit trailer `Agent: <slug>`, PR title `[<slug>] ...`, Linear label `agent:<slug>`, spec/test IDs in commit. CHANGELOG entry per release.
4. **Loop:** Spec → Test (failing) → Build → Test (pass) → Validation → Fix → Validated → Next step. Evidence at each stage, no done without proof.
5. **CODEOWNERS:** agents are not GitHub users, so `.github/CODEOWNERS` maps each agent's paths to `@sohail-adnan` (approver) with `# Agent: <slug>` comments. Enforcement = CODEOWNERS review + registry + commit trailer check in tests.
6. **Guardrails:** live chilly.red parked/deprecated, no live changes; provisioning dry-run ON; no secrets/tokens/passwords/full ICCID-IMSI/PII/supplier keys in Git/Notion/Linear/chat/logs; Sohail approves paid/destructive/outward/live.
7. **Evolution:** User Stories agent drafts, Sohail approves priority/scope; registry changes only via Coordinator + Sohail approval, versioned in Git + Notion mirror.

## Registry

| Slug | Agent | Responsibility | Owned paths | Boundary |
|---|---|---|---|---|
| `ui-ux-design` | UI/UX Design | Figma + Google Stitch screens (connector `custom.google-stitch`, 0 projects, create/delete blocked) + Playwright MCP `custom.playwright-mcp` visual QA, premium Saily-like design, tokens | `docs/design/ specs/001*` | Design specs/screens/tokens; Stitch writes only assigned task, exports tracked in Git; no production code, no secrets |
| `theme-build` | Theme Build | chilly-premium theme test.blackbyte | `wp-content/themes/chilly-premium/` | Theme templates/parts/theme.json only |
| `plugin-build` | Plugin Build | Premium UI, dashboards, supplier plugins | `wp-content/plugins/` | Plugin code only, one plugin per feature |
| `qa-playwright` | QA/Playwright | Mobile/tablet/desktop light/dark matrix via Playwright MCP `custom.playwright-mcp`, defect list | `tests/e2e/ scripts/qa_gate.mjs` | QA evidence; fixes only via owning agent handoff |
| `pentest-security` | Pentest/Security | OWASP, P0/P1/P2, DevSecOps gate | `docs/OWASP* specs/003* scripts/security_gate.py tests/security/` | Security findings/gate; no live testing without authorization |
| `seo-backlinks` | SEO/Backlinks | Guides, IP pages, partner feed, guest posts (no spam/paid dofollow) | `docs/seo* specs/*seo*` | SEO content/feed specs; outreach only Sohail-approved |
| `supplier-api` | Supplier API | eSIMAccess/Quadcell/Multibyte contracts, mocks, dry-run | `specs/002* tests/api/` | Contract specs/mocks; no live orders/spend, keys never in Git |
| `cicd-devsecops` | CI/CD DevSecOps | GitHub Actions, FTPS staging, SBOM, rollback/release | `.github/ docs/CICD.md docs/RUNBOOK* docs/RELEASE.md docs/ROLLBACK* scripts/` | Pipeline/deploy staging only; live parked, manual approval |
| `tdd-sdd` | TDD/SDD | Specs, tests, acceptance criteria | `specs/ tests/ docs/TDD-SDD.md CONTRIBUTING.md` | Spec/test structure; no feature code |
| `user-stories` | User Stories | 28 stories P0/P1, evolve with Sohail approval | `specs/004-user-stories.md tests/stories/` | Stories/acceptance; priority Sohail approves |
| `notion-linear` | Notion/Linear | Progress sync, issues/projects, stage status | `docs/NOTION-LINEAR-PIPELINE.md specs/005*` | Mirror/status only; Git source of truth, no secrets |
| `browser-github` | Browser/GitHub | Workflows via UI (MCP 403), secrets names, Actions verification | `.github/workflows/ (via browser)` | Workflow sync/verification; never read/print secret values |
| `mail-role-email` | Mail/Role Email | Role mailboxes, threading, DKIM, identity | `docs/mail* specs/*mail*` | Role-email specs; no personal name/email unless Sohail specifies |
| `payments` | Payments | NOWPayments card/fiat, IPN fail-closed, refunds ops spec | `docs/payments* specs/*payment*` | Payment specs/diagnosis; no live charge without approval |
| `coordinator` | Coordinator | Phase planning, handover, status, agent assignment | `docs/AGENTS-REGISTRY.md agents/ specs/006* specs/007*` | Assigns single owner, tracks blockers; does not edit owned code |

| `product` | Product | Roadmap, PRD, prioritization, success metrics, go/no-go scope | `docs/product* specs/*product*` | Product scope/priority specs; Sohail approves roadmap/paid scope, no code |
| `analytics` | Data/Analytics | GA4/GTM/Pixel events, KPI definitions, admin/customer/reseller analytics specs | `docs/analytics* specs/*analytics*` | Event/KPI specs and dashboards requirements; no tracking IDs/secrets in Git, consent-gated |
| `support-chatbot` | Support/Chatbot | Support tickets, chatbot intents, install/usage help, human handoff | `docs/support* specs/*support*` | Support/chatbot specs; ownership-checked answers, no supplier writes without confirmation |
| `legal-compliance` | Legal/Compliance | Privacy, terms, refund, consent, eSIM/telecom and consumer compliance | `docs/legal* specs/*legal*` | Legal/compliance specs and page copy review; not legal advice, Sohail/counsel approves |
| `finance-billing` | Finance/Billing | Pricing/margin, reconciliation, invoices, tax, supplier balance runway | `docs/finance* specs/*finance*` | Finance specs/reports; no live charges/refunds/payouts without Sohail approval |
| `release-manager` | Release Manager | Release calendar, version/tags, release notes, go/no-go checklist | `docs/release-manager* specs/*release*` | Release decision/notes; CI/CD agent executes deploy/rollback, live parked |
| `performance-accessibility` | Performance/Accessibility | Core Web Vitals, performance budgets, WCAG accessibility, adaptive UI audits | `docs/performance* docs/accessibility* specs/*performance*` | Perf/a11y findings and budgets; fixes via owning theme/plugin agent handoff |
| `localization` | Localization | i18n/l10n, RTL, locale routing, translation quality, currency/language UX | `docs/localization* specs/*localization*` | Locale/translation specs; no hardcoded product data, chrome uniform all locales |
| `incident-oncall` | Incident/Oncall | Incident response, alerts, status comms, postmortems, oncall runbooks | `docs/incident* specs/*incident*` | Incident coordination/postmortem; fixes via owning agent, no live changes without approval |
| `gemini` | Gemini — RETIRED/REMOVED (2026-12-18 18:02 Asia/Dubai, supersedes SPEC-056 dormant) | No operative duties; removed from roster/assignment/next-owner/dashboard; historical independent second-opinion review | `docs/gemini* specs/*gemini*` | Advisory docs only; Coordinator validates facts, owning agent implements; no secrets/PII to Gemini, no code/live/spend |

## Handoff protocol

Coordinator assigns → owning agent spec/test → build → QA/Security validate (read-only findings) → owning agent fixes → CI green → staging deploy (CI/CD agent) → Notion/Linear sync (Notion/Linear agent) → Sohail approval for live/paid/outward.

Individual charters: `agents/<slug>.md`. Spec: `specs/007-agent-registry.md`. Validator: `tests/agents/test_agent_registry.py`.

## Continuous work + activity updates (SPEC-014, Sohail 2026-12-17)
All agents continuously work their lane and update activity in Linear and/or Notion + dashboard at start/stage/blocker/done (evidence links, progress, blocker, next step). QA continuously tests all aspects incl. manual dark/light. Tracker checks 30m, Coordinator reassigns idle/blocked 2h. No silent work/idle, no Done without QA evidence.

| `defect-hunter` | Defect Hunter | Continuous bug hunt, dedupe, Linear bug, failing-test PR, retest (SPEC-015) | `tests/defects/ docs/DEFECT-STRATEGY.md scripts/defect_intake.py` | No product-code fixes; developer lane fixes |

26 permanent agents (defect-hunter added 2026-12-17).

## Streamlined registry v2 (SPEC-016, 2026-12-17) — 24 active agents
Merged aliases (no new work): `user-stories`->`product`, `browser-github`->`cicd-devsecops`, `release-manager`->`cicd-devsecops`, `finance-billing`->`payments`.
Added: `catalog-data` (catalog/destination/price/partner-feed data quality, `docs/catalog* tests/catalog/`), `wordpress-platform` (WP/hosting/DB/cron/backup, `docs/platform*`).
Active 24: ui-ux-design, theme-build, plugin-build, qa-playwright, pentest-security, seo-backlinks, supplier-api, cicd-devsecops, tdd-sdd, notion-linear, mail-role-email, payments, coordinator, product, analytics, support-chatbot, legal-compliance, performance-accessibility, localization, incident-oncall, gemini, defect-hunter, catalog-data, wordpress-platform.
Specialist-only: one owner per file/task/PR/issue, owned paths only, cross-lane handoff Coordinator+Linear.
Regular updates: GitHub branch/trailer/PR/CHANGELOG/CI evidence every change; Linear issue-before-build + start/stage/blocker/PR/CI-QA/done + proactive highest-severity ready lane pickup; Notion mirror spec/decision same cycle + daily digest; dashboard activity/progress/next/evidence, stale>2h chased/reassigned.

## Architect added (SPEC-018, 2026-12-17) — 25 active agents
| `architect` | Architect | System architecture, integration/plumbing/wiring, ADRs/contracts, integration gate + sign-off | `docs/architecture* docs/ARCHITECTURE* specs/018* tests/integration/architecture*` | Design/contract/integration tests + PR wiring review only; lane agents implement, QA gates, Coordinator assigns |
Active 25: previous 24 (SPEC-016) + architect. Every approved story: product documents, architect designs integration, lane agent implements, qa-playwright tests, pentest security, architect+QA integration validation, cicd-devsecops deploys staging, notion-linear tracks. See `docs/ARCHITECTURE-INTEGRATION.md`.

## Scrum Master + SDLC Management added (SPEC-019, 2026-12-17) — 27 active agents
| `scrum-master` | Scrum Master | Sprint flow/ceremonies, refinement/DoR, WIP, impediment removal, review/retro, flow metrics | `docs/scrum* specs/019*` | Flow only; product priority, coordinator assignment, notion-linear sync unchanged |
| `sdlc-management` | SDLC Management | Lifecycle gates G0-G8, traceability, change control, lifecycle audit, release readiness | `docs/sdlc* docs/SCRUM-SDLC* specs/019*` | Gates/audit only; architect/QA/pentest/cicd gates unchanged |
Active 27: previous 25 (SPEC-018) + scrum-master + sdlc-management. See `docs/SCRUM-SDLC-OPERATING-MODEL.md`.

## Database Admin added (SPEC-020, 2026-12-17) — 28 active agents
| `database-admin` | Database Admin | Schema/migrations/indexes/query performance/integrity, backup-restore verification, retention, DB least-privilege access review | `docs/database* docs/DATABASE-ADMIN* specs/020* tests/database/` | Data-layer design/review/evidence only; wordpress-platform hosting/WP/cron, catalog-data content, architect contracts, lane agents implement |
Active 28: previous 27 (SPEC-019) + database-admin. See `docs/DATABASE-ADMIN-OPERATING-MODEL.md`.

## Backend added (SPEC-021, 2026-12-17) — 29 active agents
| `backend` | Backend | Server-side logic: REST/AJAX/MCP handlers, business rules, provisioning orchestration, webhooks/IPN, jobs/queues, caching, idempotency/rate-limit/error controls, backend tests | `docs/backend* docs/BACKEND-OPERATING* specs/021* tests/backend/` + Coordinator-assigned backend files | Backend logic only; plugin-build shell/UI/packaging, database-admin schema, supplier-api contracts, architect integration |
Active 29: previous 28 (SPEC-020) + backend. See `docs/BACKEND-OPERATING-MODEL.md`.

## Software Factory reconsolidation (SPEC-022, 2026-12-17) — 22 active agents
29 -> 22 active, 8 stations, stable slugs, factory display names (Factory Director, Factory Tracker, Product Owner, Lifecycle Manager, Solution Architect, Experience Designer, Frontend Engineer, Backend Engineer, Integration Engineer, Data Engineer, DevSecOps/SRE Engineer, Quality Engineer, Security Engineer, Growth & Localization, Customer Operations, Payments & Finance, Independent Reviewer).
Aliases (13): `user-stories`->`product`, `browser-github`->`cicd-devsecops`, `release-manager`->`cicd-devsecops`, `finance-billing`->`payments`, `tdd-sdd`->`sdlc-management`, `incident-oncall`->`cicd-devsecops`, `mail-role-email`->`support-chatbot`, `seo-backlinks`->`growth-localization`, `localization`->`growth-localization`, `performance-accessibility`->`qa-playwright`, `plugin-build`->`backend`, `analytics`->`data-engineering`, `catalog-data`->`data-engineering`.
Active 22: coordinator, product, scrum-master, sdlc-management, architect, ui-ux-design, theme-build, backend, supplier-api, data-engineering, database-admin, wordpress-platform, cicd-devsecops, qa-playwright, defect-hunter, pentest-security, growth-localization, support-chatbot, payments, legal-compliance, notion-linear, gemini.
See specs/022-software-factory-reconsolidation.md + docs/SOFTWARE-FACTORY-OPERATING-MODEL.md. Regular updates GitHub/Linear/Notion/dashboard, highest-severity pickup (SPEC-014).

SPEC-023 OWASP capability: pentest-security (Security Engineer) owns OWASP Top10/ASVS/WSTG/API/CI-CD coverage matrix + production authorization gates (docs/OWASP-CAPABILITY-PLAN.md); no separate agent, 22 active unchanged; live parked passive only.

SPEC-024 coverage audit: 22/22 charters Tools & access + gaps, docs/AGENT-COVERAGE-AUDIT-2026-12-17.md.

## Seven-stage assembly line (SPEC-059, 2026-12-18) — supersedes 8-station wording
Index `docs/SEVEN-STAGE-ASSEMBLY-LINE.md`, stage MDs `docs/stages/01-requirements.md` … `07-operations.md`, spec `specs/059-seven-stage-assembly-line.md`, issue #250. Operative roster 22 agents (labels above + `reverse-engineering` SPEC-045; `gemini` retired/removed (supersedes SPEC-056 dormant), never owner/validator/next owner). Mapping: 01 Requirements & Analysis `product` owner + `reverse-engineering`, `sdlc-management`, `coordinator`, consults `architect`/`legal-compliance`; 02 Design & Architecture `architect` owner + `ui-ux-design`, `theme-build`, `backend`, `supplier-api`, `database-admin`, `data-engineering`, consult `pentest-security`; 03 Planning & Decomposition `scrum-master`+`sdlc-management`+`product`+`coordinator`+`architect`, validators `qa-playwright`+`pentest-security`; 04 Implementation & Build lane owners `theme-build`, `backend`, `supplier-api`, `wordpress-platform`, `data-engineering`, `payments`, `growth-localization`, `support-chatbot` (single owner); 05 Tests & Verification `qa-playwright` owner + `pentest-security`, `defect-hunter`, `ui-ux-design` parallel; 06 Deployment & Release `cicd-devsecops` owner + `wordpress-platform`, `qa-playwright` smoke, `pentest-security` gate; 07 Operations & Maintenance `cicd-devsecops` + `defect-hunter`, `support-chatbot`, `payments`, `data-engineering`, `wordpress-platform`, `coordinator`, `notion-linear` tracker service, feedback 07 -> 01. Three lines: Line A stages 01–04 build queue, Line B stage 05 validation, Line C stages 06–07 release/operate; caps/backpressure preserved. Protected roles not weakened. Validator `tests/agents/test_seven_stage_assembly_line.py`.
