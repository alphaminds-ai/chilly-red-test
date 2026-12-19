# SPEC-062: PR merge gate — no auto-merge before QA/Security/Defect/Stage 05 green
Status: Implemented (pending validator verdicts) | Owner: cicd-devsecops | Date: 2026-12-19 | Repo: alphaminds-ai/chilly-red-test (public, staging only; chilly.red live parked, provisioning dry-run ON)

## Problem / user story
PR #309 merged while `Stage 05 full TDD suite (tests/run.py)` was failing:
that check was not in the required-check set, and `auto-merge.yml` enabled
GitHub auto-merge for cycle branches relying on required checks alone.
Non-cycle agent PRs were not gated by that workflow at all. As Sohail, I
want auto-merge blocked until QA, Security, the Stage 6 defect slice and
Stage 05 are green and the spawned validators have handed over, ACKed with
a heartbeat lease and returned PASS verdicts for the exact head commit.

## Scope / Non-goals
In: deterministic gate script `scripts/pr_merge_gate.py`; auto-merge
workflow re-evaluating on PR events, verdict comments and CI/Security
completion; CI aggregator job `Stage 05 merge gate`; dispatcher wording.
Out: live chilly.red, provisioning, changing validator roster/SLA,
branch-protection/ruleset administration (token has no Administration
permission — see docs/PR-MERGE-GATE.md for the one ruleset step still owed).

## Acceptance criteria
- AC1 Given any required check (QA gate (Playwright), Stage 05 full TDD
  suite, Stage 6 defect slice, Stage 6 security slice, Gitleaks, Semgrep,
  Trivy, zizmor, Syft) missing/pending/failed/skipped/cancelled for the
  current head, When the gate runs, Then auto-merge is not enabled and the
  blocking check is named. (Test: T-062-1)
- AC2 Given a newer failed run of a required check after a green run, or a
  green run for a stale head sha, Then the gate blocks (latest run for the
  exact head wins). (Test: T-062-2)
- AC3 Given no trusted `HANDOFF head=<sha>`, or any required validator
  (qa-playwright, pentest-security, defect-hunter, plus labelled
  next-owner slices such as ui-ux-design) missing a trusted
  `ACK <agent> lease-30m head=<sha>` heartbeat after the handoff, or
  missing a trusted `VERDICT PASS <agent> head=<sha>` after its ACK, or
  whose latest verdict is FAIL, Then the gate blocks naming the validator.
  (Test: T-062-3)
- AC4 Given HANDOFF/ACK/VERDICT markers from untrusted authors or with
  missing author data (public repo), Then they never count. (Test: T-062-4)
- AC5 Given all required checks green and the full trusted
  HANDOFF/ACK/VERDICT PASS chain for the exact head, Then the gate passes
  and auto-merge may be enabled. Draft/conflicted/closed PRs never pass.
  (Test: T-062-5)
- AC7 Given auto-merge was enabled by an earlier gate PASS, When a later
  re-evaluation BLOCKs for the resolved same-repository `agent/*` PR
  (later `VERDICT FAIL`, new push/stale head, added `next-owner:` label,
  converted to draft, conflict, or gate script absent on main), Then the
  workflow disables the already-enabled auto-merge (`--disable-auto`,
  idempotent when not enabled, verified by re-read) instead of only
  echoing BLOCKED. Fork/non-`agent/*` PRs are never touched.
  (Test: T-062-7, revocation regression in `test_pr_merge_gate.py`)
- AC8 Given a stale-head marker first line with the current head quoted
  in the body (HANDOFF/ACK/VERDICT; ACK `lease-30m` likewise first-line),
  or a queued rerun (newest check-run id, null timestamps) after a green
  run, Then the gate blocks; newest check-run id wins. Editing/deleting
  a verdict or handoff comment re-evaluates and revokes (AC7). Enabling
  uses one per-PR concurrency group, re-runs the gate, and pins
  `--match-head-commit` to the evaluated head, failing closed on
  mismatch. (Test: T-062-8, PR #316 validator FAILs)
- AC6 The gate applies to every same-repository `agent/*` PR, not only
  `agent/coordinator/cycle-*`, and re-evaluates when verdicts land
  (issue_comment) and when CI/Security finish (workflow_run), running only
  default-branch code with the write token (never PR-head code). (Test: T-062-6)

## Test plan
`tests/ci/test_pr_merge_gate.py` (red before implementation: gate module
missing) wired into `tests/run.py` and the CI full-suite job; hosted CI +
Security green on the PR; gate job on this PR must report BLOCKED until
validators post HANDOFF/ACK/VERDICT for its head — that blocked state is
the proof, and this PR must not merge before those verdicts.

## Rollback
Revert the PR: auto-merge returns to cycle-branch required-check behaviour
and the aggregator job disappears; no data or deploy state is touched.
