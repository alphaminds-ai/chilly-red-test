# Product Story Backlog — Batch 1 decided by Sohail 2026-12-17 (SPEC-017)
Source: product + gemini advisory (gemini-3-flash-preview, 2026-12-17), coordinator-validated. Live parked, dry-run ON. Sohail decision 2026-12-17 18:42 Asia/Dubai: approve 01, approve 02 research-only, defer 03/04/05, reject 06.

## Batch 2026-12-17 (6 ideas, first batch)
### IDEA-20261217-01 Offline-first install pack [Recommend: APPROVE spec/build staging]
Status: Approved by Sohail 2026-12-17 — assigned plugin-build (build, TDD) + pentest-security review; SPEC-004 US-C12, Linear ALP-33.
Persona: traveler. As a customer, I want my QR + install steps saved for offline viewing, so that I can install without data/Wi-Fi.
- AC: Given I opened My eSIMs online, When I go offline, Then install steps + QR remain viewable on my device only. (Test: T-E2E-IDEA01)
- Effort S-M, risk: QR caching security — device-local, expiry, ownership, no shared cache; pentest review required. Owner: plugin-build + pentest-security.

### IDEA-20261217-02 Scheduled activation date [Recommend: APPROVE research/spec only]
Status: Approved research-only by Sohail 2026-12-17 — assigned supplier-api + product; no build until supplier capability confirmed + Sohail build approval; SPEC-004 US-C13, Linear ALP-34.
Persona: traveler. As a customer, I want to choose activation start date, so that validity is not wasted in transit.
- AC: Given supplier supports delayed activation, When I pick a future date, Then validity starts then; if unsupported, option hidden honestly. (Test: T-API-IDEA02)
- Effort M, dependency: supplier-api must confirm eSIMAccess/Quadcell/Multibyte capability first — not assumed. Owner: supplier-api + product.

### IDEA-20261217-03 Gift an eSIM [Recommend: DEFER]
Status: Deferred by Sohail 2026-12-17 — not re-pitched 30 days unless evidence changes.
Persona: traveler. As a customer, I want to buy and send a plan claim link to a friend, so that group travel is easy.
- AC: Given paid gift, When recipient claims once before expiry, Then eSIM belongs to recipient; sender cannot reuse. (Test: T-INT-IDEA03)
- Effort M, risk fraud/chargeback/claim-link abuse. After core checkout/usage validated.

### IDEA-20261217-04 Chilly credit wallet for refunds [Recommend: DEFER — legal/finance]
Status: Deferred by Sohail 2026-12-17 — not re-pitched 30 days unless evidence changes.
Persona: support/customer. As a customer, I want refund as store credit option, so that I can rebuy instantly.
- AC: Given approved refund, When I choose credit, Then balance applies at checkout once, ledger auditable. (Test: T-INT-IDEA04)
- Effort M, dependency legal-compliance + payments (stored value, expiry, refund rights — credit must never replace refund right without consent).

### IDEA-20261217-05 Shared family/team data pool [Recommend: DEFER — supplier]
Status: Deferred by Sohail 2026-12-17 — not re-pitched 30 days unless evidence changes.
Persona: family/reseller. As a group buyer, I want one pool shared across eSIMs, so that data is not stranded per device.
- AC: Given supplier pool support, When members consume, Then shared cap hard-stops all. (Test: T-API-IDEA05)
- Effort L, dependency Multibyte pool answer pending; do not promise.

### IDEA-20261217-06 Dynamic price elasticity engine [Recommend: REJECT for now]
Status: Rejected by Sohail 2026-12-17 — not re-pitched 30 days unless evidence changes.
Persona: admin. As admin, I want auto margin adjustment on supplier cost change.
- AC: Given cost change, When engine runs, Then prices update within floor rules. (Test: T-INT-IDEA06)
- Effort L, risk margin/pricing errors at catalog scale; manual 2x rule + rate-sheet intake (ALP-9) first. Revisit after supplier rates stable.

## Decision log
- 2026-12-17 18:42 Asia/Dubai Sohail: "Approve 1 + 2-research, defer 3-5, reject 6".
- 01 assigned build plugin-build + pentest-security; 02 assigned research supplier-api + product; 03/04/05 deferred; 06 rejected. Linear per-story issues for 01/02 only; ALP-32 loop tracking updated.

## 100 eSIM stories — High 46 approved by Sohail 2026-12-17 (ALP-42)
Status: **APPROVED High 46 only** (option A). Want 34 + Wishlist 20 **deferred** — not approved for build, no Linear build issues for them. Live chilly.red parked/deprecated, staging/test.blackbyte.net + chilly-red-test only, provisioning dry-run ON, no spend/paid order/payout.
Source: `workspace/your_files/chilly-100-stories-2026-12-17/README-100-stories.md` + `stories-100.csv` (Traveler 25, Agency 15, Reseller 15, Corporate 10, Support/Chatbot 12, Admin/Telemetry 13, Supplier/Platform 10). Existing SPEC-004 stories extended, not duplicated as done.
Approved High (46): US-001, US-002, US-003, US-004, US-005, US-006, US-007, US-009, US-010, US-019, US-020, US-022, US-026, US-027, US-029, US-038, US-039, US-041, US-043, US-044, US-050, US-054, US-060, US-066, US-067, US-068, US-069, US-070, US-072, US-078, US-079, US-080, US-081, US-082, US-083, US-084, US-087, US-088, US-091, US-092, US-093, US-094, US-095, US-097, US-098, US-100.
Deferred Want (34): US-008, US-011, US-012, US-013, US-017, US-018, US-021, US-028, US-030, US-031, US-033, US-034, US-036, US-042, US-045, US-046, US-048, US-049, US-051, US-053, US-056, US-057, US-059, US-064, US-065, US-071, US-073, US-074, US-077, US-085, US-086, US-089, US-096, US-099.
Deferred Wishlist (20): US-014, US-015, US-016, US-023, US-024, US-025, US-032, US-035, US-037, US-040, US-047, US-052, US-055, US-058, US-061, US-062, US-063, US-075, US-076, US-090.
Build grouping: 11 grouped epics by persona/plugin (not 46 duplicates), priority High, project Chilly test.blackbyte Wave 1-2 (P-ALP-1), parent ALP-42, single owner per Software Factory 22 (SPEC-022), validator + architect integration sign-off in each issue. Gate per story: TDD failing-test-first, AC→test IDs, Playwright light/dark mobile/desktop, evidence in Linear, dry-run ON. Supplier gate: never sell Quadcell/Multibyte flows until price/QR/ownership confirmed. Chatbot: external OpenAI key server-side only if/when Sohail provides it, never browser/chat/logs.

| Linear epic | Owner agent | Story IDs | Link |
|---|---|---|---|
| ALP-43 | `data-engineering` | US-001, US-002, US-084 | https://linear.app/alphaminds/issue/ALP-43/high46-e01data-engineering-catalog-search-honest-unlimited-sync-gate |
| ALP-44 | `theme-build` | US-003, US-004, US-019 | https://linear.app/alphaminds/issue/ALP-44/high46-e02theme-build-checkout-device-check-customer-dashboard |
| ALP-45 | `payments` | US-005 | https://linear.app/alphaminds/issue/ALP-45/high46-e03payments-payments-cryptocard-wallet-recovery-us-005 |
| ALP-46 | `pentest-security` | US-006, US-098 | https://linear.app/alphaminds/issue/ALP-46/high46-e04pentest-security-auth-owasp-security-gates-us-006-us-098 |
| ALP-47 | `backend` | US-007, US-020, US-038, US-039, US-083, US-095 | https://linear.app/alphaminds/issue/ALP-47/high46-e05backend-provisioning-qrinstall-refundreplace-ownership-us |
| ALP-48 | `data-engineering` | US-009, US-010, US-044, US-060 | https://linear.app/alphaminds/issue/ALP-48/high46-e06data-engineering-usage-meter-alertstop-up-own-data-analytics |
| ALP-49 | `backend` | US-026, US-027, US-029, US-041, US-043 | https://linear.app/alphaminds/issue/ALP-49/high46-e07backend-agency-reseller-accounts-bulk-markupwallet-us-026-us |
| ALP-51 | `support-chatbot` | US-022, US-050, US-066, US-067, US-068, US-069, US-070, US-072 | https://linear.app/alphaminds/issue/ALP-51/high46-e08support-chatbot-chatbot-diagnostics-ticketing-cost-controls |
| ALP-52 | `data-engineering` | US-078, US-079, US-080, US-081 | https://linear.app/alphaminds/issue/ALP-52/high46-e09data-engineering-admin-ops-telemetry-kpisrevenue-us-078-us |
| ALP-53 | `backend` | US-054, US-082, US-087, US-088, US-100 | https://linear.app/alphaminds/issue/ALP-53/high46-e10backend-platform-core-dry-run-sandbox-audit-backup-modular |
| ALP-54 | `supplier-api` | US-091, US-092, US-093, US-094, US-097 | https://linear.app/alphaminds/issue/ALP-54/high46-e11supplier-api-supplier-api-unified-interface |

Agent: notion-linear
