# Spec: GitHub native events trigger (2026-12-19)

Problem: allocation by prose/polling alone misses pickups. GitHub native
events must wake the factory, while agent spawning stays on the Muse VM.

## Scope
- Config `config/github-events.json` is the machine-readable contract.
- Workflow `.github/workflows/factory-dispatch.yml` triggers on `issues`
  (opened/reopened/labeled), `issue_comment` created (HANDOFF / ACK /
  verdict PASS / verdict FAIL markers; unmarked comments ignored),
  `pull_request` (opened/synchronize/reopened/labeled/ready_for_review/
  closed), `workflow_run` completed for CI, Security, Deploy staging,
  Release (never Factory dispatch itself: no self-loop), `push` to main,
  `schedule` fallback `*/15 * * * *`, plus repository/workflow dispatch.
- `scripts/github_event_router.py` classifies every event to a route with
  a stable dedupe key and SLA, printing ids/labels only (no bodies/PII).
- Dispatcher spawner is Muse VM only (5m polling dispatcher + 60s idle
  hook). The GitHub runner classifies/summarises and never spawns agents:
  runners are ephemeral, with no Muse session, leases or heartbeat state.
- Intervals: ACK 15m, heartbeat 30m, verdict 60m, watchdog 60s,
  dashboard freshness 10m, schedule fallback 15m, polling 5m.
- Quota: PAT 4000/h total (dispatcher 600/h), writes 400/h and 60/min,
  concurrency 20, warn below 1000 remaining, stop non-essential below
  500, 403/429 rate limit is a hard stop; shared 10m dashboard export.
- Caps active9 build3 validation3 ready6 design2 staging2. Live parked,
  provisioning dry-run ON, Gemini retired/excluded, no secrets/PII,
  no `pull_request_target`, main-only SHA-pinned checkout.

## Acceptance
1. `tests/agents/test_github_events_trigger.py` passes and is wired into
   `tests/run.py`; router routes all cases in the test correctly.
2. PR checks green before merge; merge only on gate PASS.
3. A merged push to main fires Factory dispatch once (concurrency chain
   group dedupes workflow_run/schedule/push), router summary visible.
4. No new write surface: router adds no comments, labels or dispatches.
