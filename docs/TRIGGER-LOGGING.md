# Trigger logging (SPEC-063) — count, last trigger, detection, recovery

Deterministic proof that factory triggers fire, replacing "the schedule
exists" with logged evidence. Log: `$CHILLY_TRIGGER_LOG` or
`~/workspace/chilly-factory/trigger-log.jsonl`, append-only, flock-guarded,
allowlisted fields only (source, result, at, detection_ms, detail capped at
120 chars). no secrets: secret-bearing detail, unknown source and unknown
result are rejected and nothing is appended.

## Sources and expected cadence
| source | expected |
|---|---|
| hook:chilly-idle-watchdog | 60s |
| cron:chilly-pull-dispatcher-5m | 300s |
| cron:notion-linear-tracker-247 | 1800s |
| cron:chilly-status-30min | 1800s |
| cron:chilly-devsecops-refresh-30m | 480s (dashboard, actual 8m) |
| github:workflow-run / github:pull-request / github:issue-handoff | event |

## Commands
```text
python3 scripts/trigger_log.py record --source hook:chilly-idle-watchdog --result wake --detection-ms 500 --detail "idle=15 wake=1"
python3 scripts/trigger_log.py import-hook-log --file ~/hooks/logs/chilly-idle-watchdog.jsonl
python3 scripts/trigger_log.py import-cron-status --file cron-status.json
python3 scripts/trigger_log.py import-github-runs --file dashboard-export.json
python3 scripts/trigger_log.py summary
python3 scripts/trigger_log.py header --runs-file dashboard-export.json
```
Imports dedupe on source+at+result, so re-importing is safe. The hook script
records each 60s poll; dispatcher/tracker/status/dashboard crons record at
run start; GitHub triggers record from the quota-safe dashboard export.

## Reading the proof
Per source: count, last_trigger_at, last_result, age_secs,
expected_interval_secs, stale (age over two intervals or never fired),
detection_ms (last trigger detection/execution latency) and recovery_ms
(previous gap beyond the expected interval before cadence recovered).
Count 0 with last_trigger null is honest unknown, never backfilled.
A stale source is a same-cycle defect: check logs first, repair, and the
next logged trigger is the recovery evidence (recovery_ms quantifies it).

## Dashboard header
`header` emits the dashboard header payload: generatedAt, triggers,
triggerTotal, staleSources and runner metrics (runs, succeeded, failed,
avgDurationMs, lastConclusion). Runner metrics come from the GitHub runs
export; absent data is labelled unknown, not zero. The dashboard header
shows trigger count/last trigger per source next to runner metrics so a
silent trigger is visible in the founder view, not buried in logs.

Handover: HANDOFF with next owners qa-playwright + pentest-security +
defect-hunter, verdicts before merge. live parked, dry-run ON, quota first.

Validation is centralised in `validate_record` and applied identically to
`record`, every import path (hook payload, cron counts, GitHub workflow
name) and rows read back from the log: bearer/token-shaped detail
(including keyword-then-value, known token prefixes and JWT shape),
future timestamps (beyond 300s clock skew), negative or non-finite
detection_ms and unvalidated import fields are refused and never stored
or echoed. Malformed pre-existing rows (for example a valid source with
a missing timestamp) are skipped on read, so summary/header never crash
on them. Tests use synthetic secret shapes only.
