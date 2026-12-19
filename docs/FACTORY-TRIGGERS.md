# Factory triggers, alerting, webhook invokes (SPEC-057, 2026-12-18)

Video deviation fixed in wiring, not organisation: trigger -> orchestrator ->
bounded task, shared versioned knowledge, review loops retry max 3,
risk-based human gates, auditability, least-privilege identity, token cost.

## GitHub triggers (`.github/workflows/factory-dispatch.yml`)
- `issues` opened/labeled, `issue_comment` created (HANDOFF/ACK/VERDICT),
  `pull_request` opened/synchronize/labeled/ready_for_review.
- `workflow_run` completed for CI, Security, Deploy staging: failure ->
  deduplicated alert comment/issue (owner cicd-devsecops, redacted, no secret
  values); CI/Security success -> validator handoff; Deploy success ->
  staging smoke + QA/Defect handoff, failure -> alert + rollback path.
- `check_run` completed (failure logged; workflow_run owns deduped alert).
- `repository_dispatch` types `factory-handoff`, `factory-alert` and
  `workflow_dispatch` inputs `issue`, `event` = webhook invoke mechanism.
  A true external webhook receiver would need a public HTTPS endpoint with
  signature verification approved by Sohail; none is invented here.
- `schedule` every 15m: breach scan 15/30/60m on status:in-review handovers.
- Least-privilege permissions, concurrency cancel superseded, pinned
  checkout SHA, bot-comment loop guard, marker dedupe.

## Handover state machine (`scripts/factory_handover.py`)
Finisher: status:in-review + next-owner labels + HANDOFF comment.
Receiver: ACK <=15m (ceiling 30m), heartbeat lease, verdict <=60m evidence.
Breach alerts 15/30/60m comment+label+dashboard blocker; retry max 3 then
coordinator+architect; dropped lease flagged; WIP derived from leases,
CONWIP 9 (decision cards excluded), build cap 3, validation cap 3 separate;
Gemini dormant SPEC-056 never woken. Wired test
`tests/agents/test_factory_handover.py` in tests/run.py.

## CI/CD chain (test repo/staging only, live never)
PR -> CI + Security parallel -> validators QA/Security/Defect parallel ->
auto-merge only green + PASS evidence -> staging deploy -> smoke/Playwright
-> Done or defect reopen. Muse receiver remains 5m pull dispatcher cron
`chilly-pull-dispatcher-5m` + 60s idle hook `chilly-idle-watchdog`, which
spawn lane owners; GitHub Actions cannot spawn Muse agents by itself.
Risk gates (Sohail): live, spend, credentials, legal/pricing, destructive,
dry-run OFF. Provisioning dry-run ON.

## GitHub native events config (2026-12-19)
Machine contract: `config/github-events.json`; spec:
`specs/github-native-events-trigger.md`; classifier:
`scripts/github_event_router.py` (dry-run, ids/labels only, never comment
bodies/secrets/PII). Triggers: `issues` opened/reopened/labeled,
`issue_comment` created with HANDOFF / ACK / verdict PASS / verdict FAIL
markers (unmarked comments ignored), `pull_request`
opened/synchronize/reopened/labeled/ready_for_review/closed,
`workflow_run` completed for CI, Security, Deploy staging, Release
(Factory dispatch never triggers itself), `push` to main only
(quota-safe; agent-branch pushes do not storm dispatch), `schedule`
fallback every 15m, repository/workflow dispatch for manual dry-run.

Dispatcher spawner is Muse VM only: the 5m polling dispatcher and 60s
idle hook spawn lane agents and own leases/heartbeats. The GitHub
runner only classifies and summarises; it must never spawn agents,
because runners are ephemeral and hold no Muse session or lease state.
Assignment/label/dashboard card alone is not execution; ACK + heartbeat
lease + evidence is. Gemini retired and excluded from every route.
Live chilly.red parked, provisioning dry-run ON.

### Intervals
| Mechanism | Interval | Purpose |
|---|---|---|
| event (GitHub native) | seconds | issues/issue_comment/pull_request/workflow_run/push wake dispatch immediately |
| schedule fallback | 15m (`*/15 * * * *`) | reconcile missed events, breach scan 15/30/60m |
| hook (VM idle watchdog) | watchdog 60s | idle lane >60s wakes coordinator, lease + cooldown, no duplicate spawn |
| polling (VM dispatcher) | 5m | unacked handoffs first, then hunt slice, then backlog pull within caps |
| ACK due | ACK 15m | receiver acknowledges HANDOFF with lease |
| heartbeat/update | heartbeat 30m | lease renewal / progress update |
| verdict due | verdict 60m | PASS/FAIL with evidence |
| dashboard freshness | dashboard 10m | snapshot older than 10m is stale, fix same cycle |

### Quota (quota-safe)
PAT budget 4000/h total with 1000 reserve: dispatcher 600/h, tracker
400/h, status 300/h, dashboard 600/h, coordinator 300/h, agents 1800/h.
Content writes <=400/h and <=60/min, internal concurrency <=20. One
shared dashboard export per 10m reused by dispatcher/tracker/status/
dashboard; ETag conditional GETs; paginate once, filter locally; batch
label/comment writes; dedupe by fingerprint before creating anything.
Remaining below 1000 warns; below 500 non-essential calls stop; a
403/429 rate limit is a hard stop for that provider in that task (queue
locally, report queued-not-applied, resume after retry-after/reset).
Unknown remaining stays unknown, never assumed full.
