# SPEC-008: Product — Wave 1-2 plan (approved 2026-12-17)
Status: Approved (DEC-2026-12-17-01/02) | Owner: `product` | Coordinator: `coordinator`
Scope: test.blackbyte.net + chilly-red-test only. Live chilly.red parked/deprecated,
no live changes. Provisioning dry-run ON; no paid order/spend in either wave.
Loop: Spec → Test (failing) → Build → Test (pass) → Validation → Fix → Validated.
Source of truth: GitHub `alphaminds-ai/chilly-red-test` Issues/Project #1/docs
(superseded: Linear/Notion disconnected 2026-12-18, read-only retention;
Gemini retired for the factory 2026-12-18, never assigned or called).
Single owner per item (registry); validators read-only; deletions need Sohail approval.

## Entry gate (before Wave 1 build)
| # | Item | Owner → validator | Acceptance test |
|---|---|---|---|
| G1 | Fix defect 001 intermittent empty checkout (session/cart race) | `plugin-build` → `qa-playwright` | T-E2E-C04: add to cart, refresh 10x, checkout item+total persist 100%, never empty 0.00 |
| G2 | Fix defect 002 My eSIMs/reseller soft-404 (route guards) | `plugin-build` → `qa-playwright`, `pentest-security` | T-E2E-C08: logged-in customer/reseller /my-esims/ 200 with own data; cross-customer denied (T-SEC-C08) |
| G3 | Semgrep findings fixed or justified; CI QA/Deploy green | `pentest-security` + `cicd-devsecops` → `browser-github` (Actions verify) | T-SEC-X02 + Actions run green linked on the GitHub issue |
| G4 | GitHub project + issues exist, labels current | `sdlc-management` → `coordinator` | T-INT-G04: Project #1 + Wave 1-2 issues labelled `agent:<slug>`, status/priority/next-owner set, no duplicates |

## Wave 1 — Core platform (plugin consolidation wave 1)
Build/merge: `chilly-core` (dry-run guard, audit, capability/feature-flag
registry, host-gating) + `chilly-mcp-abilities` + `chilly-security-auth` +
`chilly-mail-identity` (keep). Legacy platform/saas/multisite glue split;
core-mcp + wordpress-mcp merge; social-login merged gated/disabled (v2.2.5
crash lesson: standalone never re-enabled).
| Item | Owner → validator | Acceptance test |
|---|---|---|
| Dry-run guard + audit log on every write | `plugin-build` → `pentest-security` | T-API-4/T-API-C07: dry-run blocks provisioning, balance unchanged, write audited |
| MCP ability registry, super-admin supplier access only | `plugin-build` → `pentest-security` | Unauth MCP denied; reseller/customer supplier routes permission-denied (T-SEC-R01); writes need confirmation |
| Email-code auth, frontend-only dashboards | `plugin-build` → `qa-playwright` | T-E2E-C06/T-SEC-C06: login once → dashboard, no second prompt (defect 003), never wp-admin |
| Role-mail identity (accounts/orders/support/partners) | `mail-role-email` (spec) + `plugin-build` → `qa-playwright` | T-INT-C06/T-INT-X03: From/Reply-To per role map, code expiry + rate limit |
| Spec/test IDs for every Wave 1 AC | `tdd-sdd` + `user-stories` | T-INT-W1AC: AC→test map complete (tests/stories/test_issue104_spec008_ac_map.py), failing test before build, no orphan AC |
| Staging deploy + rollback path | `cicd-devsecops` → `release-manager` (go/no-go) | T-INT-DEP01: FTPS staging deploy + smoke green; rollback drill executed and noted with evidence |

Wave 1 exit: all acceptance tests green on staging, OWASP + QA gates pass,
CHANGELOG/README updated, GitHub issue Done with evidence linked. Deleting
merged legacy plugins = separate Sohail approval after migration proof.

## Wave 2 — Single premium UI layer + catalog + checkout/usage delta
Build/merge: `chilly-premium-theme` + `chilly-ui` (universal header/footer/
cart-drawer/flags/currency/language, absorbs legacy loader) + `chilly-catalog`
(destinations/commerce/autocomplete). One premium layer only; duplicates
deleted after migration + Sohail approval.
| Item | Owner → validator | Acceptance test |
|---|---|---|
| Universal chrome, no duplicate header/currency/bottom-nav; cart overlay only | `theme-build` + `plugin-build` → `qa-playwright`, `ui-ux-design` (screens/tokens) | T-E2E-1: 320–1440 light/dark hard-refresh, overflow/console/failed/gravatar 0; defect 005 flags render, 006 cart header intact |
| Search/destination + honest fixed-vs-FUP copy + compatibility | `plugin-build` → `qa-playwright` | T-E2E-C01/C02/C03, defect 004 search params load results; draft/replica leakage 0 (T-INT-AD03) |
| Checkout delta (DEC-02): price-change notice, incompatible-device block, crypto pending/underpaid/overpaid/expired/late states, idempotency | `plugin-build` + `payments` (spec) → `qa-playwright`, `pentest-security` | T-INT-C04b, T-E2E-C04b, T-INT-C05b/c/d, T-E2E-C05b: no provision before fully paid; overpaid/late → admin review, never auto-provision/refund |
| Usage delta (DEC-02): lifecycle states, daily/FUP meter, stale-data label, masked ICCID + nickname | `plugin-build` + `supplier-api` (contract/mock) → `qa-playwright`, `pentest-security` | T-E2E-C08b, T-INT-C08b, T-API-C08b: never misleading 0%; cache ≤15min, staleness shown |
| Alerts/top-up promoted P0 (80/95/100%, expiry 48/24h; 50% + 2h stay P1) | `plugin-build` + `support-chatbot` (help intents) → `qa-playwright` | T-INT-C09 one alert/threshold, orders@ identity; T-API-C09 compatible top-up only, reachable with no data left |
| RTL logical properties + currency picker/format | `localization` (spec) + `theme-build` → `qa-playwright` | T-E2E-RTL01: ar/ur 390/1440 light/dark mirror correct; currency switch updates all prices + persists, display≠settlement labelled |
| Perf/a11y budgets on Wave 2 pages | `performance-accessibility` → `qa-playwright` | T-E2E-PERF01/T-E2E-A11Y01: Core Web Vitals within budget + WCAG findings list with severity; fixes via owning agent, re-measured |

Wave 2 exit: same evidence bar as Wave 1. Waves 3-8 (supplier core,
provisioning/payments, usage-analytics/dashboards, reseller/affiliate, SEO,
backup/legal) are NOT approved by DEC-01 and need their own go decision.

## Permanent agents — Wave 1-2 assignment
| Agent | Wave 1-2 role |
|---|---|
| `coordinator` | Assignment, sequencing, pending/blocker status to Sohail |
| `product` | This plan, go/no-go scope, success metrics (no fabricated data) |
| `user-stories` | SPEC-004 delta (DEC-02), AC wording |
| `tdd-sdd` | Spec/test structure, AC→test IDs |
| `sdlc-management` | GitHub issues/Project #1 hygiene, AC→test map, stale-reference refresh |
| `ui-ux-design` | Figma/Stitch screens + tokens for Wave 2 chrome/checkout/usage |
| `theme-build` | Premium theme, universal chrome, RTL CSS |
| `plugin-build` | Core/MCP/auth/mail plugins (W1); UI/catalog/checkout/usage (W2) |
| `qa-playwright` | Validation matrix + defect lists both waves (read-only) |
| `pentest-security` | OWASP/Semgrep gate, auth/supplier-access validation |
| `cicd-devsecops` | CI gates, staging deploy, rollback |
| `browser-github` | Actions/workflow verification via UI/MCP |
| `release-manager` | Wave exit go/no-go checklist, release notes |
| `incident-oncall` | Standard incident rules (DEC-04), P0/P1 command |
| `supplier-api` | Usage/provisioning contracts + mocks, dry-run (no live orders) |
| `payments` | Crypto payment-state + IPN fail-closed spec (no live charge) |
| `finance-billing` | Margin/floor + reconciliation spec for checkout states |
| `legal-compliance` | Checkout/refund/eligibility copy review (Sohail/counsel approves) |
| `support-chatbot` | Install/usage/alert help intents, human handoff |
| `analytics` | Checkout/usage event + KPI specs (consent-gated, no IDs in Git) |
| `seo-backlinks` | No Wave 1-2 build; guard destination/IP pages against catalog change |
| `localization` | RTL/currency/transactional-i18n specs + QA runs |
| `performance-accessibility` | Perf budgets + WCAG audit Wave 2 |
| `mail-role-email` | Role identity, DKIM/SPF/DMARC state for alert/auth mail |

## Go/no-go for a controlled paid order (unchanged, separate approval)
Entry gate + Waves 1-2 exit evidence green; IPN fail-closed proven; QR +
usage proven in dry-run/mock; refund/retry operable; role-mail verified;
then Sohail explicitly approves dry-run OFF for exactly one order with
amount cap, supplier, refund plan. Anything less = NO-GO, dry-run stays ON.

Agent: product
