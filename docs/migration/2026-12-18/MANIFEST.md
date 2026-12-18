# Migration manifest — 2026-12-18 partial migration to GitHub

Strategy: `docs/GITHUB-PARTIAL-MIGRATION.md` (SPEC-046). Source retention
until 2027-01-17; nothing discarded before then without Sohail's approval.

## Migrated in this change

| Item | GitHub path | Source | SHA-256 (source file) |
|---|---|---|---|
| Migration spec | `specs/046-github-partial-migration.md` | New, Sohail approval 2026-12-18 | — |
| Data strategy | `docs/GITHUB-PARTIAL-MIGRATION.md` | New | — |
| Linear issue map (99 issues) | `docs/migration/2026-12-18/linear-issue-map.csv` | Linear export 2026-12-18 | `18d9a929b4b6b22c66912a38c04e45e98893b35779ebe65d8452f265e54078dc` |
| Migration assessment | `docs/migration/2026-12-18/linear-github-migration-assessment.md` | Factory assessment 2026-12-18 | — |
| Defect hunt report | `docs/evidence/defect-hunt-1000-REPORT.md` | `~/workspace/defect-hunt-1000/REPORT.md` | `1afc37d0f7524f5ed94cf355167914fa33f452684763e29899005eb76220cc07` |
| Frontend functional report | `docs/evidence/frontend-functional-1000-REPORT.md` | `~/workspace/frontend-functional-1000/REPORT.md` | `1d3311a742271a8160e5040cf3be2b57182849f97cae7f1d7fcb29579a206a48` |
| Defect evidence index | `docs/migration/2026-12-18/defect-evidence-index.md` | New index over existing evidence | — |
| Decision entry | `docs/DECISION-LOG.md` (appended) | Sohail approval 2026-12-18 | — |
| Pipeline doc update | `docs/NOTION-LINEAR-PIPELINE.md` (appended) | SPEC-046 | — |

Secret scan of migrated reports and map before upload: clean (no key,
password, token or secret assignments found).

## Already in GitHub before this change (verified present on main)

- Specifications `specs/001`–`specs/045` plus template and README.
- Decisions `docs/DECISION-LOG.md`.
- Defect red registry `docs/DEFECT-RED-REGISTRY.md`, defect tests under
  `tests/defects/`, quality/security gates in CI.
- Factory operating model, assembly-line, lean-governance and shift-left
  documents under `docs/`.

## Not migrated (deliberate)

- Live issue tracking: stays in Linear (99 issues at export; status counts
  Todo 35, Backlog 31, Done 25, In Progress 5, Duplicate 3 at assessment
  time; live counts continue to move in Linear, which stays authoritative).
- Progress summaries: stay in Notion, linking GitHub documents.
- No GitHub issues created; that would create a second incomplete tracker.

## Verification

- Files uploaded through the GitHub CLI on a branch, pull request checks
  green before merge (recorded in the pull request).
- After merge, each migrated path is read back through the GitHub CLI and
  its size compared with the source; result recorded in the factory report
  to Sohail and in Linear/Notion sync comments.
- Ongoing: tracker verifies dashboard versus Linear and GitHub main every
  30 minutes; mismatch is a same-cycle defect.
