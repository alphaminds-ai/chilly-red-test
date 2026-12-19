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
