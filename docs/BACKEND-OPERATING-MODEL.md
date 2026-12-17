# Backend Operating Model (SPEC-021, 2026-12-17)

Backend agent = server-side specialist in the Software Factory assembly line. 29 active agents. Live chilly.red parked, dry-run ON, staging/test only.

## Flow
Product story (Sohail approval) -> spec (tdd-sdd) -> architecture contract (architect) -> failing backend test (backend) -> build assigned files (backend) -> PR/CI (cicd-devsecops) -> QA + pentest + architect review -> CD staging -> QA/defect-hunter validation -> notion-linear report -> loop. Scrum-master flow, sdlc-management gates, coordinator assignment unchanged.

## Ownership split
- backend: REST/AJAX/MCP handlers, business rules, provisioning orchestration logic, webhooks/IPN, jobs/queues, caching, idempotency/rate-limit/error controls, tests/backend/.
- plugin-build: plugin shell, admin/settings UI, frontend integration, packaging.
- database-admin: schema/migrations/indexes/query integrity.
- supplier-api: eSIMAccess/Quadcell/Multibyte contracts + mocks; backend consumes contracts, never invents supplier behaviour/prices.
- architect: contracts/integration gate/sign-off; backend implements to contract, contract change = architect review first.

## Controls checklist (every backend change)
1. Auth: capability + nonce + ownership; supplier/payment routes super-admin or signed webhook only.
2. Input/output: validate, sanitise, escape; fail-closed; generic errors, no secret/PII leakage.
3. Writes: idempotency key, replay window, state/amount verification, audit log, confirmation + dry-run guard for supplier writes.
4. Jobs/webhooks: signature verify where supported, timeout, retry/backoff, dead-letter, dedupe.
5. Performance: pagination, caching+invalidation, no N+1; query/schema change -> database-admin review.
6. Tests: failing test first; unit/integration/contract mocks; negative security tests; QA/pentest/architect evidence before Done.

## Updates
Linear issue before build (label agent:backend), GitHub branch/trailer/PR/CHANGELOG/CI, Notion mirror same cycle, Software Factories dashboard activity/progress/next/evidence. Proactive highest-severity ready backend pickup. No live/spend/outward without Sohail.
