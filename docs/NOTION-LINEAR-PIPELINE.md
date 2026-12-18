# Notion + Linear in Chilly pipeline (test repo only, live parked)
Status: Adopted 2026-12-17, Sohail direction. Live chilly.red parked/deprecated, no live changes. Provisioning dry-run ON.

## Source of truth (no duplication drift)
| Artefact | Source of truth | Mirror / tracker |
|---|---|---|
| Specs, user stories, design/UX, decisions, runbooks | Git `specs/`, `docs/` (versioned, reviewed) | Notion page/database mirror for reading/sharing |
| Work items, bugs, cycles, project status | Linear issue/project | Git commit/PR references Linear ID; Notion status summary |
| Code, tests, CI/CD evidence | GitHub chilly-red-test + Actions | Linear comment + Notion release note link only |
| Secrets/credentials | GitHub Secrets / Secure Vault only | NEVER Notion, Linear, Git, chat, logs |

If Notion/Linear and Git disagree, Git spec + CI evidence wins; fix mirror same day.

## Pipeline stages
1. **Intake (Linear):** every feature/bug/chore = Linear issue (team/project, P0/P1, label spec/tdd/security/ui/supplier). No issue = no build, except Sohail urgent instruction (create issue retroactively same day).
2. **Spec + stories (Git → Notion):** `specs/NNN-*.md` + user stories (As a/I want/So that, Given/When/Then → test IDs). Sync summary/link to Notion Chilly page; Sohail approval recorded in Linear issue + spec status.
3. **Test first (TDD):** failing test mapped to AC; Linear issue → In Progress; branch/PR references Linear ID + SPEC-NNN.
4. **Build:** single owner, test repo/staging first, README/CHANGELOG/version.
5. **CI/CD gates:** TDD tests, OWASP security gate, Playwright QA gate (320-1440 light/dark), FTPS staging deploy + smoke. Status sync: PR/CI result linked in Linear comment; failures = Linear bug/blocker, never hidden.
6. **Validation:** screenshot defect list, evidence links in Linear; Notion release/status note updated (what shipped to staging, blockers, next step).
7. **Validated / Done:** Linear → Done only after CI green + QA validated + staging smoke. Live deploy remains manual DEPLOY-LIVE + Sohail approval, currently parked.
8. **Operate:** supplier/payment/security alerts → Linear issue P0/P1; weekly Notion status summary; 30-min status updates to Sohail until he asks stop.

## Sync rules
- Titles carry IDs: `[SPEC-005]`, `[US-C01]`, Linear ID in commit/PR; Notion page title = spec title + Git path.
- Sync at stage changes only (spec approved, PR opened, CI pass/fail, staging deployed, validated, blocked) — no spam, no duplicate issues/pages: search Notion/Linear first, update existing.
- Status vocabulary: Draft/Approved/In Progress/In Review/Blocked/Validated/Done/Parked. Blocked must name blocker + owner (Sohail/Muse/supplier/vendor).
- Attach evidence links (commit, Actions run, QA screenshots/report, staging URL), never paste secrets, tokens, passwords, full ICCID/IMSI, customer PII, supplier keys, wholesale margins.
- Role emails only in external comms; personal name/email only if Sohail specifies.
- Connectors: Muse Notion + Linear connected (verified 2026-12-17, Linear read tools listed; write needs scope approval if prompted). No tokens in repo; GitHub Actions does not call Notion/Linear until Sohail approves a scoped integration + secret storage.
- Free-plan guardrail: no paid Notion/Linear/GitHub add-ons without Sohail approval.

## Definition of Ready / Done
Ready: Linear issue + spec/story + AC→test IDs + scope/non-goals + Sohail approval if paid/destructive/outward.
Done: tests pass, OWASP gate pass, QA gate validated staging, CHANGELOG/README, Linear Done with evidence, Notion mirror updated, rollback noted.

## Partial migration update (SPEC-046, 2026-12-18)
Specifications, decisions and defect evidence are created in GitHub first
(GitHub CLI before GitHub MCP) and mirrored to Notion/Linear with links in
the same cycle. Linear remains authoritative for issue status; Notion
remains the readable progress summary. Migrated source data is retained
read-only until 2027-01-17. Full strategy: `docs/GITHUB-PARTIAL-MIGRATION.md`;
manifest: `docs/migration/2026-12-18/MANIFEST.md`.
