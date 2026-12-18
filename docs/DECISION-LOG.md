# Decision Log — Chilly (test only, live parked)

## 2026-12-18 18:02 Asia/Dubai — Gemini retired/removed (SPEC-060, Sohail)
Supersedes SPEC-056 dormant-not-deleted below (historical). Gemini is
removed from the agent roster (22 -> 21 active), assignment, next-owner
labels, dispatcher/watchdog and dashboard; `agents/gemini.md` deleted and
CODEOWNERS Gemini lines removed. Do not call Gemini. Replacement owners are:
improvement/PIP = Coordinator + Architect/Product/Quality; blocker
way-outs = Coordinator + Architect; reviews = Architect/Quality/Security/
Defect Hunter/Frontend/Integration/Product; keep/fix/rebuild =
Coordinator + Architect + Product. Issue #225. Live parked, dry-run ON.


## 2026-12-18 — Gemini dormant (SPEC-056, Sohail)
Gemini dormant, not deleted; not trusted for review until Sohail reactivates
after latest-model verification. Only gemini-3.1-flash-lite available;
stronger/latest unavailable/quota-blocked. Do not call the Gemini service.
Reassigned owners: improvement/PIP Coordinator, Architect, Product, Quality;
blocker way-outs
Coordinator+Architect; reviews Architect/Quality/Security/Defect Hunter/
Frontend/Integration/Product. Issue #225. Live parked, dry-run ON.

Source of truth for Sohail approvals. Git wins over Notion/Linear mirrors.
Guardrails on every decision: live chilly.red parked/deprecated (no live
changes), provisioning dry-run ON, no secrets/PII/full ICCID-IMSI in
Git/Notion/Linear/chat/logs, paid/destructive/outward needs separate approval.

## 2026-12-17 — Gemini all 4 approved by Sohail

Presented in `docs/gemini-decisions-simple-2026-12-17.md` (Gemini advisory,
Coordinator Muse validated). Sohail approved all four recommendations:

| ID | Decision | Approved option | Recorded in | Owner |
|---|---|---|---|---|
| DEC-2026-12-17-01 | Build Wave 1-2 roadmap | **Approve** — start Wave 1, then Wave 2 | `specs/008-product-wave1-2.md` | `product` (plan), `coordinator` (assignment) |
| DEC-2026-12-17-02 | Checkout/usage feature details | **Approve** — story delta incl. alerts/top-up partial P1→P0 promotion | `specs/004-user-stories.md` (US-C04/C05/C08/C09 delta) | `user-stories` |
| DEC-2026-12-17-03 | Linear access | **Write** — create/edit project + issues via Linear MCP | Linear project/issues (see below), `docs/NOTION-LINEAR-PIPELINE.md` | `notion-linear` |
| DEC-2026-12-17-04 | Emergency/incident rules | **Standard** rules adopted | `docs/incident-standard-rules.md` | `incident-oncall` |

### Explicitly NOT approved by this decision
- Live chilly.red changes/relaunch (parked/deprecated).
- Dry-run OFF, any real paid order, supplier write/spend, payout/refund.
  A controlled paid order still needs its own approval (one order, amount
  cap, supplier, refund plan) after the go/no-go gate in SPEC-008 passes.
- Card-payment claims before KYB/terms confirmation; public reseller
  storefronts; marketing/outreach; plugin/theme deletions (destructive
  steps in Wave 1-2 still need Sohail approval per item).
- Paid Notion/Linear/GitHub add-ons.

### Sequence (binding)
1. Fix P0 defects first: intermittent empty checkout (Gemini 001),
   My eSIMs/reseller soft-404 (002). Acceptance in SPEC-008.
2. Security/CI green: Semgrep findings fixed or justified, CI QA/Deploy
   green on chilly-red-test.
3. Linear write: project + Wave 1-2/P0 issues created, labels `agent:<slug>`.
4. Wave 1 → validation gate → Wave 2 (SPEC-008). No wave starts on a red gate.

### Linear record (created 2026-12-17, write scope granted)
- Project `P-ALP-1` "Chilly test.blackbyte Wave 1-2" (team AlphaMinds):
  https://linear.app/alphaminds/project/chilly-testblackbyte-wave-1-2-1b175eb65b28
- Issues ALP-11..ALP-20: G1 empty checkout, G2 My eSIMs 404, G3 Semgrep/CI,
  W1 core, W1 auth, W2 premium UI/catalog, W2 checkout delta, W2 usage/alerts,
  W2 RTL/currency/perf, incident-rules adoption. Labels `agent:<owner>`.

Agent: coordinator

## 2026-12-17 — 100 stories: High 46 approved (DEC-2026-12-17-05)
Sohail approved **High 46 of 100** eSIM stories (option A). Want 34 + Wishlist 20 deferred, not approved for build. Recorded: ALP-42 updated; 11 grouped High epics ALP-43, ALP-44, ALP-45, ALP-46, ALP-47, ALP-48, ALP-49, ALP-51, ALP-52, ALP-53, ALP-54 (project Chilly test.blackbyte Wave 1-2, Factory-22 owners, story IDs listed per epic — see `docs/PRODUCT-STORY-BACKLOG.md` + `specs/004-user-stories.md` addendum); Notion progress page comment. NOT approved: live chilly.red changes, dry-run OFF, paid order/spend/payout, Want/Wishlist build.
Agent: notion-linear

## 2026-12-18 — Partial migration to GitHub (SPEC-046)
Sohail approved moving specifications, decisions and defect evidence from
Notion/Linear to GitHub, updating the software factory, retaining migrated
source data for 30 days (until 2027-01-17) before any discarding, and
keeping data synced and accurate under the new strategy
(`docs/GITHUB-PARTIAL-MIGRATION.md`). Live issue tracking stays in Linear
and progress summaries stay in Notion because full migration has material
limitations (assessment in `docs/migration/2026-12-18/`). GitHub CLI
before GitHub MCP. NOT approved: live chilly.red changes, dry-run OFF,
paid order/spend, discarding source data before 2027-01-17.
Agent: coordinator
