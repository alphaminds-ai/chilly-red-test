# SPEC-047 US-001 search destination + compare plans (ALP-60 slice)

Owner data-engineering; validators qa-playwright + pentest-security +
defect-hunter; architect sign-off before Done. Staging
test.blackbyte.net + alphaminds-ai/chilly-red-test only, live parked,
dry-run ON, no spend/secrets/orders. 1-page slice, diff-only.

## Gap verified on staging 2026-12-18
- Search contract /destinations/?cpui_q= works (exact/alias redirects,
  ambiguous filters client-side), but legacy ?s=<term> on a page path
  (/all-destinations/?s=United, /destinations/?s=United) returns 404:
  WordPress pagename+s is not is_search(), so no guard fires.
- Destination page shows plan cards + prose glance, but no side-by-side
  comparison by data, validity, network, IP country, hotspot, price.

## Acceptance (Given/When/Then) -> test IDs
- T-US001-SEARCH: Given ?s=<term> on any front-end page path, When the
  term is an exact destination/alias with published plans, Then 302 to
  that destination; ambiguous/unknown, Then 302 to
  /destinations/?cpui_q=<term> (query preserved, honest no-match grid).
- T-US001-COMPARE: Given a destination with published WooCommerce
  products, When its plans surface renders, Then a compare table lists
  every published plan (live from products/categories, nothing
  hardcoded; create/delete propagates) with type (fixed / daily
  unlimited / not stated), data, validity, network, IP country,
  hotspot and price/currency, sorted by price ascending.
- T-US001-HONEST: Given a missing fact, Then the cell says "Not stated"
  — never a fabricated plan, price, network, IP or hotspot claim.
  Daily-unlimited rows carry daily allowance + fair-use speed or
  "not stated" (US-002 terms, ALP-58).
- T-US001-QA: Playwright CLI 390/1440 light/dark on destination +
  search journeys: table visible, no horizontal overflow, console 0.
  CI green; evidence linked in ALP-60; In Review only, never Done.

## Guardrails
Native WooCommerce products/categories first; one feature in
chilly-premium-ui; read-only search (no nonce, sanitized); escaped
output; Quadcell/Multibyte never sold until price/QR/ownership
confirmed; no hardcoded products/prices/destinations.
