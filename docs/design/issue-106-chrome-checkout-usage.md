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
Shape/space: radius 10 / 22 / 26 / pill 999; header 68px, bottom-nav 68px,
minimum tap target 44px, content wrap 1240px, gutter `clamp(16px,4vw,32px)`.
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
no duplicated account/menu sections. Bottom navigation on small screens only,
never overlapping content, chat, or form actions (page bottom padding ≥
bottom-nav height + safe-area).

### 3.2 Breakpoints (SPEC-039)
320, 360, 390, 412, 480, 560, 768, 1024, 1440. Logo 40px desktop / 32px at
≤480, max-width 196/150. Primary nav hidden ≤768 (bottom-nav instead); login
label hidden ≤412 (icon remains, 44px tap). At every width: single header,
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
text label (never colour alone).
Alerts (P0): 80% / 95% / 100% data, expiry 48h / 24h; one alert per
threshold; in-app banner + email from the orders role identity; top-up action
compatible with the same eSIM and reachable with no data left; 50% and 2h
alerts stay P1. Alert copy states remaining data/time and the top-up price
before any payment step.

## 6. Accessibility and quality bar

WCAG-minded: 4.5:1 body text contrast in both themes (muted on surface is the
pair to verify first), 44px taps, visible focus, labels/roles on every
control, status changes announced (`aria-live` for cart count, checkout
payment status, usage refresh), motion respects reduced-motion, no
information by colour alone.

## 7. Validation matrix for qa-playwright (evidence before Done)

Widths 320/360/390/412/768/1024/1440 × light/dark (manual toggle, assert
`html[data-theme]`), hard refresh, pages: home, destination, product, cart,
checkout (each §4 state reachable with mocks/dry-run), login, customer /
reseller / affiliate dashboards. Checks: T-E2E-1 (overflow/console/failed/
gravatar = 0, one header, logo naturalWidth > 0), Gemini 005 flags, Gemini
006 cart header, every visible control exercised (no dummy/no-effect,
SPEC-034), screenshot defect list per page/viewport/theme (SPEC-040).
Test IDs from SPEC-008: T-E2E-C04/C04b, T-INT-C04b, T-E2E-C05b, T-INT-C05b/c/d,
T-E2E-C08b, T-INT-C08b, T-API-C08b, T-INT-C09, T-API-C09.

## 8. Handoff

- `qa-playwright`: verdict on whether §7 is executable as written and any
  missing state/viewport.
- `architect`: sign-off that tokens/chrome contract fit the premium theme +
  `chilly-ui` layering and that no production code is implied by this PR.
- `theme-build` / `plugin-build`: consumers after both verdicts; single owner
  per file, branch `agent/<slug>/…`, no live changes, dry-run stays ON.

Agent: ui-ux-design
