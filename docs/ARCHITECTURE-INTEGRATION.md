# Architecture & Integration — Chilly Software Factory
Owner: `architect` (SPEC-018, 2026-12-17). Live chilly.red parked/deprecated, staging test.blackbyte.net only, dry-run ON.

## Why this agent exists
Feature agents build parts; architect owns how parts wire together: theme <-> plugins <-> WooCommerce <-> supplier APIs (eSIMAccess/Quadcell/Multibyte) <-> payments (NOWPayments) <-> mail identity <-> analytics <-> dashboard/Linear/Notion/GitHub. Without this, integration defects escape between lanes (e.g. dark/light attribute mismatch SPEC-012, checkout AJAX wipe SPEC-009).

## Assembly line with architect gates
Plan (product + Coordinator/Architect, Sohail approval; SPEC-060) -> Architecture note (architect: contracts/data-flow/auth/idempotency/failure/rollback/observability) -> Spec+Failing test (tdd-sdd + lane) -> Build (lane owner) -> PR (architect wiring review + pentest if sensitive) -> GitHub CI -> QA gate (qa-playwright) -> CD staging (cicd-devsecops) -> Integration validation (architect sign-off + QA evidence) -> Report (notion-linear, dashboard) -> Defect loop (defect-hunter) -> Done/coins only validated.

## Where story changes are documented
- Git source of truth: `docs/PRODUCT-STORY-BACKLOG.md` (ideas/decisions), `specs/004-user-stories.md` (approved stories US-*), `specs/017-product-story-gemini-loop.md` (historical loop, retired/superseded SPEC-060), `specs/018-architect-integration-ownership.md` (ownership), this file (integration design).
- Linear: status/owner/severity per approved story (ALP-33, ALP-34; loop ALP-32; architect ALP-36).
- Notion: mirror/comment on progress page same cycle (not source of truth).
- Dashboard: Software Factories agent activity/status/rewards/stage.
- GitHub: branch/PR/commit trailer Agent: <slug>, CI evidence.

## Batch 1 integration notes
### US-C12 Offline install pack (ALP-33, approved)
Implement plugin-build; test qa-playwright + pentest-security; integration architect.
Wiring: My eSIMs (ownership-checked) -> install pack generator -> device-local storage (expiry, no shared cache, no QR in logs/analytics) -> offline viewer. Failure: expired/revoked pack shows honest re-login state. Rollback: feature-flag/shortcode removal, cached packs expire.
### US-C13 Scheduled activation (ALP-34, research-only)
Research supplier-api + product; integration architect capability matrix per supplier (delayed activation supported? validity start trigger? top-up interaction?). No UI/build until capability confirmed + Sohail build approval. If unsupported: option hidden, never promised.
### Deferred/rejected
03 gift, 04 credit wallet, 05 pool deferred; 06 dynamic pricing rejected. No implementation/test/integration work; recorded backlog, not re-pitched 30 days.

## Architect checklist per story (before build / before Done)
Before build: components, interface contracts, data flow, auth/ownership, idempotency, error states, rollback, observability, test IDs, lane owners.
Before Done: PR wiring reviewed, CI green, QA evidence, staging smoke, integration sign-off recorded in Linear, Notion/dashboard updated.
