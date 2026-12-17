# Wave 1-2 Assignments & Status — Chilly (test only)

Updated: 2026-12-17 ~18:10 Asia/Dubai | Owner: `coordinator` (+ `tdd-sdd`)
Scope: `sohail-adnan/chilly-red-test` + test.blackbyte.net staging only.
Live chilly.red parked/deprecated — no live changes. Provisioning
dry-run ON — no paid order, supplier write, spend, or payout approved.
Plan: `specs/008-product-wave1-2.md` (DEC-2026-12-17-01/02);
guards `specs/009-checkout-routing-guards.md`; supplier
`specs/010-supplier-rate-mapping.md` (ALP-9); analytics
`specs/011-analytics-config-consent-events.md` (ALP-10).
Loop: Spec → Test (failing) → Build → Test (pass) → Validation → Fix →
Validated. Single owner per item; validators read-only; deletions and
paid/destructive/outward/live steps need Sohail approval per item.

## Test status at this snapshot (honest, time-boxed)

- At assignment time parent reported `tests/run.py` FAIL: guards,
  `cpui.js` missing needle (TDD in progress, parallel lane editing).
- Re-run by this lane 2026-12-17 ~18:07 Asia/Dubai from repo root:
  `python3 tests/run.py` → `TDD checks pass: 13 specs, fixtures ok`
  (exit 0), i.e. the parallel guard fix had landed locally by then.
  Note: `run.py` uses relative paths — it must be run from repo root.
- Local pass ≠ staging validated. No Playwright/staging evidence is
  claimed here for G1/G2; that is `qa-playwright` ALP-8 after deploy.
- This file was the only file edited/pushed by this lane; concurrent
  lanes owned `wp-content/`, `tests/`, `specs/008-011`, README/CHANGELOG.

## Entry gate G1-G4 (SPEC-008) — status

| # | Item | Owner → validator | Acceptance | Linear | Status | Blocker / evidence |
|---|---|---|---|---|---|---|
| G1 | Fix intermittent empty checkout (Gemini 001) | `plugin-build` → `qa-playwright` | T-E2E-C04: add to cart, refresh 10x, item+total persist 100%, never empty 0.00 | ALP-11 canonical (ALP-5 earlier duplicate) | **In Progress — not passed** | SPEC-009 guard + local tests pass (above); staging deploy + Playwright 10x evidence still pending (ALP-8). Duplicate ALP-5/ALP-11 closure needs coordinator/Sohail confirm. |
| G2 | Fix My eSIMs/reseller soft-404 (Gemini 002) | `plugin-build` → `qa-playwright`, `pentest-security` | T-E2E-C08 logged-in 200 own data; T-SEC-C08 cross-customer denied, masked ICCID | ALP-12 canonical (ALP-6 theme lane) | **In Progress — not passed** | Guard local tests pass; staging logged-in customer/reseller + cross-customer evidence pending. |
| G3 | Semgrep fixed/justified; CI QA/Deploy green | `pentest-security` + `cicd-devsecops` → `browser-github` | T-SEC-X02 + Actions run green linked in Linear | ALP-7 / ALP-13 | **Partial — not formally closed** | Semgrep triage done, 0 findings locally (`docs/SEMGREP-TRIAGE-2026-12-17.md`, commit `5e9021e`); parent reports Actions green + v0.1.0. Remaining: `security.yml` sync (GitHub MCP 403 on workflows, browser lane) and Actions run link recorded in Linear. |
| G4 | Linear project + issues; Notion mirror current | `notion-linear` → `coordinator` | Project + Wave 1-2 issues labelled `agent:<slug>`, no duplicates | Project P-ALP-1, ALP-5..ALP-20 | **Mostly done — not clean** | Project/issues/labels/Notion mirror exist (see Evidence; `docs/ALP-ASSIGNMENTS-2026-12-17.md`). Duplicates/overlaps ALP-5↔11, ALP-6↔12, ALP-7↔13 unresolved; nothing closed without confirm. |

No wave build starts on a red gate (DECISION-LOG sequence). G1/G2
staging validation is therefore the critical path, ahead of Wave 1.

## Assignment matrix — all 25 permanent agents

Linear mapping: ALP-5..ALP-12 verified in
`docs/ALP-ASSIGNMENTS-2026-12-17.md`; ALP-13..ALP-20 titles per
`docs/DECISION-LOG.md` order (G3, W1 core, W1 auth, W2 premium
UI/catalog, W2 checkout, W2 usage/alerts, W2 RTL/currency/perf,
incident rules) — verify exact issue before closing/commenting.
"—" = no dedicated issue yet; `notion-linear` creates/labels it via
coordinator, no duplicate issues.

| # | Owner agent | Validator | Wave 1-2 task | Acceptance | Linear | Status | Blocker |
|---|---|---|---|---|---|---|---|
| 1 | `coordinator` | `product` / Sohail | Assignment, sequencing, pending/blocker status; this matrix | Matrix + gates current; blockers named with owner | ALP-5..20 (coord.) | In Progress | Duplicate-issue closure confirm (ALP-5/6/7) |
| 2 | `product` | `coordinator` | SPEC-008 plan, go/no-go scope, success metrics (no fabricated data) | DEC-01/02 scope held; Waves 3-8 not started without go | ALP-9/10 scope, ALP-14..19 | Approved / In Progress | Sohail go for anything beyond Wave 1-2 |
| 3 | `user-stories` | `tdd-sdd` | SPEC-004 delta (DEC-02), AC wording | AC→test IDs complete for checkout/usage/alerts delta | ALP-17/18 | Done (spec) / validate W2 | None for spec; build waits gate |
| 4 | `tdd-sdd` | `qa-playwright` | Spec/test structure, AC→test IDs, failing-test-first | Every Wave 1-2 AC has test ID; `tests/run.py` green from repo root | ALP-11/12 guards, ALP-14..19 | In Progress | Guard tests green locally; staging E2E IDs pending ALP-8 |
| 5 | `notion-linear` | `coordinator` | Linear project/issues, Notion mirror (DEC-03) | G4: labelled issues, mirror current, no duplicates | P-ALP-1, ALP-5..20 | In Progress | Duplicate/overlap resolution (G4) |
| 6 | `ui-ux-design` | `qa-playwright` | Figma/Stitch screens + tokens, Wave 2 chrome/checkout/usage | Screens/tokens tracked in Git; no prod code | ALP-16 | Queued (Wave 2) | Wave 1 exit; Stitch create/delete needs Sohail auth |
| 7 | `theme-build` | `qa-playwright` | Premium theme, universal chrome, RTL CSS; ALP-6 theme lane | T-E2E-1 320-1440 light/dark, overflow/console 0 | ALP-6, ALP-16/19 | In Progress (ALP-6) | G2 staging evidence; Wave 2 after W1 |
| 8 | `plugin-build` | `qa-playwright`, `pentest-security` | W1 core/MCP/auth/mail plugins; W2 UI/catalog/checkout/usage; G1/G2 guards | SPEC-008 W1/W2 tables; T-E2E-C04/C08; dry-run guard audited | ALP-5/11, ALP-12, ALP-14..18 | In Progress | Staging deploy + QA validation; legacy deletions need Sohail approval |
| 9 | `qa-playwright` | `coordinator` | Validation matrix + defect lists, both waves (read-only) | ALP-8 full matrix logged-in checkout, mobile/desktop light/dark, defect evidence | ALP-8 | Todo / queued | ALP-11/12 fixes deployed to staging first |
| 10 | `pentest-security` | `browser-github` (Actions) | OWASP/Semgrep gate, auth/supplier-access validation | T-SEC-X02, T-SEC-C08/R01; no unauth P0/P1 | ALP-7/13, ALP-12/15 | In Progress | `security.yml` sync + Actions link in Linear |
| 11 | `cicd-devsecops` | `release-manager` | CI gates, FTPS staging deploy, rollback | QA/Deploy green; staging smoke green; rollback drill noted | ALP-7/13 | In Progress | Workflow sync via browser (MCP 403 workflows) |
| 12 | `browser-github` | `coordinator` | Actions/workflow verification via UI/MCP | Actions run green linked in Linear (G3) | ALP-7/13 | In Progress | Browser session for workflow files; never read secret values |
| 13 | `release-manager` | Sohail / `coordinator` | Wave exit go/no-go checklist, release notes, v0.1.0 baseline | Exit checklist signed with evidence; live release NO-GO while parked | ALP-13..20 exits | Queued | Wave evidence; live/dry-run-off separate Sohail approval |
| 14 | `incident-oncall` | `coordinator` | Standard incident rules (DEC-04), P0/P1 command | `docs/incident-standard-rules.md` adopted; close only with evidence | ALP-20 | Done (rules) / on-call | None; live incidents n/a while parked |
| 15 | `supplier-api` | `finance-billing`, `pentest-security` | SPEC-010 rate/mapping intake, usage/provisioning contracts + mocks, dry-run | T-API-S05..S07, T-INT-S03, T-API-4: blank/blocked, fail-closed, no invented prices | ALP-9 | In Review — blocked | Multibyte rate sheet/apiToken/Rate Plan ID/endpoint; Quadcell codes+wholesale export; Sohail margin rule + publish approval |
| 16 | `payments` | `pentest-security`, `qa-playwright` | Crypto payment-state + IPN fail-closed spec (no live charge) | T-INT-C05b/c/d, T-E2E-C05b: no provision before fully paid; overpaid/late → admin review | ALP-17 | Queued (Wave 2 spec) | KYB/terms confirm before card claims; no live charge approval |
| 17 | `finance-billing` | `product` | Margin/floor + reconciliation spec for checkout states | Retail derived from wholesale×rule; honest runway (unknown ≠ invented) | ALP-9 validator, ALP-17 | Queued | Supplier wholesale inputs (ALP-9); Sohail margin rule |
| 18 | `legal-compliance` | Sohail/counsel | Checkout/refund/eligibility + consent copy review | Copy approved; not legal advice | ALP-10 consent, ALP-17 | Queued | Sohail/counsel approval; consent banner copy for ALP-10 |
| 19 | `support-chatbot` | `qa-playwright` | Install/usage/alert help intents, human handoff | Alert/help intents ownership-checked; no supplier writes w/o confirmation | ALP-18 | Queued (Wave 2) | Usage/alert build (ALP-18) |
| 20 | `analytics` | `coordinator` | SPEC-011 config/consent/events, KPI specs (consent-gated, no IDs in Git) | T-ANA-1..5: blank/disabled = zero calls; no PII; no purchase on dry-run | ALP-10 | In Review — blocked | Sohail: GA4/GTM/Pixel/Search Console values + staging stream + consent copy; no tag enabled |
| 21 | `seo-backlinks` | `coordinator` | No Wave 1-2 build; guard destination/IP pages vs catalog change | No spam/paid dofollow; replica leakage 0 in feed/sitemap | — (guard ALP-16) | Guard only | Outreach needs Sohail approval; catalog change in W2 |
| 22 | `localization` | `qa-playwright` | RTL/currency/transactional-i18n specs + QA | ar/ur 390/1440 light/dark mirror correct; currency persists, display≠settlement labelled | ALP-19 | Queued (Wave 2) | Wave 2 chrome build |
| 23 | `performance-accessibility` | `qa-playwright` | Perf budgets + WCAG audit, Wave 2 pages | Core Web Vitals + WCAG findings list; fixes via owning agent | ALP-19 | Queued (Wave 2) | Wave 2 pages on staging |
| 24 | `mail-role-email` | `qa-playwright` | Role identity (accounts/orders/support/partners), DKIM/SPF/DMARC state | T-INT-C06/X03 From/Reply-To per role map; code expiry + rate limit | ALP-15 | Queued (Wave 1) | DKIM proof; alert/auth mail depends on W1 auth |
| 25 | `gemini` | `coordinator` (validates) | Advisory second-opinion review of wave exit evidence | Review recorded; facts validated by coordinator; no code/live/spend | ALP-11..20 review | Advisory | Exit evidence to review; no secrets/PII to Gemini |

## Wave 1 exit criteria (SPEC-008)

- [ ] Entry gate G1-G4 passed with staging evidence (not local only).
- [ ] `chilly-core` dry-run guard + audit on every write (T-API-4/C07:
      provisioning blocked, balance unchanged, write audited).
- [ ] MCP ability registry: super-admin supplier access only; unauth
      denied; reseller/customer supplier routes denied (T-SEC-R01);
      writes need confirmation.
- [ ] Email-code auth, frontend-only dashboards (T-E2E-C06/T-SEC-C06:
      one login, never wp-admin); role-mail identity (T-INT-C06/X03).
- [ ] AC→test map complete, failing test before build (`tdd-sdd`).
- [ ] Staging FTPS deploy + smoke green; rollback path noted;
      `release-manager` go/no-go recorded.
- [ ] OWASP + QA gates pass; CHANGELOG/README updated by owning lane;
      Linear Done with evidence links; Notion note updated.
- [ ] Legacy plugin deletions: separate Sohail approval after
      migration proof — not part of exit by default.

## Wave 2 exit criteria (SPEC-008)

- [ ] Wave 1 exit signed; single premium UI layer only
      (`chilly-premium-theme` + `chilly-ui` + `chilly-catalog`).
- [ ] Universal chrome: no duplicate header/currency/bottom-nav, cart
      overlay only (T-E2E-1; Gemini 005 flags, 006 cart header).
- [ ] Search/destination + honest fixed-vs-FUP copy + compatibility
      (T-E2E-C01/C02/C03, Gemini 004; replica leakage 0, T-INT-AD03).
- [ ] Checkout delta: price-change notice, incompatible-device block,
      crypto pending/underpaid/overpaid/expired/late, idempotency
      (T-INT-C04b, T-E2E-C04b, T-INT-C05b/c/d, T-E2E-C05b).
- [ ] Usage delta: lifecycle, daily/FUP meter, stale-data label,
      masked ICCID + nickname (T-E2E-C08b, T-INT-C08b, T-API-C08b;
      cache ≤15min, never misleading 0%).
- [ ] Alerts/top-up P0: 80/95/100%, expiry 48/24h (T-INT-C09,
      T-API-C09 compatible top-up only, reachable with no data left).
- [ ] RTL logical properties + currency picker/format; perf/a11y
      budgets reported (`performance-accessibility` → `qa-playwright`).
- [ ] Same evidence bar as Wave 1. Waves 3-8 need their own go
      decision; duplicate deletions need Sohail approval.

Controlled paid order remains NO-GO until SPEC-008 go/no-go passes
and Sohail explicitly approves dry-run OFF for exactly one order
(amount cap, supplier, refund plan). Nothing in Wave 1-2 changes that.

## Evidence links

- Repo: https://github.com/sohail-adnan/chilly-red-test
- Actions: https://github.com/sohail-adnan/chilly-red-test/actions
  (parent-reported green; run link to be recorded in ALP-7/ALP-13, G3)
- Release v0.1.0: https://github.com/sohail-adnan/chilly-red-test/releases/tag/v0.1.0
- Head before this file: `4b3170de3196d10aa00f9eb8ab1417749f1cf738`
  (ALP-5/6 SPEC-009 guards); prior `5b19572ceb97836dfa5a5d3892b9255054b0848c`
  (ALP-5..12 matrix), `d0fedffe6486b413e5aec7bb2fe516b488695be6`
  (SPEC-010/011, ALP-9/10); Semgrep triage `5e9021e0133e83392a8e61c734a6d0881ee6ab1c`;
  SPEC-008 decision `4582e02aa53860501d8241a6e3d48c11f356e34e`.
- Linear project P-ALP-1: https://linear.app/alphaminds/project/chilly-testblackbyte-wave-1-2-1b175eb65b28
  (issues ALP-5..ALP-20; assignment detail in
  `docs/ALP-ASSIGNMENTS-2026-12-17.md`)
- Notion progress: https://www.notion.so/439f20eb74b08101b6b3ee5941688fc3
- Notion agent registry: https://www.notion.so/439f20eb74b081a0949cf6e248c2aa4c
- Git source of truth wins over Notion/Linear mirrors on conflict.

## Next sequence

1. `plugin-build`/`theme-build`: land SPEC-009 guards on staging
   (dry-run ON, `.bak` rollback), push via owning lane.
2. `qa-playwright` ALP-8: full matrix incl. T-E2E-C04 10x refresh and
   T-E2E-C08/T-SEC-C08 logged-in + cross-customer; defect list.
3. `browser-github` + `cicd-devsecops`: sync `security.yml`, verify
   Actions green, link run in ALP-7/ALP-13 → close G3 formally.
4. `notion-linear` + `coordinator`: resolve ALP-5↔11, ALP-6↔12,
   ALP-7↔13 duplicates (Sohail/coordinator confirm) → close G4.
5. Gate review (`coordinator`/`product`/`release-manager`, `gemini`
   advisory): G1-G4 evidence → Wave 1 go/no-go. No red-gate start.
6. Wave 1 build (ALP-14 core, ALP-15 auth/mail) → validation → exit.
7. Wave 2 build (ALP-16 UI/catalog, ALP-17 checkout, ALP-18
   usage/alerts, ALP-19 RTL/currency/perf) → validation → exit.
8. Parallel blocked lanes stay blocked, not invented: ALP-9 supplier
   inputs, ALP-10 analytics IDs/consent. Paid order: separate approval.

Agent: coordinator
