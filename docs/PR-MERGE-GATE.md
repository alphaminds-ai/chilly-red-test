# PR merge gate (SPEC-062) — dispatcher and validator contract

Sohail, 2026-12-19: dispatcher spawns validators, handover, ACK, heartbeat,
verdict — and auto-merge stays blocked until QA, Security, Defect and
Stage 05 are green. PR #309 merged with the Stage 05 full suite failing
because that check was not required; this gate closes that hole.
Staging/test repo only. Live chilly.red parked, provisioning dry-run ON.

## What blocks auto-merge

`scripts/pr_merge_gate.py` is the single deterministic decision. It fails
closed: missing, failed, pending, skipped, cancelled, stale-head or
untrusted evidence blocks, and every blocker is named in the job log.
Auto-merge is enabled only when all of these hold for the exact current
head commit:

1. Required checks green (newest check-run id per name for that head sha;
   a queued rerun blocks the older green run):
   `QA gate (Playwright)`, `Stage 05 full TDD suite (tests/run.py)`,
   `Stage 6 defect slice`, `Stage 6 security slice`, and the Security
   workflow checks `Gitleaks secret scan`, `Semgrep SAST`,
   `Trivy filesystem and config scan`, `zizmor workflow audit`, `Syft SBOM`
   (ZAP is schedule/manual-only and skipped on pull requests).
   The CI aggregator job `Stage 05 merge gate` additionally needs the QA,
   full-suite, defect and security-slice jobs inside CI itself.
2. A trusted `HANDOFF head=<sha>` comment (full sha or a prefix of at
   least 7 characters). A handoff for an older head is stale and never
   counts; after any new push the finisher posts a fresh HANDOFF.
3. Every required validator — qa-playwright, pentest-security,
   defect-hunter, plus any `next-owner:` slice (for example
   ui-ux-design) — has posted, after that HANDOFF:
   - `ACK <agent> <time Asia/Dubai> lease-30m head=<sha>` (the heartbeat
     lease; ACK due +15m, ceiling 30m), and
   - `VERDICT PASS <agent> head=<sha> <evidence>` after its ACK
     (verdict due +60m). The latest verdict wins, so a later
     `VERDICT FAIL <agent> head=<sha> <defect>` blocks again.

Markers count only from trusted authors (factory account,
github-actions[bot], OWNER/MEMBER/COLLABORATOR association); missing
author data fails closed, because this repository is public. Quoting a
marker, or naming an agent later in the line, never counts. `head=<sha>`
(and `lease-30m` on an ACK) must be on the marker first line itself: a
stale-head marker line plus a quoted current head in the body is
uncountable, for HANDOFF, ACK and VERDICT alike. Editing a verdict away
or deleting the PASS/HANDOFF comment re-evaluates the gate
(issue_comment created/edited/deleted) and revokes auto-merge. One
per-PR concurrency group serialises enable against revoke across all
events; enabling re-runs the gate and pins
`gh pr merge --auto --match-head-commit <evaluated-head>`, failing
closed if the head moved or pinning is rejected.

## Dispatcher schedule wording (binding)

The pull dispatcher (5-minute scan, 60-second idle watchdog backstop)
spawns the three validators in parallel the moment a finisher posts
HANDOFF — assignment or a label alone is not execution; ACK plus
heartbeat lease plus verdict evidence is. The dispatcher must never
enable or perform a merge, and must never ask for one, while the gate
reports BLOCKED; it escalates the named blockers instead (pickup over
15 minutes, ACK over 30 minutes, verdict over 60 minutes, blocked over
30 minutes). When the last verdict or check lands, the auto-merge
workflow re-evaluates by itself (pull_request, issue_comment and
workflow_run triggers, default-branch code only, never PR-head code with
the write token) and enables auto-merge only on gate PASS. The gate
applies to every same-repository `agent/*` pull request, not only cycle
branches — the PR #309 class was a non-cycle branch.

Enabling is not the whole gate: a BLOCKED re-evaluation revokes. If an
earlier PASS enabled auto-merge and the gate later blocks — a later
`VERDICT FAIL`, a new push making HANDOFF/ACK/verdicts stale-head, an
added `next-owner:` label, conversion to draft, or a conflict — the
workflow disables the already-enabled auto-merge (`--disable-auto`,
verified by re-reading the pull request) for the resolved
same-repository `agent/*` pull request. Echoing BLOCKED alone would
leave GitHub free to merge on required checks alone. Fork and
non-`agent/*` pull requests are never touched by revocation.

## One ruleset step still owed (needs repository administration)

The gate controls auto-merge, but a manual merge by an administrator can
still bypass it until the Protect main ruleset lists `Stage 05 merge gate`
(and the Security workflow checks above) as required status checks. The
factory token has no Administration permission, so this step is owed by
Sohail or a token with that permission; until then, nobody merges a pull
request whose gate job is BLOCKED, and a merge that does so is a defect
escape to reopen and audit, not a shortcut.

## Evidence

Gate logic: `scripts/pr_merge_gate.py`. Tests:
`tests/ci/test_pr_merge_gate.py`, wired into `tests/run.py` and the CI
full-suite job. Spec: `specs/062-pr-merge-gate.md`.
