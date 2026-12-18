# GitHub partial migration — new data strategy (SPEC-046)

Effective 2026-12-18 (Asia/Dubai), approved by Sohail. GitHub CLI before
GitHub MCP for every GitHub operation; MCP only where the CLI has a gap;
browser last (login, visual, human steps only).

## Where each kind of data lives now

| Data | Source of truth | Mirror / link |
|---|---|---|
| Specifications | GitHub `specs/` | Notion progress page links the spec |
| Decisions | GitHub `docs/DECISION-LOG.md` | Linear/Notion comment links the entry |
| Defect evidence | GitHub `docs/evidence/` + `docs/migration/` | Linear defect issue links the evidence |
| Issue status, priority, owner lane | Linear | Dashboard reads Linear; GitHub docs quote ALP IDs only |
| Progress summary for reading | Notion | Links GitHub specs/decisions/evidence |
| Code, pull requests, checks, deploys | GitHub | Linear issue links PR and check evidence |
| Factory view | Software Factories dashboard | Reconciles Linear + GitHub; stale over 30 minutes is a defect |

## New-data rules (binding on every agent)

1. Create specifications, decisions and defect-evidence reports in GitHub
   first, through the GitHub CLI: branch, commit, pull request, green
   checks, merge. Then mirror a short summary plus link to Notion and the
   Linear issue in the same cycle. Never create the only copy in
   Notion/Linear.
2. Issue creation and status changes stay in Linear. Do not create GitHub
   issues for factory work until Sohail approves a full cutover; a second
   tracker is a defect.
3. Every Linear defect that reaches review must link its GitHub evidence
   (report path, pull request, check run) before it can be marked complete.
4. Sync accuracy: the tracker verifies every 30 minutes that dashboard
   counts match Linear, that GitHub main is green, and that new
   specs/decisions/evidence created since the last cycle are in GitHub.
   Any mismatch is recorded as a defect in the same cycle, with the delta
   stated honestly; unknown stays unknown.
5. Manifest discipline: bulk migrations add a dated folder under
   `docs/migration/` with counts and SHA-256 hashes so accuracy can be
   re-verified without trusting memory.

## Retention

Source data that was migrated (Notion pages, Linear issues and comments,
local evidence reports) is retained read-only for 30 days from migration:
until **2027-01-17**. Nothing migrated is discarded before that date, and
discarding after that date still needs Sohail's explicit approval for the
exact items. Linear remains the live tracker, so its data is not discarded
under this rule at all; the retention rule covers the migrated copies and
any Notion content superseded by GitHub documents.

## What was migrated on 2026-12-18

See `docs/migration/2026-12-18/MANIFEST.md` for the inventory, counts,
hashes and verification result.

## Guardrails

Live chilly.red parked/deprecated, provisioning dry-run ON, staging only.
No secrets, tokens, passwords, full ICCID/IMSI or personal data in Git,
Notion, Linear, chat or logs.
