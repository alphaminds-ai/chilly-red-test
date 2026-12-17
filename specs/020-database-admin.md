# SPEC-020 Database Admin Agent
Status: Implemented 2026-12-17 (test only, live chilly.red parked/deprecated, dry-run ON) | Owner: database-admin | Coordinator: coordinator | Tracker: notion-linear

Sohail 2026-12-17: "Database admin"
Answer: Yes — distinct gap. wordpress-platform owned hosting/WP/cron and loosely "DB/backup", catalog-data owns catalog content quality, analytics owns events/KPIs, architect owns integration contracts; nobody owned schema/migrations/indexes/query performance/data integrity/backup-restore verification/DB access review. Adding database-admin: 27 active (SPEC-019) -> 28 active. Aliases unchanged.

## Decision / boundaries (no conflict)
| Agent | Owns | Does NOT own |
|---|---|---|
| `database-admin` | Schema inventory, migration design/review + rollback, indexes, query performance evidence, integrity/constraints, backup/restore-drill verification, retention, DB least-privilege access review, capacity monitoring | Hosting/WP core/cron, catalog content, analytics, feature code, live DB |
| `wordpress-platform` (existing, narrowed) | WP core, hosting/DirectAdmin, PHP, cron, multisite platform, backup scheduling mechanics | Schema/migration/index/query/integrity decisions (database-admin reviews) |
| `catalog-data` (existing) | Catalog/destination/price/partner-feed data quality | DB schema/performance |
| `architect` (existing) | Architecture/integration contracts, ADRs, integration sign-off | DB operations/migration execution review detail |
| `plugin-build` (existing) | Implements plugin code + migrations in PR | Approving own migration (database-admin + QA + architect gates) |
| `pentest-security` / `qa-playwright` (existing) | Security gate / QA release gate incl. DB access + data-flow checks | DB administration |

## Assembly-line placement
Plan (product) -> Spec (tdd-sdd) -> Architecture gate (architect; database-admin consulted on schema/data) -> Test failing (lane; DB tests in tests/database/) -> Build (lane implements migration) -> PR/CI (database-admin migration/index/query/rollback review, pentest access review) -> CD staging (cicd-devsecops; backup before migration) -> Validate (QA + architect + database-admin integrity/restore evidence) -> Report (notion-linear) -> Loop.

## Controls (binding)
- No live DB changes; staging/test only. No destructive SQL, table drops, or data deletion without Sohail approval + verified backup + rollback.
- Every migration: reversible or explicit rollback plan, backup taken first, staging run evidence, row-count/integrity checks before/after, index/query impact (EXPLAIN/slow-query) recorded.
- Least privilege: DB users scoped per purpose, no shared admin credentials, secrets never in Git/Linear/Notion/chat/logs; access findings to pentest-security.
- PII/supplier data: no full ICCID/IMSI, customer PII, or supplier keys in evidence; aggregate counts/hashes only.
- Backup is not done until restore drill on staging/test DB passes; retention/archival rules documented, deletion only approved.
- Cadence: per-PR DB review on schema/query/catalog changes, weekly DB health/integrity/restore evidence, Linear/Notion/dashboard updates start/stage/blocker/done, proactive highest-severity ready pickup, coins only validated Done.

## Acceptance
- T-DBA-01 validator: database-admin in registry/charter/CODEOWNERS, 28 active, 4 aliases, SPEC-020 + docs/DATABASE-ADMIN-OPERATING-MODEL.md present.
- T-DBA-02: every schema/migration PR has database-admin review (migration + rollback + backup + integrity + index/query evidence) before Done.
- T-DBA-03: weekly staging DB health + restore-drill evidence logged Linear/Notion/dashboard; failures become deduped Linear bugs.
- Updates: GitHub commit/PR, Linear label + issue, Notion mirror comment, Software Factories dashboard agent activity.
