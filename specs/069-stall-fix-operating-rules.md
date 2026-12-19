# SPEC-069: Stall-fix operating rules

Status: Implemented (docs + guard test; validator verdicts pending on
the pull request). Date: 2026-12-19 (Asia/Dubai). Owner: coordinator.
Operating doc: `docs/STALL-FIX.md`. Test:
`tests/agents/test_stall_fix_docs.py` (T-STALL-01..04, wired in
`tests/run.py`).

## Problem

The factory stalled with empty caps: assignment existed as prose and
labels, but no spawned worker, acknowledge, heartbeat, or verdict
behind it, so idle lanes and unvalidated work waited for polling
cycles. Dashboard staleness, quota burn from parallel agents, runner
queue confusion, and duplicate spawns/alerts each hid the stall.

## Scope

Documentation and one guard test only. No workflow, code, schedule, or
dashboard artifact change in this slice. Live chilly.red parked,
provisioning dry-run ON, public-repository secret hygiene unchanged.

## Acceptance criteria

- Given ready work and a free slot, when the watchdog checks every
  minute, then idle over 60 seconds spawns the highest-severity item
  (defects/in-review first) within caps active 9, build 3, validation
  3, ready 6, design 2, staging 2. (T-STALL-01)
- Given a finished job, when the finisher hands off, then HANDOFF
  names next owners with pickup 15 minutes, acknowledge 30 minutes,
  heartbeat at least every 30 minutes, verdict 1 hour, blocked
  escalate 30 minutes; breaches escalate once per fingerprint window
  and alert recovery requires evidence. (T-STALL-02)
- Given parallel agents, when GitHub calls are made, then quota is
  checked first against budgets 4,000/hour of 5,000/hour with lane
  budgets, shared 10-minute cache, batched/deduped writes, alerts at
  1,000/500 remaining, and 403/429 as a hard stop with
  queued-not-applied reporting; runner queue runs on ubuntu-latest,
  cancel superseded, zero-step failures classified as blocks.
  (T-STALL-03)
- Given the Stage 05 gate, when PR #316 is referenced, then it is
  recorded open, pending verdicts, not merged, and no merge happens
  without HANDOFF validator verdicts and green required checks;
  dashboard stays under 10 minutes old (stale over 30 is a defect);
  Daily Bugs rows carry finder, severity, owner, fixer, validator,
  age; focus lifted with backlog inside caps; 10/10 cycles stated
  merged/tagged with the deploy/operations caveat. (T-STALL-04)

## Non-goals

Merging PR #316, changing caps/SLAs, restarting the self-hosted
runner, unparking live, turning dry-run off, or publishing the
dashboard (parent publishes the prepared Minutes card payload).

## Rollback

Revert this pull request; docs and guard test only, no state to undo.
