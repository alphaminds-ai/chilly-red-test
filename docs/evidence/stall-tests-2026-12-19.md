# Controlled stall tests evidence — 2026-12-19

Deterministic fixtures only. No real agent, runner, dashboard or quota was
stalled or harmed. Each fault was injected into a healthy snapshot, polled
on its production cadence at worst-case phase (fault lands one second after
a poll), then the named recovery was applied to the fixture and the finding
had to clear within one cadence. Test first: the suite failed red with
`ModuleNotFoundError: stall_detector` before the detector existed, then
passed green. Run: `python3 tests/agents/test_stall_detector.py`.

| Scenario | Code | Cadence (s) | Detection (s) | Recovery clear (s) | Severity | Owner | Recovery SLA (s) | Result |
|---|---|---:|---:|---:|---|---|---:|---|
| idle_agent | IDLE_AGENT | 60 | 59 | 59 | P2 | coordinator | 300 | PASS |
| caps_breach | CAPS_BREACH | 300 | 299 | 299 | P1 | coordinator | 900 | PASS |
| ack_missed | ACK_MISSED | 300 | 299 | 299 | P1 | pull-dispatcher | 300 | PASS |
| heartbeat_stale | HEARTBEAT_STALE | 60 | 59 | 59 | P1 | coordinator | 900 | PASS |
| dashboard_stale_gt10m | DASHBOARD_STALE | 300 | 299 | 299 | P2 | cicd-devsecops | 600 | PASS |
| validator_missing | VALIDATOR_MISSING | 300 | 299 | 299 | P1 | pull-dispatcher | 900 | PASS |
| validator_fail | VALIDATOR_FAIL | 300 | 299 | 299 | P1 | coordinator | 3600 | PASS |
| runner_queue | RUNNER_QUEUE_STALE | 300 | 299 | 299 | P2 | cicd-devsecops | 900 | PASS |
| runner_failure | RUNNER_FAILURE | 300 | 299 | 299 | P2 | cicd-devsecops | 3600 | PASS |
| runner_zero_step_failure | RUNNER_ZERO_STEP | 300 | 299 | 299 | P1 | cicd-devsecops | 900 | PASS |
| quota_low | QUOTA_LOW | 300 | 299 | 299 | P2 | coordinator | 900 | PASS |
| quota_hard_stop | QUOTA_HARD_STOP | 60 | 59 | 59 | P1 | coordinator | 300 | PASS |

Boundary and malformed-input checks: PASS (exactly at threshold is not a
breach; dashboard 601s is; quota 500 is low not hard stop; caps at limit are
clean; malformed snapshots never crash the detector).

Recovery actions are named per finding in `scripts/stall_detector.py`
(`RULES`): spawn and lease ready work, park excess over caps, spawn unacked
next owners, probe or reallocate a stale lease, rerun dashboard sync and
label stale figures, spawn the missing validator, route a FAIL to the
owning lane, read runner logs first (zero-step means billing or permission
block), shed background polling on low quota, and stop non-essential API
traffic on hard stop.

Quota check before GitHub work in this task: 4,781 of 5,000 remaining, no
hard stop. Live chilly.red parked; provisioning dry-run ON; no secrets.
