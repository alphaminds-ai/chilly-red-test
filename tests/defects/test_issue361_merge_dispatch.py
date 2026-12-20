#!/usr/bin/env python3
"""Issue #361: merge to main must auto-run CI + Deploy staging.

Root cause: auto-merge is enabled from auto-merge.yml with the workflow
GITHUB_TOKEN (GH_TOKEN: ${{ github.token }}). GitHub suppresses workflow
runs for events caused by GITHUB_TOKEN, so the resulting merge push to
main never triggers ci.yml / deploy.yml push workflows (observed on
29601e8, 29fdaf8, 26b635c: only issue_comment/workflow_run runs).

workflow_dispatch is the documented exception to that suppression, so
after enabling auto-merge the workflow must wait for the merge and then
dispatch CI (always) and Deploy staging (when the PR touches the
deploy.yml path filter) on main, skipping either if a push/dispatch run
already exists for the merge sha (manual PAT merges already trigger).
"""
import pathlib
import sys

root = pathlib.Path(__file__).resolve().parents[2]
auto = (root / ".github/workflows/auto-merge.yml").read_text()
ci = (root / ".github/workflows/ci.yml").read_text()
deploy = (root / ".github/workflows/deploy.yml").read_text()
fails = []

# Triggers stay as designed: push to main for both workflows.
if "push:\n    branches: [main]" not in ci:
    fails.append("ci.yml must keep push-to-main trigger")
if "push:\n    branches: [main]" not in deploy:
    fails.append("deploy.yml must keep push-to-main trigger")
for path in ("wp-content/**", "specs/**", "scripts/**", "tests/**"):
    if path not in deploy:
        fails.append(f"deploy.yml path filter missing {path}")

# The fix: dispatch permission + post-merge dispatch step.
if "actions: write" not in auto:
    fails.append("auto-merge.yml needs actions: write to dispatch workflows")
if "gh workflow run ci.yml --ref main" not in auto:
    fails.append("auto-merge.yml must dispatch ci.yml on main after merge")
if "gh workflow run deploy.yml --ref main" not in auto:
    fails.append("auto-merge.yml must dispatch deploy.yml on main after merge")
if ".merged" not in auto or "merge_commit_sha" not in auto:
    fails.append("auto-merge.yml must wait for merged=true before dispatching")
if "head_sha=" not in auto:
    fails.append("auto-merge.yml must dedupe against existing runs for merge sha")
for prefix in ("wp-content/", "docs/cycles/", "specs/", "scripts/",
               "tests/", ".github/workflows/"):
    if prefix not in auto:
        fails.append(f"auto-merge deploy path check missing {prefix}")
# Staging only: dispatch must never target live.
if "chilly.red" in auto.split("gh workflow run")[-1]:
    fails.append("dispatch step must not reference live chilly.red")

# Failure modes must never exit 0 silently with no dispatch
# (defect-hunter FAIL on PR #368): a transient poll API error is not
# "auto-merge not enabled", a wait timeout cannot be recovered by a
# later gate run (the gate blocks non-open PRs), and a failed dispatch
# or PR-files lookup must fail the job, not echo success.
step = auto.split("Dispatch CI and Deploy staging after merge")[-1]
if "|| echo '{}'" in step:
    fails.append("poll API error must not be masked as empty PR JSON")
if "|| true" in step:
    fails.append("dispatch step must not mask gh failures with || true")
if "if ! PR_JSON=" not in step:
    fails.append("poll must distinguish API error from auto_merge=null and retry")
if "seq 1 24" in step:
    fails.append("merge wait must extend beyond 24x15s toward the 20m job timeout")
if "a later gate run dispatches" in step:
    fails.append("timeout must not claim a later gate run dispatches (gate blocks non-open PRs)")
if step.count("exit 1") < 4:
    fails.append("timeout, dispatch failure and lookup failures must exit 1")
for needle in ("if ! gh workflow run ci.yml", "if ! gh workflow run deploy.yml",
               "if ! FILES=", "if ! EXISTING="):
    if needle not in step:
        fails.append(f"dispatch step must check failure: {needle}")

if fails:
    print("FAIL issue361_merge_dispatch:", fails)
    sys.exit(1)
print("PASS issue361_merge_dispatch")
