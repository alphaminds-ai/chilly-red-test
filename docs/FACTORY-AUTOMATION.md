# Factory automation loop (issue #250, cycle 05)

Live chilly.red parked, provisioning dry-run ON, Gemini retired/removed.
Public repo: no secrets in code/issues/logs; secrets only in GitHub Secrets.

## Trigger map (GitHub Actions, hosted ubuntu-latest)
| Trigger | Workflow | Stage |
|---|---|---|
| issues opened/labeled, issue_comment, pull_request | factory-dispatch.yml | 01 intake, HANDOFF |
| pull_request / push main | ci.yml (Stage01-03 gate, PHP/TDD, QA light+dark, security/defect slices) | 01-05 |
| pull_request / push main / schedule / dispatch | security.yml (Gitleaks, Semgrep, Trivy, zizmor, Syft, ZAP staging) | 05 |
| pull_request cycle branch | auto-merge.yml enables auto-merge, required checks gate merge | 05 -> 06 pull |
| push main (wp-content, docs/cycles, specs, scripts, tests, workflows) | deploy.yml FTPS staging + smoke + changelog artifact | 06 |
| push main cycle merge | cycle-tag.yml creates v0.1.NN, dispatches release.yml | 06 tag/changelog |
| tag v* / dispatch | release.yml zips + SBOM + SHA256 + GitHub release | 06 |
| workflow_run Deploy staging success, schedule 30m, dispatch | seven-stage-ops.yml synthetic + TLS + incident report | 07 |
| workflow_run CI/Security/Deploy completed | factory-dispatch.yml HANDOFF/alert, retry failed once (attempt 1) | 05-07 feedback |
| schedule 15m | factory-dispatch.yml breach scan ACK/verdict | control |

## Seven stages pull next
01 requirements.md -> 02 specs.md -> 03 tasks.mmd -> 04 branch ->
05 tests/security/QA -> 06 merge/deploy/tag -> 07 ops/feedback 07 -> 01.
HANDOFF comment names next owners qa-playwright + pentest-security +
defect-hunter in parallel; ACK due +15m (ceiling +30m), verdict +60m,
anchored ACK/VERDICT only, per-validator (issues #255/#262).
Muse pull dispatcher (5m) + idle hook (60s) spawn validator owners;
GitHub Actions cannot spawn Muse agents, that seam is named, not hidden.

## Retry, backpressure, caps
Failed workflow: logs-first, one automatic rerun of failed jobs on
attempt 1, second failure alerts owner cicd-devsecops (deduplicated).
Concurrency groups per PR/ref/workflow; CONWIP 9, Build WIP 3,
validation 3, release queue 2 (docs/SEVEN-STAGE-ASSEMBLY-LINE.md).
Failed cycle does not count; fix and rerun.

## Incident feedback to requirements
Stage 07 synthetic failure creates one deduplicated incident ticket
(fingerprint stage07-synthetic-staging, owner cicd-devsecops, ACK 30m);
root cause re-enters Stage 01, never fixed straight from operations.

## Rollback
rollback.yml manual dispatch redeploys a previous release tag to staging.
Automatic rollback on deploy smoke failure is not enabled: FTPS state and
cache purge need the named owner verdict first (honest gap, not claimed).

## Dashboard / status evidence
Issue #250 cycle-status comments per cycle, CI/Security/deploy/ops run IDs,
stage01-03 / qa / stage07 / release artifacts, tags v0.1.NN. Unknown = unknown.

## Human gates (only manual steps)
Live deploy, spend/dry-run OFF, credentials, legal/pricing, destructive.
Everything else above runs from GitHub triggers without chasing.
