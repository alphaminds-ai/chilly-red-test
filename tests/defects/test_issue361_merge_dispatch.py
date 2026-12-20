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

if fails:
    print("FAIL issue361_merge_dispatch:", fails)
    sys.exit(1)
print("PASS issue361_merge_dispatch")
