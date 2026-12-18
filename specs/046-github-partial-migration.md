# SPEC-046 — Partial migration to GitHub (specs, decisions, defect evidence)

Date: 2026-12-18 (Asia/Dubai). Approved by Sohail 2026-12-18: move a few
things from Notion and Linear to GitHub, complete the migration, update the
software factory, retain migrated source data for 30 days before discarding,
and after migration keep data synced and accurate under the new strategy.
GitHub CLI before GitHub MCP (Sohail, 2026-12-18).

## Scope (partial, deliberate)

Moved to GitHub (`sohail-adnan/chilly-red-test`) as source of truth:
- Specifications: `specs/` (already in Git; this spec continues the series).
- Decisions: `docs/DECISION-LOG.md` (already in Git; migration decision added).
- Defect evidence: `docs/evidence/` reports + `docs/migration/` manifest,
  Linear issue map and defect-evidence index.
- Factory strategy: `docs/GITHUB-PARTIAL-MIGRATION.md`.

Not moved (material limitations verified 2026-12-18, see
`docs/migration/2026-12-18/linear-github-migration-assessment.md`):
- Live issue tracking stays in Linear (GitHub Projects cannot be automated
  with the current fine-grained token; native priority/estimate/date fields
  absent for this repo; history cannot be preserved natively).
- Readable progress summaries stay in Notion.

## Acceptance criteria

- Given a new specification, decision or defect-evidence report, when it is
  created, then it is committed to GitHub via the GitHub CLI first (branch,
  pull request, green checks) and only mirrored to Notion/Linear with a link.
- Given the migrated set, when sync is verified, then manifest counts and
  SHA-256 hashes match the files in GitHub and Linear counts in the map are
  reconciled or the delta is recorded, never silently dropped.
- Given source data in Notion/Linear, when migration completes, then the
  source is retained read-only until 2027-01-17 (30 days) and is not
  discarded before that date without Sohail's explicit approval.
- Given a status change, then Linear remains authoritative for issue status;
  GitHub documents never claim a status that contradicts Linear.

## Guardrails

Live chilly.red parked/deprecated, provisioning dry-run ON, staging only.
No secrets, tokens, passwords, full ICCID/IMSI or personal data in Git,
Notion, Linear, chat or logs. No GitHub issue creation for the 99 Linear
issues (would create a second, incomplete tracker).
