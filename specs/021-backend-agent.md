# SPEC-021 Backend Agent
Status: Implemented 2026-12-17 (test only, live chilly.red parked/deprecated, dry-run ON) | Owner: backend | Coordinator: coordinator | Tracker: notion-linear

Sohail 2026-12-17: "Backend agent"
Gap: plugin-build owned all plugin code including server-side logic; nobody specialised in backend APIs/business logic/jobs/webhooks, so backend controls (authz, validation, idempotency, rate limits, error contracts) risked inconsistent implementation. Adding backend: 28 active (SPEC-020) -> 29 active. Aliases unchanged.

## Decision / boundaries (no conflict)
| Agent | Owns | Does NOT own |
|---|---|---|
| `backend` | Server-side application logic: WP/Woo REST + AJAX + MCP ability handlers, business rules, order/provisioning orchestration logic, webhooks/IPN receivers, cron/queue jobs, caching, backend error/idempotency/rate-limit controls, backend unit/integration tests | Theme/UI (theme-build/ui-ux-design), plugin shell/admin screens/packaging (plugin-build), schema/migrations/indexes (database-admin), supplier contract specs/mocks (supplier-api), architecture contracts (architect), hosting (wordpress-platform) |
| `plugin-build` (existing) | Plugin structure, settings/admin UI, frontend integration, packaging/versioning | Backend business-logic modules assigned to backend (single owner per file, Coordinator assigns exact files per issue) |
| `architect` | Contracts, integration design/gate/sign-off | Backend implementation |
| `database-admin` | Schema/migrations/query/data integrity | Application logic |
| `qa-playwright`/`pentest-security`/`defect-hunter` | Test gate / security gate / hunt-retest | Backend fixes (handoff to backend) |

## Assembly-line placement
Plan (product, Sohail approval) -> Spec (tdd-sdd) -> Architecture contract (architect) -> Failing backend test (backend, tests/backend/) -> Build (backend, assigned files only) -> PR/CI -> Review (QA + pentest + architect integration) -> CD staging (cicd-devsecops) -> Validate (QA/defect-hunter retest) -> Report (notion-linear) -> Loop.

## Backend controls (binding)
- Every endpoint/handler: capability + nonce/ownership check, input validation/sanitisation, output escaping, fail-closed errors, no secrets/PII in logs/responses.
- Writes: idempotency keys, replay protection, amount/state verification for payments/webhooks, confirmation for supplier writes, dry-run guard ON (no live order/spend).
- Jobs/webhooks: retry with backoff, dead-letter/audit log, signature verification where supplier supports it, timeouts.
- Performance: no N+1, cache with invalidation, pagination/limits, query changes reviewed by database-admin.
- Tests first: unit + integration + API contract mocks (no live keys/orders), security negative tests (unauthenticated, wrong owner, replay, malformed payload).

## Cadence / updates (SPEC-014)
GitHub branch `agent/backend/`, trailer `Agent: backend`, PR `[backend]`, Linear label `agent:backend`, Notion mirror, dashboard activity at start/stage/blocker/done; proactive highest-severity ready backend pickup; coins only validated Done. Live parked, dry-run ON, no paid/destructive/outward without Sohail.

## Acceptance
- T-BACKEND-01 validator: backend in registry/charter/CODEOWNERS, 29 active, 4 aliases, SPEC-021 + docs/BACKEND-OPERATING-MODEL.md present.
- T-BACKEND-02: every backend PR traces Linear->spec->failing test->CI/QA/pentest/architect evidence; no Done without retest.
- Updates: GitHub commit, Linear label+issue, Notion mirror comment, Software Factories dashboard activity.
