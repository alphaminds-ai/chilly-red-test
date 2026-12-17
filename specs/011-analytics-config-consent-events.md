# SPEC-011: Analytics config, consent + events (ALP-10)
Status: Draft-disabled-awaiting-IDs | Owner: `analytics` (+`product` KPIs) | Date: 2026-12-17
Repo: chilly-red-test / test.blackbyte.net only. Live chilly.red parked. Dry-run ON.
Linear: ALP-10. Related: US-AD01 (honest zeros), SPEC-008 analytics row.

## Problem / user story
As admin, I want GA4/GTM/Meta Pixel/Search Console ready to switch on the
moment Sohail supplies IDs, with consent gating and a fixed event taxonomy,
so no tag fires (and no data is fabricated) before then.

## Known state (2026-12-17)
Analytics/feed plugin live but disabled/paused awaiting GA4/GTM/Pixel/Search
Console IDs (none supplied). DEMO dashboard charts in chilly-premium-ui are
labelled DEMO and are not analytics data (US-AD01: honest zeros).

## Scope / Non-goals
In: config template (`tests/analytics/fixtures/analytics-config-template.json`),
consent rules, event taxonomy, KPI definitions, validation tests, dashboard
values Sohail must supply. Out: creating Google/Meta accounts, inventing IDs,
enabling any tag, paid ads, sending data anywhere, live changes. Plugin-build
implements the loader from this spec after IDs arrive (cross-lane handoff).

## Config (all blank + disabled until Sohail supplies; IDs in WP settings
## by Sohail/super-admin, never committed as live values in Git)
`enabled:false`, `ga4_measurement_id:""` (G-...), `gtm_container_id:""`
(GTM-...), `meta_pixel_id:""` (numeric), `search_console_verification:""`
(meta token or DNS TXT - DNS preferred, via Cloudflare MCP by owner),
`consent_mode:"required"`, `environment:"staging"` (staging must use a
separate GA4 property/stream or stay disabled so test traffic never pollutes
production data), `debug_mode:false` (staging only, never with real PII).

## Consent rules (fail-closed)
- No GA4/GTM/Pixel network call before explicit consent (banner accept);
  reject/undecided = zero tags, zero cookies set by analytics.
- Consent state stored first-party, versioned (`consent_version`), revocable
  from footer/privacy page; withdrawal stops further events immediately.
- Google Consent Mode v2 defaults denied (ad_storage, ad_user_data,
  ad_personalization, analytics_storage) until accept; Pixel only after
  marketing consent. Search Console verification is not tracking, no consent
  needed, but token value is not a secret to publish beyond the meta tag.
- Never send: email, name, phone, full ICCID/IMSI, order crypto TxID, IP in
  event params, supplier wholesale/margin. User-id only as salted hash if
  Sohail later approves; default off.

## Event taxonomy (dataLayer names; GA4 ecommerce where standard)
page_view, view_item_list (destination), view_item, search (destination
term, no PII), add_to_cart, begin_checkout, add_payment_info (method type
only: crypto/card, never wallet address), purchase (only on confirmed-paid
order, value+currency+items sku/qty/price; NEVER on dry-run/pending/crypto-
unconfirmed), refund, login (method=email_code), sign_up, esim_activated
(supplier name only), usage_threshold (80/95/100, no ICCID), topup_click,
support_chat_open. Each event: consent check first, dedupe purchase by
order id, currency = settlement currency labelled vs display currency.

## KPIs (definitions only; dashboard shows honest zeros until real data)
Sessions, destination search->view rate, add-to-cart rate, checkout
completion, paid orders, revenue/margin (admin only), provisioning lag,
dry-run blocked writes, supplier runway (unknown where no balance API),
refund rate. Threshold alerts per US-AD01 AC2 (margin<15%, lag>60s,
runway<3d) - spec only here.

## Acceptance criteria
- AC1 Given any ID blank or enabled=false, When page loads, Then zero
  analytics network calls/cookies. (Test: T-ANA-1)
- AC2 Given consent undecided/rejected/withdrawn, When events would fire,
  Then none are sent and Consent Mode stays denied. (T-ANA-2)
- AC3 Given malformed ID (GA4 not G-*, GTM not GTM-*, Pixel non-numeric),
  When config saved/validated, Then rejected, stays disabled. (T-ANA-3)
- AC4 Given dry-run/pending/unconfirmed payment, When checkout completes
  in UI, Then no purchase event. (T-ANA-4)
- AC5 Given any event payload, When inspected, Then no PII/ICCID/IMSI/
  TxID/wholesale fields present. (T-ANA-5)
- AC6 Given staging, When IDs are later added, Then staging property/debug
  only, production data unpolluted. (T-ANA-6, manual/QA after IDs)

## Test plan
`tests/analytics/test_analytics_config.py` validates template + rules
(mock only, in tests/run.py). Playwright network/consent QA (qa-playwright)
after plugin-build wires loader + Sohail supplies IDs; Tag Assistant /
GA4 DebugView verification then, not before.

## Dashboard values Sohail must supply (blockers)
1. GA4 Measurement ID (G-...) + confirm separate staging stream/property.
2. GTM Container ID (GTM-...) - or confirm GA4-direct, no GTM.
3. Meta Pixel ID (numeric) - or confirm no Pixel.
4. Search Console: property (domain vs URL-prefix) + verification method
   (DNS TXT via Cloudflare preferred) and who owns the Google account.
5. Consent banner copy/legal approval (legal-compliance) + cookie policy URL.

## Rollback
Spec/template only, analytics stays disabled; removing files changes no
runtime behaviour. Kill-switch after enablement: enabled=false.

Agent: analytics
