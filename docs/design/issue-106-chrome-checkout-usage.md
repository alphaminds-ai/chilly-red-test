# Issue #106 design — chrome, checkout states, usage/alerts (SPEC-008 W2)

Owner: `ui-ux-design` · Consumers: `theme-build`, `plugin-build` ·
Validators: `qa-playwright` (visual/functional), `architect` (integration sign-off)
Status: design artifact for review. Design only — no production code in this change.
Live chilly.red parked; staging test.blackbyte.net only; provisioning dry-run ON.

Honest scope note: no Figma file or Google Stitch project was created for this
artifact (Stitch `create_project` is blocked in the helper until Sohail
authorises unblocking, and no Chilly Figma file is assigned). This document is
the screen/state/token specification those tools would export; token values are
grounded in the existing theme tokens
(`wp-content/themes/chilly-premium/assets/css/main.css`, V2 Premium set), not
invented. Architect to confirm values against current `main` before build.

## 1. Acceptance mapping (issue #106)

| Acceptance item | Covered in |
|---|---|
| Screens/tokens for universal chrome | §3, tokens file |
| Checkout states | §4 |
| Usage/alerts | §5 |
| Light/dark | §2 (single source `html[data-theme]`, default light) |
| Mobile/tablet/desktop | §3 breakpoint table (320–1440) |
| Gemini 005 flags render | §3.4 |
| Gemini 006 cart header intact | §3.5 |
| Design only, no production code | this PR touches `docs/design/` only |

## 2. Tokens (see `issue-106-tokens.json`)

Colour roles, light → dark: brand `--chilly-red #E30613` (hover
`--chilly-red-dark #B90510`, soft wash `--chilly-red-soft #FFF0F1` → `#2A1116`),
`--ink #0B1526 → #F2F6FC`, `--muted #52637A → #B3C2D6`, `--bg #FBFCFE → #071426`,
`--surface #FFFFFF → #0D213E`, `--surface-2 #EEF3F9 → #102845`,
`--border #E8EDF4 → #1C3557`, `--success #0B7A55 → #34D399`,
`--warning #B45309 → #FBBF24`, `--info #1D4ED8 → #7FB0FF`.
Navy `--navy #0A1628` / `--navy-2 #10233F` are theme-invariant brand surfaces.
Shape/space: radius 10 / 22 / 26 / pill 999; bottom-nav 68px, minimum tap
target 44px, gutter `clamp(16px,4vw,32px)`. Header height and content wrap
in the tokens file are **base values with responsive overrides** (architect
7861544878): `--header-h` 68px base, **60px at ≤768**; `--wrap` 1240px base,
**1280px at ≥1440**. Shadows are tokens too: `--shadow`
`0 18px 40px rgba(11,21,38,.08)` → `rgba(0,0,0,.45)` dark, `--shadow-sm`
`0 10px 30px rgba(11,21,38,.05)` → `rgba(0,0,0,.35)` dark.
Type: Inter body 16px/1.6, Montserrat display; h1 `clamp(1.9rem,5vw,2.5rem)`.
Rules: default theme light; dark only via `html[data-theme="dark"]` (persisted
`chilly-theme`), never `prefers-color-scheme` in plugin CSS; every component
consumes tokens, no hard-coded colour outside the token block; focus ring
3px `--info`, offset 2px, visible in both themes.

## 3. Universal chrome (one header/footer source, every page incl. checkout/dashboards)

### 3.1 Anatomy, left to right
Logo (contained, never cropped) · primary nav (desktop) · search entry ·
exactly one currency control · exactly one language control · exactly one
theme toggle · account/login · cart with count badge. Footer: one link set,
no duplicated account/menu sections. Bottom navigation at ≤1024 only (§3.2),
never overlapping content, chat, or form actions (page bottom padding ≥
bottom-nav height + safe-area).

### 3.2 Breakpoints (SPEC-039)
320, 360, 390, 412, 480, 560, 768, 1024, 1440. Logo 40px desktop / 32px at
≤480, max-width 196/150. **Intended chrome switch (architect 7861544878,
superseding the earlier ≤768 wording): primary nav hidden and bottom-nav
shown at ≤1024, including the 769–1024 tablet band** — the header cluster
(search, currency, language, theme, account, cart) plus primary nav does not
fit that band without crowding, and ≤1024 is the behaviour already in
`main`; theme-build must not ship a second switch at 768. Login label
hidden ≤412 (icon remains, 44px tap). Header height 60px at ≤768 (68px
above); content wrap 1280px at ≥1440 (1240px below) — see §2. At every width: single header,
single currency/language/theme control, no crop/overlap/horizontal overflow,
controls keep the same order and position across home, destination, product,
cart, checkout, login, and role dashboards.

### 3.3 States
Default, hover, focus-visible, active/current (`aria-current`), disabled,
cart badge 0 (badge hidden, cart still reachable), cart badge ≥1, logged-in
(initial avatar, local only — zero gravatar.com requests), logged-out,
menu/drawer open (focus trapped, Esc closes, returns focus to trigger).

### 3.4 Flags (Gemini 005)
Destination/plan flags render from local assets at fixed aspect, `alt` naming
the destination, no broken-image box if an asset is missing (neutral token
surface + destination initials), same size in light/dark and in cards, search
results, cart, and checkout summary.

### 3.5 Cart header (Gemini 006)
Cart is an overlay/drawer from the universal header, not a second header:
opening cart/checkout never adds, removes, or reorders header controls, the
cart count and header stay intact on refresh, and checkout shows the same
chrome as the store (no checkout-only hamburger or duplicate menu).

## 4. Checkout states (design contract; behaviour owned by plugin-build/payments)

Each state: one clear heading, what happened in plain language, amount and
currency exactly as server-computed, one primary next action, support route.
No state may imply provisioning before full payment (dry-run ON regardless).

| State | Design requirement |
|---|---|
| Empty cart | Honest empty state + browse action; never a 0.00 checkout (T-E2E-C04) |
| Price changed | Notice naming old vs new price; explicit re-confirm before pay |
| Incompatible device | Blocking notice before payment, compatibility help link |
| Crypto pending | Amount, address/QR placeholder, expiry countdown, "do not close" guidance, status refresh without reload |
| Underpaid | Remaining amount prominent; same invoice continues, no new order |
| Overpaid / late | "Under review" state; never auto-provision or auto-refund copy |
| Expired | Expired notice + restart action; paid-late path routes to review |
| Fully paid | Confirmation, next step (install eSIM), order reference; QR only when provisioning is authorised |
| Error / retry | Recoverable error keeps cart and entered data; no duplicate submit (button disables with progress state) |

Forms: labels stay with fields, fields stack full-width on mobile, inline
error next to the field plus summary, digital-goods fields only, currency
shown is settlement currency or labelled display-only, RTL mirrors via
logical properties (ar/ur at 390/1440, light/dark).

## 5. Usage and alerts

Usage card per eSIM: nickname, masked ICCID (never full ICCID/IMSI in UI
exports, logs, or Git), lifecycle state (not started / active / exhausted /
expired), data meter with used + remaining in the same unit, daily/FUP
behaviour stated honestly (fixed vs throttled-after-cap copy, throttle speed
when known), validity end date, stale-data label whenever data is older than
the cache window (≤15 min) — never a misleading 0% while data is unknown:
unknown renders as "usage unavailable, last updated …", not zero.
Meter thresholds: <80% success token, 80–94% warning, ≥95% brand red with
text label (never colour alone). Brand red `#E30613` on the dark surface is
3.30:1 (architect 7861544878) — acceptable for the meter fill / large UI
only; the accompanying text label stays ink/muted, and red is never body
text on dark.
Alerts (P0): 80% / 95% / 100% data, expiry 48h / 24h; one alert per
threshold; in-app banner + email from the orders role identity; top-up action
compatible with the same eSIM and reachable with no data left; 50% and 2h
alerts stay P1. Alert copy states remaining data/time and the top-up price
before any payment step.

## 6. Accessibility and quality bar

WCAG-minded: 4.5:1 body text contrast in both themes (muted on surface is the
pair to verify first; brand red on dark surface at 3.30:1 is meter-fill /
large-UI only, never body text — §5), 44px taps, visible focus, labels/roles on every
control, status changes announced (`aria-live` for cart count, checkout
payment status, usage refresh), motion respects reduced-motion, no
information by colour alone.

## 7. Validation matrix for qa-playwright (evidence before Done)

Amended after qa-playwright FAIL on head `97c4e6e` (issue #106 comment
7861510785): this section is now a state-by-state executable table. A row
whose fixture/mock does not yet exist is **BLOCKED, never skipped or passed**;
qa-playwright must not invent fixtures, routes, or payloads during a run.

### 7.1 Execution rules (apply to every row)

- Width codes: `FULL` = 320/360/390/412/480/560/768/1024/1440;
  `BND` = boundary pairs 412/413, 480/481, 768/769, 1024/1025, 1439/1440
  (login label, logo size, header height, primary-nav/bottom-nav switch,
  and wrap switch points in §2/§3.2); `CORE` = 390/1440.
  Every row runs light **and** dark (manual toggle; assert
  `html[data-theme]` and persisted `chilly-theme` after hard refresh) at the
  widths named in its row. Screenshot + defect list per page/width/theme for
  `FULL`/`BND`/RTL rows (SPEC-040); assertions run at every named width.
- Pages: `/`, `/destinations/`, a product page, `/cart/`, `/checkout/`,
  `/my-account/` (login), `/my-esims/` (usage), `/reseller/`,
  `/my-account/affiliate/`. Every page: exactly one header, one
  currency/language/theme control, logo `naturalWidth > 0`, no horizontal
  overflow/overlap/crop, console errors = 0, failed requests = 0 (documented
  exclusions only), gravatar.com requests = 0, every visible control
  exercised with an observable effect (SPEC-034), tap targets ≥ 44px.
- Staging `test.blackbyte.net` only; live parked; provisioning dry-run ON;
  no real payment, order fulfilment, eSIM provisioning, or email send in any
  row — payment/supplier/mail responses come from the fixture mocks in §7.2.
- Evidence per row: fixture id, route, width, theme, screenshot (where
  required), assertion result, console/network log. Test IDs from SPEC-008:
  T-E2E-1, T-E2E-C04/C04b, T-INT-C04b, T-E2E-C05b, T-INT-C05b/c/d,
  T-E2E-C08b, T-INT-C08b, T-API-C08b, T-INT-C09, T-API-C09.

### 7.2 Fixture / mock / auth contract (owner: plugin-build; validator: qa-playwright)

Fixtures live at `tests/e2e/fixtures/issue106/<fixture-id>.json` (to be
created by the consumer lane; until a fixture exists its rows are BLOCKED).
Each fixture declares: `id`, `role`, `route`, `seed` (cart/order/eSIM/usage
state to create on staging), `mocks[]` (`method`, `route` — the real
implemented endpoint pattern, confirmed by architect/plugin-build, never
invented by QA — `status`, `body`, optional `sequence[]` for status
transitions), and `reset`. Playwright applies mocks by network interception
before navigation; the seed/reset step is idempotent, staging-host-guarded
(refuses any non-staging host), asserts dry-run is ON, and deletes/restores
every order, eSIM, alert, wallet and affiliate balance it touched, so rows
are order-independent and re-runnable. Fresh browser context per row;
`localStorage` cleared except where a row asserts persistence.

Auth fixtures (staging-only test accounts; credentials from CI secrets/env,
never Git/chat/logs; `storageState` generated per run, never committed):
`auth-guest` (no session), `auth-customer`, `auth-reseller`,
`auth-affiliate`. Each authenticated fixture lands on its frontend
dashboard, never wp-admin, and sees only its own data (cross-role access
denied — T-SEC-C08 pattern).

### 7.3 Chrome, flags, drawer, i18n, motion, contrast

| Row | Fixture / mock | Assertion | Widths × themes |
|---|---|---|---|
| Chrome anatomy/order | `auth-guest`, then each auth fixture | §3.1 order identical on every §7.1 page; one header/control set; footer single link set; bottom-nav ≤1024 only (incl. 769–1024 tablet), never covering content/actions | FULL + BND, L/D |
| Boundary switches | `auth-guest` | ≤412 login label hidden, icon + 44px tap remain, label back at 413; logo 32px ≤480, 40px at 481; header height 60px at 768, 68px at 769; primary nav hidden + bottom-nav at 1024, nav back + no bottom-nav at 1025 (no second switch at 768); wrap 1240px at 1439, 1280px at 1440 | BND, L/D |
| Cart badge | `cart-empty` (0 items), `cart-one`, `cart-many` (≥10) | Badge hidden at 0 with cart still reachable; exact count at 1 and ≥10; count survives hard refresh (Gemini 006) | CORE + 320, L/D |
| Logged in / out | `auth-guest` vs `auth-customer` | Logged-out: login affordance; logged-in: local initial avatar, zero gravatar.com requests; logout returns to logged-out chrome | CORE, L/D |
| Cart drawer | `cart-one` | Opens as overlay from universal header (no second header/reorder); focus moves in and is trapped (Tab/Shift+Tab cycle), `aria-expanded` toggles, Esc closes and focus returns to cart trigger; same for menu drawer ≤1024 | 390/768/1440, L/D |
| Flags present (Gemini 005) | `flags-present` (destination with local flag asset) | Flag renders at fixed aspect, `alt` names destination, identical size in card/search/cart/checkout summary, both themes | CORE, L/D |
| Missing-flag fallback | `flags-missing` (mock: flag asset request → 404) | No broken-image box; neutral token surface + destination initials; layout size unchanged | CORE, L/D |
| Currency switch | `cart-one` | Pick a second enabled currency in the single control: every price/total reformats and recomputes (or is labelled display-only per §4), settlement currency unchanged, choice persists after hard refresh, still exactly one control | CORE, L/D |
| Language switch | `auth-guest` | Switch to another enabled language: `html[lang]` updates, chrome labels change, no overflow, choice persists after hard refresh | CORE, L/D |
| RTL | `auth-customer`, language ar then ur | `dir=rtl`, header/drawer/forms mirror via logical properties, currency/amounts remain readable and correctly ordered, no overflow/overlap on home, checkout, usage | 390/1440, L/D, ar + ur |
| Reduced motion | `cart-one`, `prefers-reduced-motion: reduce` emulated | Drawer/theme/status transitions are instant or absent; no information lost; control still fully operable | 390/1440, L/D |
| Aria-live | `cart-empty`→add item; `co-crypto-pending` mock sequence pending→underpaid; `usage-active` refresh | Cart count, checkout payment status, and usage refresh are announced via `aria-live` regions without focus theft | 390, L/D |
| Measured contrast | Token pairs from `issue-106-tokens.json`, computed from rendered computed styles | Body-text pairs ≥ 4.5:1 both themes: ink/bg, ink/surface, muted/bg, muted/surface, white/brand, success/surface, warning/surface, info/surface. Large-text/UI pairs ≥ 3:1: brand/surface (dark expected ≈3.30:1, meter-fill/large-UI only — assert no red body text on dark), focus-ring info/bg and info/surface. Report measured ratio per pair/theme; any pair below threshold fails the row | 390/1440, L/D |

### 7.4 Checkout states (§4) — route `/checkout/` unless stated

| Row | Fixture / mock | Assertion | Widths × themes |
|---|---|---|---|
| Happy path + persistence | `cart-one` (`auth-customer`) | Item, quantity, total exact; hard refresh ×10 persists, never empty 0.00 (T-E2E-C04) | CORE, L/D |
| Empty cart | `cart-empty` | Honest empty state + browse action (or documented redirect to `/cart/` empty state); never a 0.00 checkout | CORE, L/D |
| Price changed | `co-price-changed` (seed cart at price A; mock catalogue/cart revalidation returns price B) | Notice names old vs new price; payment blocked until explicit re-confirm; total after re-confirm = B | CORE, L/D |
| Incompatible device | `co-incompatible` (seed device check = incompatible/carrier-locked) | Blocking notice before payment, compatibility help link, no pay action enabled (T-E2E-C04b) | CORE, L/D |
| Crypto pending | `co-crypto-pending` (mock payment status = pending, fixed amount/address/countdown) | Amount + address/QR placeholder + expiry countdown + "do not close"; status refreshes without reload; no provisioning copy | CORE, L/D |
| Underpaid | `co-underpaid` (mock status = underpaid, paid < due) | Remaining amount prominent and exact; same invoice continues, no new order created | CORE, L/D |
| Overpaid | `co-overpaid` (mock status = overpaid) | "Under review" state; no auto-provision, no auto-refund copy, support route shown | CORE, L/D |
| Late payment | `co-late` (mock status = paid after expiry) | Routes to review exactly like overpaid; never auto-provisioned | CORE, L/D |
| Expired | `co-expired` (mock status = expired, countdown 0) | Expired notice + restart action; restart creates a fresh invoice, old one not payable | CORE, L/D |
| Fully paid | `co-fully-paid` (mock status = fully paid, dry-run ON) | Confirmation + install next step + order reference; QR shown only if provisioning authorised — under dry-run, explicit dry-run/no-QR state, no provisioning claim | CORE, L/D |
| Error / retry | `co-error` (mock submit/status → 500 once, then success) | Recoverable error keeps cart + entered data; submit disables with progress (no duplicate submit/order on double-click); retry succeeds | CORE, L/D |
| Form errors | `cart-one`, submit with invalid/missing digital-goods fields | Inline error beside each field + error summary, labels stay attached, fields stack full-width on mobile, focus moves to summary/first error | 320/390/1440, L/D |

### 7.5 Usage and alerts (§5) — route `/my-esims/`, fixture `auth-customer`

Usage fixtures seed one eSIM (masked ICCID only) and mock the supplier usage
response; `usage-pct-<n>` parametrises used/total. Alert email is captured
by a mail stub mock — asserted queued from the orders role identity, never
actually sent.

| Row | Fixture / mock | Assertion | Widths × themes |
|---|---|---|---|
| Lifecycle: not started | `usage-not-started` | State label, full data remaining, validity not yet counting (or stated start rule), no alert banner | CORE, L/D |
| Lifecycle: active, ok | `usage-pct-50` | Meter success token + text label, used + remaining same unit, validity end date, last-updated time | FULL, L/D |
| Threshold boundaries | `usage-pct-79/80/94/95/99/100` | <80 success, 80–94 warning, ≥95 brand red, always with text label (never colour alone); exact boundary values land in the §5 band | 390, L/D |
| Lifecycle: exhausted | `usage-pct-100` | Exhausted state, 0 remaining stated honestly, top-up action present and reachable with no data left | CORE, L/D |
| Lifecycle: expired | `usage-expired` | Expired state + end date, meter/alerts not presented as live, renew/top-up route per compatibility | CORE, L/D |
| Unknown usage | `usage-unknown` (mock supplier response = error/null) | "Usage unavailable, last updated …"; never 0%, never an empty meter implying full data | CORE, L/D |
| Stale usage | `usage-stale` (mock timestamp > 15 min old) | Stale-data label with last-updated time; values marked stale, refresh action offered; fresh fixture (≤15 min) shows no stale label | CORE, L/D |
| FUP vs fixed copy | `usage-fup` (throttled-after-cap, known throttle speed), `usage-fixed` | FUP copy states cap + throttle speed honestly; fixed copy states hard stop; neither uses unqualified "unlimited" | 390, L/D |
| Data alerts 80/95/100 | `usage-pct-80/95/100` + mail stub | Exactly one in-app banner + one queued email per threshold (dedupe across refresh/re-poll), copy states remaining data + top-up price before any payment step | CORE, L/D |
| Expiry alerts 48h/24h | `usage-expiry-48h`, `usage-expiry-24h` + mail stub | One banner + one queued email per threshold, copy states remaining time + top-up price; no alert outside the windows | 390, L/D |
| Top-up with no data | `usage-pct-100` → top-up action | Top-up flow reachable and compatible with the same eSIM (same masked ICCID), price shown before payment, dry-run respected | CORE, L/D |
| Masking / privacy | Any usage fixture | Masked ICCID only in UI, screenshots, logs; no full ICCID/IMSI anywhere in evidence | 390, L/D |
| Role dashboards | `auth-customer`, `auth-reseller`, `auth-affiliate` | Each lands on its own frontend dashboard (never wp-admin) with universal chrome; cross-role route access denied; reseller/affiliate see only own scope | CORE, L/D |

### 7.6 Tracked implementation gaps in current `main` (architect 7861544878)

These are theme-build gaps against the rules above, not token errors; the
design does not claim current compliance, and the rows below are expected
to FAIL until theme-build closes them:

| Row | Fixture / mock | Assertion | Widths × themes |
|---|---|---|---|
| Hard-coded colour audit | Static scan of theme/plugin CSS | Zero hard-coded hex outside the token block (current `main`: 27 occurrences — tracked, must reach 0) | n/a (static) |
| Header tap targets | `auth-guest` | Every header icon button ≥ 44×44px (current `main`: 38px, 34px at 320 — tracked, must reach 44px incl. at 320) | 320/390/1440, L/D |

### 7.7 Acceptance gap (unchanged, not closed by this matrix)

Issue #106 also asks for Figma/Stitch screens; none exists (Stitch blocked
pending Sohail authorisation, no Figma file assigned — see scope note).
Passing §7.3–7.6 validates the specification, not that acceptance item:
calling #106 Done still needs Sohail to unblock Stitch/assign Figma or
explicitly waive the screens. The architect PASS (7861544878) does not waive it.

## 8. Handoff

- `qa-playwright`: re-validate the amended §7 matrix on the new head
  (FAIL 7861510785 fix); BLOCKED rows name the missing fixture, not a pass.
- `architect`: sign-off that tokens/chrome contract fit the premium theme +
  `chilly-ui` layering and that no production code is implied by this PR.
- `theme-build` / `plugin-build`: consumers after both verdicts; single owner
  per file, branch `agent/<slug>/…`, no live changes, dry-run stays ON.

Agent: ui-ux-design
