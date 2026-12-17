# Chilly Premium (block theme) — local build, not deployed

Presentation only. Catalogue/pricing/provisioning/dashboards live in
WooCommerce + the Chilly Premium UI companion plugin. Light is the default;
dark persists via `localStorage["chilly-theme"]` + `html[data-theme]`.

## Companion contract (shortcodes the templates call)
`[chilly_premium_hero_search]` `[chilly_premium_destinations]`
`[chilly_premium_featured_plans]` `[chilly_premium_destination_plans]`
`[chilly_premium_product_purchase]` `[chilly_premium_trust_badges]`
`[chilly_premium_my_esims]` `[chilly_premium_support_faq]`
`[chilly_premium_guides]` `[chilly_premium_currency]`
`[chilly_premium_chatbot]`

If the companion is inactive, `functions.php` registers quiet fallbacks
late on `init` (Woo product search, live product categories, store
currency, empty otherwise) so no raw shortcode text ever renders and the
surrounding Woo blocks still carry the page.

Card hooks the theme JS/CSS expect from companion markup:
`data-chilly-filter-item` + `data-search` (destination filter),
`data-plan-type="fixed|unlimited|regional"` (plan tabs),
`.chilly-plan-card` / `.chilly-dest-card` (uniform cards).
Events: `chilly:theme-change`, `chilly:plan-filter`,
`chilly:chatbot-toggle`, `chilly:currency-open`, `chilly:language-open`.
Admin colour scheme: companion registers via
`chilly_premium_register_admin_color_scheme()` or the
`chilly_premium_admin_color_scheme` action (theme registers nothing).

## Standing UI rules baked in
One universal header/footer on every template; logo left (identical
light/dark SVG swap, fixed height + intrinsic ratio, never squeezed);
currency pill / theme toggle / real US flag / cart / login right;
**no hamburger anywhere** — bottom-nav "More" (Home/eSIM/Login/More,
≤1024px) is the only menu toggle; checkout header is logo-only
(`body.woocommerce-checkout`); footer has no menu columns, only brand +
role emails (support@/partners@chilly.red), muted SEO chip groups
(Deals/Regional/Plans by IP/Budget) and legal links; hero search keeps
its outer white bar in both themes; empty cart shows no sticky/footer bar.

## Before deploy (gaps)
- Verify page slugs exist: /destinations/ /guides/ /support/
  /compatibility/ /partners/ /affiliates/ + every footer SEO chip slug +
  /privacy-policy/ /terms/ /refund-policy/ /cookie-policy/.
- Assign Primary/Footer menus or keep fallbacks; set Woo cart/checkout/
  my-account pages so `page-cart/checkout/my-account` templates bind.
- PHP was not available in the build environment: run `php -l` on
  functions.php + patterns/*.php on staging, then Playwright QA all
  pages at 320/360/390/412/768/1024/1440, light + dark, before any
  "done" claim. Local static-harness check (theme CSS/JS only) showed
  no page-level horizontal overflow at those widths in either theme.
