# SPEC-004: User stories — Chilly travel eSIM
Status: Approved 2026-12-17 (DEC-2026-12-17-02, incl. checkout/usage delta below) | Date: 2026-12-17 | Repo: chilly-red-test only (live chilly.red parked/deprecated, no live changes)
Loop: Spec → Test (failing) → Build → Test (pass) → Validation → Fix → Validated → Next step
Guardrails: dry-run ON until Sohail approves one controlled paid order; catalog data-driven from WooCommerce (no hardcoded products/prices); supplier access super-admin only; resellers/customers/affiliates never get wp-admin or direct supplier access; role emails only (accounts@/orders@/support@/partners@ etc.), never personal name/email unless Sohail specifies; adaptive uniform 320–1440 light/dark, no overflow/seeping, zero Gravatar.

Priority: **P0** = launch-blocking for test-site validation. **P1** = needed soon after P0, not launch-blocking.
Every acceptance criterion maps to a test ID. Test types: T-E2E (Playwright QA gate), T-API (supplier mock contract), T-UNIT, T-INT (integration), T-SEC (security gate), T-MAN (manual, Sohail/device).

## Customer

### US-C01 [P0] Find a plan for my destination
As a customer, I want to search/select my destination and see real plans with data, validity, price and currency, so that I can choose without guessing.
- AC1 Given published WooCommerce catalog, When I search a destination, Then only that destination's published plans show, prices from products (not hardcoded). (Test: T-E2E-C01, T-INT-C01)
- AC2 Given a plan is draft/hidden/out-of-stock, When I browse/search, Then it never appears. (Test: T-E2E-C01b)

### US-C02 [P0] Understand “unlimited” / fixed data honestly
As a customer, I want fixed-data vs daily/FUP/unlimited, speed cap and hard-stop clearly labelled, so that I am not misled.
- AC1 Given a fixed-data plan, When I view it, Then copy says hard stop at data/validity end, with no unlimited/FUP/throttle wording. (Test: T-INT-C02)
- AC2 Given a daily/FUP plan, When I view it, Then daily allowance + fair-use speed are shown before checkout. (Test: T-E2E-C02)

### US-C03 [P0] Check device compatibility before paying
As a customer, I want to check my phone supports eSIM, so that I don't buy an unusable plan.
- AC1 Given I open compatibility check, When I pick/search my model, Then I get a clear supported/not-supported/unknown result. (Test: T-E2E-C03)

### US-C04 [P0] Buy and reach checkout with the right item
As a customer, I want one-click buy to basket/checkout with the selected plan, days and quantity, so that checkout shows exactly what I picked.
- AC1 Given I select a plan, When I tap Go to Checkout, Then /checkout/ shows that item, quantity and total (never empty 0.00 with an item in cart). (Test: T-E2E-C04)
- AC2 Given checkout at 320–1440 light/dark, When loaded, Then no overflow, one header/logo, console 0. (Test: T-E2E-1)
- AC3 Given price/validity changes after add-to-cart, When checkout loads, Then current price is shown with a change notice; stale price is never charged. (Test: T-INT-C04b)
- AC4 Given device marked incompatible/carrier-locked in checker, When buying, Then a blocking warning requires explicit acknowledgement before payment. (Test: T-E2E-C04b)

### US-C05 [P0] Pay safely, recover from payment failure
As a customer, I want clear payment options (crypto, or card via ChangeNOW Pro wallet on invoice only when actually enabled) and a retry path, so that a failed payment doesn't lose my order.
- AC1 Given card-via-wallet is not KYB-enabled, When I view checkout, Then copy does not claim direct card checkout. (Test: T-E2E-C05)
- AC2 Given payment fails/expires, When I return, Then order is unpaid/retryable and no eSIM is provisioned. (Test: T-INT-C05, T-API-4)
- AC3 Given crypto payment pending/underpaid/expired, When I view order status, Then each state has distinct copy + next action (wait / top-up difference / retry), no eSIM provisioned until fully paid. (Test: T-INT-C05b, T-E2E-C05b)
- AC4 Given overpaid/late payment after expiry, When IPN arrives, Then order is flagged for admin review, never auto-provisioned or auto-refunded. (Test: T-INT-C05c)
- AC5 Given duplicate charge/IPN, When processed, Then exactly one order/eSIM results (idempotency key visible in admin queue). (Test: T-INT-C05d, ties US-S02 AC2)

### US-C06 [P0] Log in without a password hassle
As a customer, I want one email-code login/register, so that I can access My eSIMs securely.
- AC1 Given I enter my email, When code is sent, Then From is accounts@chilly.red, Reply-To support@, code expires and is rate-limited. (Test: T-INT-C06, T-SEC-C06)
- AC2 Given I am a customer/reseller/affiliate, When I log in, Then I land on frontend dashboard, never wp-admin. (Test: T-E2E-C06)

### US-C07 [P0] Receive and install my eSIM QR
As a customer, I want my QR + install steps (iOS/Android, manual SM-DP+ fallback) after paid provisioning, so that I can activate before travel.
- AC1 Given dry-run ON, When an order completes in test, Then no real QR/supplier spend occurs and status says dry-run. (Test: T-API-C07)
- AC2 Given Sohail-approved controlled paid order, When provisioning succeeds, Then QR is shown once in My eSIMs + orders@ email, ownership-checked. (Test: T-MAN-C07, T-INT-C07)

### US-C08 [P0] See usage left and expiry
As a customer, I want a usage meter (used/remaining, %, expiry countdown, last-updated/staleness), so that I know when to top up.
- AC1 Given an active eSIM, When I open My eSIMs, Then meter matches supplier usage (cached ≤15 min, staleness shown). (Test: T-API-C08, T-E2E-C08)
- AC2 Given another customer's eSIM ID, When I request it, Then access is denied, no ICCID/IMSI leak; ICCID shown masked only, nickname per eSIM supported. (Test: T-SEC-C08, T-API-5)
- AC3 Given eSIM not installed / installed-never-connected / exhausted / expired, When I open My eSIMs, Then lifecycle state + correct next action show (install / connect help / top-up / buy new), never a misleading 0% meter. (Test: T-E2E-C08b)
- AC4 Given unlimited-daily plan, When meter loads, Then daily allowance, used today, throttle speed and reset time show; fixed-data shows hard-stop countdown with no FUP wording (ties US-C02). (Test: T-INT-C08b)
- AC5 Given supplier usage API down/stale >1h, When meter loads, Then last-known value + staleness label show, no fabricated fresh data. (Test: T-API-C08b)

### US-C09 [P0 alerts/top-up core; P1 remainder] Get low-data / expiry alerts and top up
Promotion approved 2026-12-17 (DEC-2026-12-17-02): alerts at 80/95/100% + expiry 48/24h and compatible top-up are P0; 50% alert + 2h expiry alert stay P1.
As a customer, I want alerts at 50/80/95/100% and expiry 48/24/2h, plus compatible top-up, so that I don't lose connectivity mid-trip.
- AC1 Given usage crosses a threshold, When alert job runs, Then one alert per threshold from orders@/accounts@, no duplicates. (Test: T-INT-C09)
- AC2 Given top-up, When I buy, Then only supplier-compatible packages are offered, reachable from the exhausted state and via email link (works with no data left). (Test: T-API-C09)

### US-C10 [P1] Local-IP / hotspot plans
As a customer, I want plans by confirmed IP country and hotspot-confirmed plans, so that apps needing local IP/hotspot work.
- AC1 Given verified IP/hotspot pages, When loaded, Then card count >0, buy reaches checkout, wording says “confirmed in plan details” (no guarantee for other plans). (Test: T-E2E-C10)

### US-C11 [P0] Get support
As a customer, I want support ticket/chatbot with order context and human handoff, so that install/usage problems get resolved.
- AC1 Given I raise a ticket, When submitted, Then it goes to support@ with order ref, I get confirmation, no personal email shown. (Test: T-INT-C11)
- AC2 Given chatbot usage/install intent, When I ask, Then it answers only for my own eSIMs, writes need confirmation. (Test: T-SEC-C11)

### US-C12 [P1] Offline-first install pack
Approved by Sohail 2026-12-17 (IDEA-20261217-01). Owner: plugin-build, security review: pentest-security.
As a customer, I want my QR + install steps saved for offline viewing, so that I can install without data/Wi-Fi.
- AC1 Given I opened My eSIMs online, When I go offline, Then install steps + QR remain viewable on my device only, ownership-checked, with expiry and no shared cache. (Test: T-E2E-IDEA01, T-SEC-IDEA01)

### US-C13 [P1 research-only] Scheduled activation date
Approved research-only by Sohail 2026-12-17 (IDEA-20261217-02). Owner: supplier-api + product. No build until eSIMAccess/Quadcell/Multibyte delayed-activation capability is confirmed from docs/API and Sohail approves build.
As a customer, I want to choose activation start date, so that validity is not wasted in transit.
- AC1 Given supplier supports delayed activation, When I pick a future date, Then validity starts then; if unsupported, option hidden honestly. (Test: T-API-IDEA02)

## Reseller

### US-R01 [P0] Reseller dashboard, no supplier access
As a reseller, I want my own dashboard (sales, margin, customers) without wp-admin/supplier keys, so that I can sell safely.
- AC1 Given reseller login, When I open dashboard, Then only my data shows; supplier routes return permission denied. (Test: T-SEC-R01, T-E2E-R01)

### US-R02 [P0] Set markup above floor price
As a reseller, I want to set markup with server-side floor at platform base price, so that I cannot sell below cost.
- AC1 Given markup below floor, When I save, Then server rejects/clamps and profit is credited correctly on sale. (Test: T-INT-R02)

### US-R03 [P1] Reseller storefront (test only until Sohail enables)
As a reseller, I want a cosmetic-colour storefront with my logo URL (no uploads), so that my brand shows without breaking the theme.
- AC1 Given reseller features host-gated off, When public visits reseller URL, Then it redirects to main store/My Account, data untouched. (Test: T-E2E-R03)
- AC2 Given test reseller on staging, When storefront loads 320–1440 light/dark, Then uniform header/footer, no overflow. (Test: T-E2E-R03b)

### US-R04 [P1] Reseller usage analytics
As a reseller, I want usage/sales analytics for my customers' eSIMs, so that I can support and upsell.
- AC1 Given my customer eSIMs, When I view analytics, Then aggregates only, no other reseller's data, no raw ICCID/IMSI. (Test: T-INT-R04, T-SEC-R04)

## Affiliate

### US-A01 [P0] Affiliate link/coupon and commission
As an affiliate, I want my link/coupon (10% customer discount, 10% commission, 30-day attribution), so that I earn on referred sales.
- AC1 Given referred paid order within 30 days, When commission job runs, Then 10% credited once (idempotent), coupon limits enforced. (Test: T-INT-A01)
- AC2 Given affiliate login, When I open dashboard, Then frontend only, no wp-admin. (Test: T-E2E-A01)

### US-A02 [P1] Affiliate payout request
As an affiliate, I want to request payout above threshold with status tracking, so that I get paid transparently.
- AC1 Given balance ≥ threshold, When I request payout, Then request is recorded, admin notified at partners@, no auto-pay without approval. (Test: T-INT-A02)

## Admin (Sohail / operator)

### US-AD01 [P0] Admin analytics at a glance
As an admin, I want KPI dashboard (sales, margin, orders, provisioning lag, supplier runway, dry-run banner), so that I can run the store.
- AC1 Given no real orders yet, When dashboard loads, Then honest zeros, no fabricated data. (Test: T-E2E-AD01)
- AC2 Given margin <15% or provisioning lag >60s or supplier runway <3 days, When threshold crossed, Then alert shows. (Test: T-INT-AD01)

### US-AD02 [P0] Fulfilment queue and refunds
As an admin, I want a fulfilment queue (paid → provisioning → delivered/failed) and refund ops, so that stuck orders are visible and fixable.
- AC1 Given provisioning failure, When I open queue, Then order, supplier, error and retry/refund actions show, writes need confirmation. (Test: T-INT-AD02, T-API-4)

### US-AD03 [P0] Catalog sync without duplicates
As an admin, I want daily supplier catalog sync (price = rule, e.g. 2x wholesale) with no duplicates/draft leakage, so that storefront stays accurate.
- AC1 Given sync runs, When complete, Then published count matches source, replicas/drafts stay hidden, partner feed regenerates. (Test: T-INT-AD03)

### US-AD04 [P1] SEO/content and partner feed
As an admin, I want guides/destination/IP pages, sitemap/schema and partner feeds, so that organic/partner traffic converts.
- AC1 Given feed regeneration, When partners fetch, Then IDs/prices match store, no wholesale/margin/secret fields. (Test: T-INT-AD04, T-SEC-AD04)

## Supplier ops (eSIMAccess / Quadcell / Multibyte)

### US-S01 [P0] Supplier health and balance
As a supplier ops operator, I want per-supplier health, balance/runway and last-sync, so that I top up before sales fail.
- AC1 Given supplier read call, When status loads, Then method/path correct, GET params preserved, HTTP status checked. (Test: T-API-1, T-API-2, T-API-3)
- AC2 Given supplier has no balance API (Quadcell/Multibyte), When status loads, Then “unknown” shown, never invented. (Test: T-API-S01)

### US-S02 [P0] Provisioning safety: dry-run, idempotency, webhook
As a supplier ops operator, I want dry-run guard, write confirmation + idempotency keys, and fail-closed webhook (HMAC, amount/currency/payment-id checks), so that no double-charge/double-provision happens.
- AC1 Given dry-run ON, When provisioning attempted, Then blocked, balance unchanged. (Test: T-API-4, T-API-C07)
- AC2 Given duplicate webhook/IPN, When received, Then processed once. (Test: T-INT-S02)

### US-S03 [P1] Replica plans pending supplier mapping
As a supplier ops operator, I want fixed-data replica drafts (Quadcell/Multibyte) hidden with blank prices until mapping/rates arrive, so that nothing unpriced publishes.
- AC1 Given replica draft, When public browses/searches/sitemap/feed, Then zero replica mentions; publish needs Sohail approval. (Test: T-INT-S03, T-E2E-S03)

### US-S04 [P1] Test fixtures on test site only
As a supplier ops operator, I want test plans/resellers only on chilly-red-test/staging, draft/hidden/no-price, so that testing never pollutes live.
- AC1 Given test fixture created, When checked publicly, Then 404/hidden, reseller inactive, no mail sent. (Test: T-INT-S04)

## Cross-cutting

### US-X01 [P0] Uniform adaptive UI
As any user, I want every page adaptive and uniform (header/logo/flags/buttons/footer, light default + dark switch), so that nothing seeps/leaks/overflows.
- AC1 Given key pages 320–1440 light/dark hard-refresh, When QA gate runs, Then overflow 0, console 0, failed/aborted 0, gravatar.com 0, external domains inventoried. (Test: T-E2E-1)

### US-X02 [P0] Security / OWASP pipeline gate
As an admin, I want OWASP DevSecOps stages (secrets, SAST, SCA, SBOM, DAST staging-only) in CI, so that vulnerable code doesn't deploy.
- AC1 Given a secret/vuln pattern in code, When security gate runs, Then build fails without echoing the secret. (Test: T-SEC-X02, specs/003)

### US-X03 [P1] Role-email identity
As any user, I want mail from the right role address (accounts/orders/support/partners/offers gated), so that trust and replies work.
- AC1 Given any system mail, When sent, Then From/Reply-To match role map, DKIM/SPF/DMARC aligned before marketing. (Test: T-INT-X03)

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
