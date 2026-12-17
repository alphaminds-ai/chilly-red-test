# Product Story Backlog — awaiting Sohail approval (SPEC-017)
Source: product + gemini advisory (gemini-3-flash-preview, 2026-12-17), coordinator-validated. Live parked, dry-run ON. No story below is approved or built.

## Batch 2026-12-17 (6 ideas, first batch)
### IDEA-20261217-01 Offline-first install pack [Recommend: APPROVE spec/build staging]
Persona: traveler. As a customer, I want my QR + install steps saved for offline viewing, so that I can install without data/Wi-Fi.
- AC: Given I opened My eSIMs online, When I go offline, Then install steps + QR remain viewable on my device only. (Test: T-E2E-IDEA01)
- Effort S-M, risk: QR caching security — device-local, expiry, ownership, no shared cache; pentest review required. Owner: plugin-build + pentest-security.

### IDEA-20261217-02 Scheduled activation date [Recommend: APPROVE research/spec only]
Persona: traveler. As a customer, I want to choose activation start date, so that validity is not wasted in transit.
- AC: Given supplier supports delayed activation, When I pick a future date, Then validity starts then; if unsupported, option hidden honestly. (Test: T-API-IDEA02)
- Effort M, dependency: supplier-api must confirm eSIMAccess/Quadcell/Multibyte capability first — not assumed. Owner: supplier-api + product.

### IDEA-20261217-03 Gift an eSIM [Recommend: DEFER]
Persona: traveler. As a customer, I want to buy and send a plan claim link to a friend, so that group travel is easy.
- AC: Given paid gift, When recipient claims once before expiry, Then eSIM belongs to recipient; sender cannot reuse. (Test: T-INT-IDEA03)
- Effort M, risk fraud/chargeback/claim-link abuse. After core checkout/usage validated.

### IDEA-20261217-04 Chilly credit wallet for refunds [Recommend: DEFER — legal/finance]
Persona: support/customer. As a customer, I want refund as store credit option, so that I can rebuy instantly.
- AC: Given approved refund, When I choose credit, Then balance applies at checkout once, ledger auditable. (Test: T-INT-IDEA04)
- Effort M, dependency legal-compliance + payments (stored value, expiry, refund rights — credit must never replace refund right without consent).

### IDEA-20261217-05 Shared family/team data pool [Recommend: DEFER — supplier]
Persona: family/reseller. As a group buyer, I want one pool shared across eSIMs, so that data is not stranded per device.
- AC: Given supplier pool support, When members consume, Then shared cap hard-stops all. (Test: T-API-IDEA05)
- Effort L, dependency Multibyte pool answer pending; do not promise.

### IDEA-20261217-06 Dynamic price elasticity engine [Recommend: REJECT for now]
Persona: admin. As admin, I want auto margin adjustment on supplier cost change.
- AC: Given cost change, When engine runs, Then prices update within floor rules. (Test: T-INT-IDEA06)
- Effort L, risk margin/pricing errors at catalog scale; manual 2x rule + rate-sheet intake (ALP-9) first. Revisit after supplier rates stable.

## Decision log
- Awaiting Sohail: approve 01, approve 02 research-only, defer 03/04/05, reject 06 — or pick numbers.
