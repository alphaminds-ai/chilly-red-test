# SPEC-010: Supplier rate sheet + Quadcell/Multibyte mapping (ALP-9)
Status: Draft-blocked-on-supplier-input | Owner: `supplier-api` (+`product` scope) | Date: 2026-12-17
Repo: chilly-red-test / test.blackbyte.net only. Live chilly.red parked. Dry-run ON.
Linear: ALP-9. Extends SPEC-002, US-S01/S03/S04 (SPEC-004).

## Problem / user story
As supplier-ops, I want a validated rate/mapping intake so Quadcell package
codes and (when it arrives) the Multibyte rate sheet can be mapped to Woo
products without inventing prices, publishing replicas, or placing orders.

## Known state (2026-12-17, do not invent past this)
- Multibyte: rate sheet / commercial proposal / apiToken / Rate Plan ID /
  production endpoint NOT received (pending supplier, see MEMORY). No rates,
  codes, margins or dates are recorded here until Sohail supplies the sheet.
- Quadcell: API key saved by Sohail in plugin settings (never Git/chat);
  read-only test returned test packages/area groups. Actual package codes +
  wholesale prices are NOT in Git and must be exported read-only by Sohail /
  super-admin from the supplier plugin, then pasted into the intake template
  below (codes/prices only, no key). Until then every price field stays blank.
- eSIMAccess: live catalog already mapped (2x wholesale rule, SPEC-004
  US-AD03); out of scope here except as fallback-mapping reference.
- Replica drafts (Quadcell/Multibyte fixed-data): draft + hidden + blank
  price until mapping/rates verified AND Sohail approves publish (US-S03).

## Scope / Non-goals
In: intake schema + template (`tests/api/rate-mapping-template.json`),
validation rules/tests, mapping lifecycle, dashboard values to report.
Out: inventing/publishing prices, importing Quadcell catalog, any supplier
write/order/top-up, contacting suppliers (no outward email), live changes.

## Data / mapping schema (one row per supplier package)
Required: `supplier` (quadcell|multibyte), `supplier_package_code`,
`destination_iso2_or_region`, `data_gb_or_unlimited_fup` (state FUP speed if
throttled; never bare "unlimited"), `validity_days`, `wholesale_price`,
`wholesale_currency`, `source` (rate-sheet date/version or read-only export
date), `woo_product_id_or_sku` (blank until mapped), `status`.
Optional: `network`, `hotspot_allowed`, `topup_compatible_codes`, `notes`.
Derived (never hand-typed): retail = wholesale x margin_rule (rule set by
Sohail per supplier; eSIMAccess precedent 2x is NOT assumed for others).

## Lifecycle / gates
`intake-blank -> mapped-draft (hidden, price blank in public) ->
priced-draft (wholesale+currency+source present, retail derived) ->
sohail-approved -> publishable`. Any missing required field, duplicate
(supplier,code), unknown currency, wholesale<=0, or FUP-unlimited without
throttle speed = stays draft/hidden, excluded from search/sitemap/feed/
partner feed (T-INT-S03). Fallback mapping (primary+fallback supplier per
product) only when both rows are priced-draft or better.

## Roles / security
Supplier settings/routes super-admin only; resellers/customers never see
wholesale, margin, codes-as-credentials, ICCID/IMSI, or keys. No secrets in
intake files. Writes/provisioning dry-run blocked + confirmation+idempotency
(SPEC-002 AC2). Balance unknown for Quadcell/Multibyte = "unknown", never
invented (US-S01 AC2).

## Acceptance criteria
- AC1 Given Multibyte sheet not received, When intake is checked, Then all
  Multibyte rows are blank/template-only and status=blocked-pending-supplier,
  zero invented rates. (Test: T-API-S05)
- AC2 Given a Quadcell export row missing code/price/currency/source, When
  validated, Then it fails closed to draft/hidden/blank public price. (T-API-S06)
- AC3 Given duplicate (supplier,code) or wholesale<=0 or throttled-unlimited
  without FUP speed, When validated, Then rejected with reason. (T-API-S07)
- AC4 Given replica draft, When public search/sitemap/feed is checked, Then
  zero replica mentions; publish requires Sohail approval. (T-INT-S03)
- AC5 Given dry-run ON, When mapping work runs, Then no supplier write/order
  is submitted and balances are unchanged. (T-API-4)

## Test plan
`tests/api/test_supplier_rate_mapping.py` (mock/template only, in
tests/run.py) + existing fixtures. Playwright replica-leakage check is
qa-playwright's T-E2E-S03 on staging after any import (not this change).

## Dashboard values Sohail/supplier must supply (blockers)
1. Multibyte: rate sheet (destinations, data/FUP, validity, wholesale,
   currency), apiToken (into plugin settings/Secret Manager by Sohail only),
   Rate Plan ID, production endpoint, provider id.
2. Quadcell: read-only export of package codes + wholesale prices/currency
   (or confirm test packages only), area-group mapping, top-up compatibility.
3. Sohail: margin rule per supplier, publish approval per batch.

## Rollback
Template/spec only; delete files or keep rows draft/hidden. No DB/product
change in this change, nothing to roll back on staging.

Agent: supplier-api
