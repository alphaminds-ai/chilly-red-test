# SPEC-063 Watchdog trigger logging and recovery proof

Problem: triggers existed (60s hook, 5m dispatcher, tracker/status/dashboard
crons, GitHub events) but nothing proved they fired. On 2026-12-19 the
dispatcher last succeeded 08:21 Asia/Dubai with a run still running and one
queued, and no count/last-trigger surface showed it. Assignment or a created
schedule is not execution; a logged trigger with count and last_trigger is.

## Sources (deterministic registry, scripts/trigger_log.py)
- hook:chilly-idle-watchdog, expected 60s (idle >60s backstop wake)
- cron:chilly-pull-dispatcher-5m, expected 300s (In Review pull)
- cron:notion-linear-tracker-247, expected 1800s (tracker)
- cron:chilly-status-30min, expected 1800s (status)
- cron:chilly-devsecops-refresh-30m, expected 480s (dashboard; actual 8m cadence despite the name)
- github:workflow-run, github:pull-request, github:issue-handoff (event-driven)

## Acceptance (Given/When/Then, test tests/agents/test_trigger_log.py)
- Given a trigger, when recorded, then one JSONL row carries source, result,
  at, detection_ms and a capped detail; unknown source/result and
  secret-bearing detail are rejected with nothing appended (no secrets).
- Given the log, when summary runs, then every source reports count,
  last_trigger_at, last_result, age, expected interval, stale (age over two
  intervals, or never fired), detection_ms of the last trigger and
  recovery_ms (previous gap beyond the expected interval, in ms).
- Given zero triggers for a source, then count 0, last_trigger null and
  stale true are shown honestly, never hidden or backfilled.
- Given hook JSONL, cron status JSON or a GitHub runs export, when imported,
  then rows are added once only (dedupe on source+at+result).
- Given the log plus a runs export, when header runs, then the dashboard header
  payload carries generatedAt, per-source trigger proof, staleSources
  and runner metrics (runs, succeeded, failed, avgDurationMs, lastConclusion);
  missing runner data is labelled unknown, not zero.
- Handover: HANDOFF comment names next owners qa-playwright,
  pentest-security, defect-hunter; no merge without their verdicts.
- Guardrails: quota first (org CLI), CLI>MCP>browser, live parked, dry-run ON.
- Given bearer/token-shaped detail, an unvalidated import field, a future
  timestamp or a negative detection_ms, when record/import runs, then the
  central validator refuses it and nothing secret-shaped is stored; given
  a malformed log row (valid source, missing timestamp), summary skips it
  without crashing. Synthetic secret shapes only in tests.
