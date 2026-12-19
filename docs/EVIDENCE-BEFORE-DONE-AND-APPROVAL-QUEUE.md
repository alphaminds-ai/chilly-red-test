# Evidence before Done + Sohail approval queue

Date: 2026-12-19 (Asia/Dubai). Lane E. Live chilly.red parked,
provisioning dry-run ON. This document codifies two rules that were
previously prose scattered across specs: (1) no claim of Done without
countable evidence, and (2) everything that needs Sohail sits in one
approval queue with a named decision, never as a dead-end blocker.

## 1. Evidence-before-Done rule (binding)

**No Done, fixed, merged-safe, deployed, validated, or complete claim
without evidence attached in the same turn the claim is made.**
Assignment, a label, a dashboard card, an ACK, a heartbeat, a prose
verdict, a green check alone, or a refresh invocation succeeding are
not evidence of Done. Unknown stays unknown; unknown is never shown
as zero, green, or pass.

### 1.1 Countable evidence, by claim type

| Claim | Minimum countable evidence |
|---|---|
| Code change ready | PR number + exact head SHA (full 40-hex in HANDOFF/ACK/VERDICT first lines) + diff scope |
| Tests pass | Red-to-green wired test (named test file, in `tests/run.py`) + CI run ID and conclusion on that exact head |
| Validated | Latest `VERDICT PASS <agent> head=<40hex>` on the PR itself from every required validator (next-owner labels, else qa-playwright + pentest-security + defect-hunter), matching the current head; stale-head, prose, ACK-embedded, or issue-comment verdicts never count |
| UI fixed | Playwright CLI screenshots/report paths: mobile and desktop widths, light and dark, hard-refreshed, every affected page including checkout and dashboards, plus a defect list or explicit zero defects; interactive controls exercised, not only rendered |
| Security pass | Named security gate/check result on that head (secret scan, SAST/SCA as applicable), no secret values in any evidence |
| Staging deployed | Deploy workflow run ID + smoke result on staging; live is never implied |
| Failure classified | Logs first: workflow run ID, job, failing step, short redacted excerpt, or explicit "logs unavailable" with what was tried |
| Dashboard current | Snapshot timestamp read back from the dashboard payload; age stated. A refresh command succeeding is not freshness |
| Count/metric | Source export or query named, with its timestamp; no hand-edited dashboard artifact source |

### 1.2 Freshness and head binding

- Evidence binds to the exact head SHA and the exact surface it
  tested. A new commit, a staging redeploy, or a config change
  invalidates prior verdicts and screenshots for that surface.
- Evidence older than the change it claims to prove does not count.
- Dashboard evidence older than 10 minutes is stale and is reported
  as stale, with its age, never presented as current.

### 1.3 False Done is a defect

- A Done claim later disproved (by Sohail, a validator, or a hunt) is
  reopened the same cycle, sibling Done claims on the same surface
  are audited the same cycle, and the gate that missed it is updated
  the same cycle. The escape is recorded with finder, severity,
  owner, fixer, validator, and age (Daily Bugs fields).
- Merge path: green required checks alone never merge. The CLI merge
  guard refuses without countable validator verdicts on the exact
  head; the only bypass is an explicit override with a stated reason,
  echoed in output, never silent.

### 1.4 Redaction

Evidence never contains secret values, tokens, passwords, supplier or
customer data, or personal data. Secret evidence records name,
timestamp, workflow run, and pass/fail only. This repository is
public: assume every issue, PR, log, and artifact is world-readable
and permanent.

## 2. Sohail approval queue (single queue, batched)

Items that only Sohail can decide or do are queued here in one batch.
Each item names the decision, what it unblocks, and what happens
while waiting (other lanes continue; nothing waits idle). Internal
blockers never enter this queue; they get a Coordinator/Architect
way-out instead. Queue state as prepared 2026-12-19; verify live
state before acting on any item.

| # | Item | Decision/action needed from Sohail | Unblocks | While waiting |
|---|---|---|---|---|
| A1 | IaC token scope | Add `alphaminds-ai/infrastructure-as-code` to the organisation token's repository access (never send the token value) | Push and verification of the IaC backup package (local package is current; sync blocked) | IaC deltas keep landing in the local package with version + changelog; no push attempted |
| A2 | Supplier secrets | Enter supplier secret values himself in the GitHub `staging` environment (names only: `ESIMACCESS_ACCESS_CODE`, `ESIMACCESS_SECRET_KEY`, `MULTIBYTE_API_TOKEN`, `QUADCELL_API_KEY`); agents never receive, enter, echo, or rotate values | First secret-bearing staging deploy under dry-run, read-only allowlist, mock default elsewhere | Supplier work stays mock/dry-run; no real order, QR, top-up, refund, or cancel |
| A3 | Validation slots for PR #335, #336, #324 | Confirm these three take the three validation slots (hard cap 3), or name a different order | Validator ACK/verdict cycle for: #335 Daily Bugs fields automation at creation (head `85b0810`), #336 dispatcher caps + dropped-lease dedupe fix for #334 (head `541d1ce`), #324 SPEC-063 watchdog trigger logging (head `5f8f64a`) | All other PRs queue awaiting-validation (`queued_cap`); no validator is assigned beyond cap; this lane-E PR itself queues behind them |
| A4 | Fixer for #222 | Confirm/assign the fixer lane (issue is open, `status:backlog`, finder defect-hunter, no fixer named): guest `/my-account/orders\|downloads\|edit-account/` shows dashboard heading over login wall with no `redirect_to` | Failing wired test, fix on staging, guest deep-link retest at 390/1440 | Defect stays backlog with evidence attached; no silent assignment |
| A5 | Fixer for #224 | Confirm/assign the fixer lane (open, `status:backlog`, `severity:p2`, finder defect-hunter, no fixer named): Japan destination validity contradicts product name (7Days shown as 1 day) + duplicate h1 | Data/template fix on staging + retest mobile/desktop light/dark | Same as A4 |
| A6 | Severity triage | Confirm severity where missing or disputed: #222 carries `priority:medium` but no `severity:*` label, while #224 carries `severity:p2`; Daily Bugs requires finder, severity, owner, fixer, validator, and age on every bug | Correct queue order (defects first, then In Review, then Urgent/High) and honest Daily Bugs counts | Untriaged bugs are shown as severity unknown, never defaulted to low/green |

### 2.1 Queue discipline

- One batch, numbered, each item answerable in one line
  (approve / defer / reject / assign X). Answered items leave the
  queue the same cycle with the decision recorded in Minutes of
  Meetings and on the linked issue/PR.
- No item is re-asked while awaiting an answer; new items append.
- Extremely critical items only (live, spend, dry-run off,
  destructive, credentials/scopes, legal/pricing, irreversible) may
  interrupt; everything else waits for the batch.
- Caps are not approvals to exceed: active 9, build 3, validation 3,
  ready 6, design 2, staging 2. Excess work queues with a named
  queue state, it does not start.

## 3. Where this is mirrored

- IaC package: `docs/evidence-before-done-approval-queue.md` +
  `config/approval-queue.json` (machine-readable queue; names and
  states only, no secret values), synced to
  `alphaminds-ai/infrastructure-as-code` once A1 is done.
- Minutes of Meetings: one prepared card payload per change, posted
  through the normal Minutes route by the publisher, never by
  hand-editing dashboard artifact source.
- Dashboard: one prepared payload (approval queue + evidence-rule
  status) for the dashboard publisher; the dashboard artifact source
  is not hand-edited.
