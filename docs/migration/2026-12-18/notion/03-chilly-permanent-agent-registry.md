# Chilly Permanent Agent Registry — chilly-red-test

> Exported read-only from Notion on 2026-12-18 for Chilly Software Factory migration inventory (Priority 1 slice C). Notion was not changed. Source page ID: `439f20eb74b081a0949cf6e248c2aa4c`. Source URL: https://app.notion.com/p/439f20eb74b081a0949cf6e248c2aa4c. Page last edited (Notion): 2026-12-17T13:41:08.596Z. Export retrieved: 2026-12-18T07:32:57.450Z UTC.
> Content below is the page body as returned by `notion-fetch` via `/opt/hatch/bin/notion-cli` (Notion-flavoured Markdown), with the fetch wrapper removed.

Sohail direction 2026-12-17: agents permanent, recorded, hold responsibilities, only work their task, track changes in Git.

## Rules (binding)

1. <b>Single owner:</b> every file/task/PR has exactly one owning agent below. No concurrent agents editing same files (2026-12-17 theme churn root cause).
2. <b>Stay in lane:</b> agent works only its owned paths/task. Cross-lane need = handoff to owning agent via Coordinator + Linear issue, never direct edit.
3. <b>Git tracking:</b> branch <code>agent/<slug>/<short-task></code>, commit trailer <code>Agent: <slug></code>, PR title <code>[<slug>] ...</code>, Linear label <code>agent:<slug></code>, spec/test IDs in commit. CHANGELOG entry per release.
4. <b>Loop:</b> Spec → Test (failing) → Build → Test (pass) → Validation → Fix → Validated → Next step. Evidence at each stage, no done without proof.
5. <b>CODEOWNERS:</b> agents are not GitHub users, so <code>.github/CODEOWNERS</code> maps each agent's paths to <code>@sohail-adnan</code> (approver) with <code># Agent: <slug></code> comments. Enforcement = CODEOWNERS review + registry + commit trailer check in tests.
6. <b>Guardrails:</b> live [chilly.red](http://chilly.red) parked/deprecated, no live changes; provisioning dry-run ON; no secrets/tokens/passwords/full ICCID-IMSI/PII/supplier keys in Git/Notion/Linear/chat/logs; Sohail approves paid/destructive/outward/live.
7. <b>Evolution:</b> User Stories agent drafts, Sohail approves priority/scope; registry changes only via Coordinator + Sohail approval, versioned in Git + Notion mirror.

## Registry

| Slug | Agent | Responsibility | Owned paths | Boundary |
| --- | --- | --- | --- | --- |
| <code>ui-ux-design</code> | UI/UX Design | Figma/Stitch screens, premium Saily-like design, tokens | <code>docs/design/ specs/001*</code> | Design specs/screens/tokens; no production code |
| <code>theme-build</code> | Theme Build | chilly-premium theme test.blackbyte | <code>wp-content/themes/chilly-premium/</code> | Theme templates/parts/theme.json only |
| <code>plugin-build</code> | Plugin Build | Premium UI, dashboards, supplier plugins | <code>wp-content/plugins/</code> | Plugin code only, one plugin per feature |
| <code>qa-playwright</code> | QA/Playwright | Mobile/tablet/desktop light/dark matrix, defect list | <code>tests/e2e/ scripts/qa_gate.mjs</code> | QA evidence; fixes only via owning agent handoff |
| <code>pentest-security</code> | Pentest/Security | OWASP, P0/P1/P2, DevSecOps gate | <code>docs/OWASP* specs/003* scripts/security_gate.py tests/security/</code> | Security findings/gate; no live testing without authorization |
| <code>seo-backlinks</code> | SEO/Backlinks | Guides, IP pages, partner feed, guest posts (no spam/paid dofollow) | <code>docs/seo* specs/*seo*</code> | SEO content/feed specs; outreach only Sohail-approved |
| <code>supplier-api</code> | Supplier API | eSIMAccess/Quadcell/Multibyte contracts, mocks, dry-run | <code>specs/002* tests/api/</code> | Contract specs/mocks; no live orders/spend, keys never in Git |
| <code>cicd-devsecops</code> | CI/CD DevSecOps | GitHub Actions, FTPS staging, SBOM, rollback/release | <code>.github/ docs/CICD.md docs/RUNBOOK* docs/RELEASE.md docs/ROLLBACK* scripts/</code> | Pipeline/deploy staging only; live parked, manual approval |
| <code>tdd-sdd</code> | TDD/SDD | Specs, tests, acceptance criteria | <code>specs/ tests/ docs/TDD-SDD.md CONTRIBUTING.md</code> | Spec/test structure; no feature code |
| <code>user-stories</code> | User Stories | 28 stories P0/P1, evolve with Sohail approval | <code>specs/004-user-stories.md tests/stories/</code> | Stories/acceptance; priority Sohail approves |
| <code>notion-linear</code> | Notion/Linear | Progress sync, issues/projects, stage status | <code>docs/NOTION-LINEAR-PIPELINE.md specs/005*</code> | Mirror/status only; Git source of truth, no secrets |
| <code>browser-github</code> | Browser/GitHub | Workflows via UI (MCP 403), secrets names, Actions verification | <code>.github/workflows/ (via browser)</code> | Workflow sync/verification; never read/print secret values |
| <code>mail-role-email</code> | Mail/Role Email | Role mailboxes, threading, DKIM, identity | <code>docs/mail* specs/*mail*</code> | Role-email specs; no personal name/email unless Sohail specifies |
| <code>payments</code> | Payments | NOWPayments card/fiat, IPN fail-closed, refunds ops spec | <code>docs/payments* specs/*payment*</code> | Payment specs/diagnosis; no live charge without approval |
| <code>coordinator</code> | Coordinator | Phase planning, handover, status, agent assignment | <code>docs/AGENTS-REGISTRY.md agents/ specs/006* specs/007*</code> | Assigns single owner, tracks blockers; does not edit owned code |

## Handoff protocol

Coordinator assigns → owning agent spec/test → build → QA/Security validate (read-only findings) → owning agent fixes → CI green → staging deploy (CI/CD agent) → Notion/Linear sync (Notion/Linear agent) → Sohail approval for live/paid/outward.

Individual charters: <code>agents/<slug>.md</code>. Spec: <code>specs/007-agent-registry.md</code>. Validator: <code>tests/agents/test_agent_registry.py</code>.

## Update 2026-12-17 — 9 agents added (24 total)

Added: product, analytics, support-chatbot, legal-compliance, finance-billing, release-manager, performance-accessibility, localization, incident-oncall. Charters agents/\<slug>.md, registry docs/[AGENTS-REGISTRY.md](http://AGENTS-REGISTRY.md), CODEOWNERS per-agent mapping, validator 24 agents pass. Commit 9f633a8 chilly-red-test. Live parked/deprecated, dry-run ON, no secrets.

## Agent 25 added 2026-12-17

- <b>Gemini (</b><b><code>gemini</code></b><b>)</b> — Independent second-opinion review: UI/UX requirements, plugin architecture, design/API gap analysis (advisory only). Owned paths <code>docs/gemini* specs/*gemini*</code>. Boundary: advisory docs only, Coordinator validates facts, owning agent implements, no secrets/PII to Gemini, no code/live/spend. Charter agents/[gemini.md](http://gemini.md), commit f4277d4, validator 25 agents pass. Current assignment: review test.blackbyte premium theme/plugin pending defects + registry gaps, P0/P1 findings to Coordinator. Dashboard: Chilly Agent Working Dashboard agent #25 Working 10%.

## Update 2026-12-17 — UI/UX Google Stitch access

Sohail granted ui-ux-design agent Google Stitch connector access ([custom.google](http://custom.google)-stitch). Verified list\_projects OK, 0 projects. Allowlisted read/generate/edit/variants/design-systems/download; create/delete project blocked in helper pending explicit Sohail authorization. Charter agents/[ui-ux-design.md](http://ui-ux-design.md) + registry updated, commit 8f89204 chilly-red-test. Stitch writes only Coordinator-assigned task, exports tracked in Git docs/design/.
