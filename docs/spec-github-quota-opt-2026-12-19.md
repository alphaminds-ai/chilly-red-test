# Spec: GitHub quota optimisation guardrails (2026-12-19)

## Purpose

Stop factory agents from exhausting the GitHub API quota with duplicated,
short-interval polling, so merges, deploys and incident response are never
blocked waiting for a rate-limit reset. Prepared locally as a PR payload
while quota is under a hard stop: **no GitHub API calls were made to
prepare this change.**

## Scope

In scope (this payload):

- `scripts/github_quota.py` — pure-logic guardrails. No network, no file
  I/O, no secrets, standard library only, deterministic (time and jitter
  are injected by callers).
- `tests/test_github_quota.py` — 36 `unittest` tests covering every rule
  below. Run: `python3 -m unittest discover -s tests -v`.
- `docs/GITHUB-QUOTA.md` — operating guidance for all agents.

Out of scope (follow-ups, each needing its own change):

- Wiring callers (coordinator, dispatcher, dashboard sync) to actually
  consult these functions and maintain the shared request ledger/snapshot.
  This payload defines the rules and the decision logic; it does not by
  itself change any running loop's behaviour.
- Webhook receiver infrastructure for event-driven signals.
- GitHub Actions minutes optimisation (a separate budget).
- Any change to tokens, permissions, or repository settings.

## Rules (acceptance criteria)

1. Budgets: 4,000 requests/hour factory-wide; 400/hour per agent;
   60/minute factory-wide; 20 per poll/batch cycle per agent. Sliding
   windows. (`DEFAULT_BUDGETS`, `check_budgets`)
2. Cache TTL 600 s (10 minutes); stale entries revalidate conditionally
   with ETag / Last-Modified; 304 refreshes freshness without a new
   payload. (`CacheEntry`, `conditional_headers`, `refresh_on_304`)
3. Dedup: same method + path + params (order-insensitive, credential-free
   key) collapses to one request per cycle. (`dedup_key`, `dedupe_requests`)
4. Batch: ID lookups dedupe and chunk (default 50); list calls use
   `per_page` capped at 100. (`plan_batches`, `capped_per_page`)
5. Backoff: exponential 2 s → 300 s cap with injected jitter, floored by
   `Retry-After` and by `x-ratelimit-reset − now`; server floors uncapped.
   (`backoff_delay`)
6. Alerts: `ok` ≥1,500 remaining; `warn` <1,500; `critical` <1,000
   (background polling stops); **`stop` <500: all polling and
   non-essential traffic stops until reset**, essential traffic only and
   alerted. Unknown quota defers background work. (`alert_level`,
   `should_stop`, `evaluate_request`)
7. Event-driven first: fallback polling only, at 15/30/60 minutes for
   ok/warn/critical, and no polling at stop/unknown.
   (`recommended_poll_interval_s`)
8. Forecast minutes-to-stop at current burn rate so load is shed before
   the wall. (`forecast`)
9. Request classification defaults: list/status GETs = background;
   merge/deploy/dispatch/release = essential; else normal.
   (`classify_request`)
10. Header parsing never raises; missing/garbage `x-ratelimit-*` values
    degrade to unknown, never to plenty. (`parse_rate_limit_headers`)

## Evidence

- TDD: tests written first, red run recorded in `evidence/tdd-red.log`
  (module missing), then implementation, green run in
  `evidence/tdd-green.log`: **36 tests, OK** (Python 3.12.3, local).
- One test was corrected during development (hourly-total test initially
  also tripped the per-minute cap; events are now spread across the hour
  so each cap is tested in isolation). No production logic changed for it.
- No GitHub API, `gh`, or network call was made for this payload.

## Risks and open questions

- Budgets assume one shared token with a 5,000/hour core limit. If the
  factory moves to per-agent tokens or a GitHub App (higher limits), the
  numbers should be revisited — they are constants in one place
  (`Budgets`) for exactly that reason.
- Until callers are wired (follow-up), these guardrails are advisory.
  The PR description must say so plainly; do not claim quota is "fixed"
  on merge.
- GraphQL points and search limits are documented but not modelled in
  code; add them when a caller actually uses those APIs heavily.

## Rollout

1. When quota resets, commit this payload via the organisation CLI
   (see `README-PR.md` in the payload root) on a feature branch, open a
   PR, let hosted checks run. Do not push to a live/deprecated branch.
2. Merge only on green checks. Then wire the coordinator poller first
   (single-poller snapshot), then dispatcher/dashboard, measuring
   requests/hour per agent before and after.
3. Success measure: background polling ≤ 10% of hourly quota in steady
   state, zero stop-line hits caused by polling, cache/304 hit rate
   reported in the coordinator status.
