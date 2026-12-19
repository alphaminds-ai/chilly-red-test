# GitHub API quota: how the factory stays inside it

Status: proposed 2026-12-19. Pure-logic guardrails live in
`scripts/github_quota.py` (no network, no secrets); tests in
`tests/test_github_quota.py`. This document is the operating rule every
agent, coordinator loop, dispatcher and dashboard sync follows.

## The problem in one line

GitHub's authenticated core limit is 5,000 requests per hour per token.
Many agents polling the same endpoints on short timers burn that quota on
answers that have not changed, then real work (merges, deploys, incident
response) is blocked until reset. A 403/429 rate-limit response is a hard
stop for that provider in the current task: do not retry around it, do not
switch endpoints to keep going, and do not spawn another agent to ask again.

Note: GitHub Actions minutes are a separate budget from API quota. Saving
API requests does not save Actions minutes, and vice versa. Track both.

## Budgets

| Budget | Limit | Why |
|---|---|---|
| Factory-wide | **4,000 requests/hour** | Leaves 1,000/hour of the 5,000 core limit in reserve for humans and emergencies. |
| Per agent / role | **400 requests/hour** | No single looping agent can starve the other eight. Ten agents at cap exactly fill the factory budget, so the factory cap still binds first in practice. |
| Burst | **60 requests/minute factory-wide** | Smooths spikes to about one request per second; secondary rate limits punish bursts well before the hourly cap. |
| Per poll/batch cycle | **20 requests per agent per cycle** | One cycle must be a bounded, reviewable unit of work, not an unbounded sweep. Need more? Split into cycles and re-check quota between them. |
| Cache TTL | **10 minutes (600 s)** | Issue/PR/run lists rarely change meaningfully faster than this for coordination purposes. Events (below) cover the fast path. |
| Hard stop | **Stop below 500 remaining** | See alerts. 500 is the floor that keeps essential work possible until reset. |

Windows are sliding, not clock-aligned, so a burst cannot hide across an
hour boundary. `check_budgets()` in `scripts/github_quota.py` enforces all
four caps against the caller's request ledger.

## Event-driven first, polling last

Polling is the fallback, never the primary signal.

1. **Prefer events.** Repository webhooks and workflow events
   (`workflow_run`, `check_suite`, `pull_request`, `issues`, `push`) tell us
   something changed without spending quota asking. Where a webhook cannot
   reach us, the workflow itself can write its result where the coordinator
   already reads (an artifact, a committed status file, a job summary)
   instead of every agent querying the runs API afterwards.
2. **One poller, many readers.** If polling is unavoidable, exactly one
   owner (the coordinator) polls, caches the snapshot for 10 minutes, and
   every other agent reads the snapshot. Nine agents polling one endpoint
   every 30 seconds cost 1,080 requests/hour for that endpoint alone; one
   poller every 15 minutes costs 4/hour, and conditional revalidation
   (below) makes most of those free.
3. **Slow fallback intervals.** When no event covers a signal:
   healthy quota = poll every 15 minutes, warn = 30 minutes,
   critical = 60 minutes, stop/unknown = do not poll at all.
   Never poll the GitHub API on a seconds-scale timer.
   `recommended_poll_interval_s()` encodes this; add ±20% jitter per agent
   at the call site so timers never align into a burst.
4. **Poll only what changed.** Use `since`/updated-at filters, narrow
   `state`/`status` filters, and stop paginating once results are older
   than the last snapshot. An unchanged answer should cost at most one
   conditional request.

## Cache for 10 minutes, then revalidate conditionally

- Serve list/status answers from cache for 600 seconds (`CacheEntry.is_fresh`).
- When stale, revalidate with `If-None-Match` (ETag) and/or
  `If-Modified-Since` (`conditional_headers()`). An authenticated
  `304 Not Modified` does not count against the primary rate limit.
- On 304, keep the payload and restart the TTL (`refresh_on_304()`).
- A 304 still costs a round-trip and counts toward the 20-per-cycle budget
  and secondary limits, so conditional requests complement caching and
  dedup; they do not replace them.
- Never cache credentials, and never put a token in a cache key, a dedup
  key, a URL, or a log line. Keys are method + path + sorted params only.

## Batch and dedup before spending

- **Dedup first.** Collect a cycle's requests, drop duplicates with
  `dedupe_requests()` (query-parameter order does not matter), share the
  single result with every requester. Same endpoint + same params in one
  cycle = one request, however many agents asked.
- **Batch lookups.** Prefer one list call with `per_page=100`
  (`capped_per_page()`; GitHub caps at 100, the default 30 wastes pages)
  or one GraphQL query using `nodes()`/aliases over N single-item GETs.
  `plan_batches()` dedupes and chunks IDs (default 50 per batch).
- **GraphQL is not free.** It has its own points budget; a batched query
  still costs points based on the objects it touches. Batch to reduce
  round-trips and duplicated work, request only the fields needed, and
  read the returned rate-limit cost where available.
- **Search is separate and smaller.** Code/issue search endpoints have
  their own, much lower limits. Never use search as a polling mechanism;
  list with filters instead.

## Priorities: what gets shed first

`classify_request()` gives defaults; callers may override with context.

| Priority | Examples | Shed when |
|---|---|---|
| `background` | List/status polling: runs, jobs, check-runs, issues, PRs, commits, notifications | Critical (<1,000) and stop (<500); also deferred when quota is unknown — never poll blind. |
| `normal` | Single-item reads, comments, labels, ordinary writes | Stop (<500). |
| `essential` | Merge, deployment, workflow dispatch, release, incident response | Never shed by quota logic, but below 500 it must raise the stop alert so the spend is visible. |

## Alerts and the hard stop

| Remaining | Level | Behaviour |
|---|---|---|
| ≥ 1,500 | `ok` | Normal operation, 15-minute fallback polling. |
| 1,000–1,499 | `warn` | Alert the coordinator; fallback polling slows to 30 minutes; look for the top spender. |
| 500–999 | `critical` | Alert; background polling stops (event-driven only); fallback 60 minutes for normal checks. |
| **< 500** | **`stop`** | **Hard stop: all polling and non-essential traffic stops until reset.** Essential traffic only, each use alerted. No new sweeps, no "just one more check". |
| unknown | `unknown` | Background defers. One normal/essential probe may proceed to learn the real state from response headers; record and share those headers immediately. |

Alert on the forecast, not just the wall: `forecast()` projects minutes
until the 500 stop line at the current burn rate. If the stop line will be
hit before `x-ratelimit-reset`, shed background load at `warn`, not at 499.

Every response's `x-ratelimit-limit / -remaining / -used / -reset /
-resource` headers are recorded (`parse_rate_limit_headers()`) and shared
with the coordinator snapshot, so the next agent decides from facts, not
from its own guess. Malformed or missing headers degrade to `unknown`,
never to "plenty".

## Backoff: server signals win

On 403/429 or any rate-limit response, that is a hard stop for the current
task (see top). For the *next* scheduled cycle, `backoff_delay()` computes:

- exponential growth: 2 s, 4 s, 8 s, … capped at 300 s, plus injected
  jitter (callers pass `random.uniform(0, 0.5)`) so agents do not retry in
  lockstep;
- raised to at least `Retry-After` when the server sends it;
- raised to at least `x-ratelimit-reset − now` when remaining is exhausted.
  Server floors are not capped by the 300 s cap: if GitHub says wait until
  reset, wait until reset.

Never retry a rate-limited request in a tight loop, never rotate tokens to
evade a limit, and never move the same polling to a different endpoint or
agent to get around a stop.

## Worked example

Nine agents each polling open PRs and workflow runs every 30 seconds:
9 agents × 2 endpoints × 120/hour = **2,160 requests/hour** — over half
the factory budget, before any real work, for answers that mostly say
"nothing changed".

Event-driven plus one cached poller: webhook/workflow events for changes,
one coordinator snapshot refreshed at most every 10 minutes with
conditional revalidation = **≤ 6 requests/hour**, most returning 304.
That is the difference between quota as a recurring blocker and quota as a
non-issue.

## Caller checklist

1. Can an event or an existing snapshot answer this? If yes, spend nothing.
2. Is there a fresh (<10 min) cache entry? Serve it.
3. Dedup the cycle's requests; batch IDs; `per_page=100` on lists.
4. Check `evaluate_request(remaining, priority)` and `check_budgets(...)`.
   Respect `defer` and `stop`; do not argue with them locally.
5. Send conditional headers when revalidating a stale entry.
6. Record `x-ratelimit-*` from every response; share with the snapshot.
7. On 403/429: stop, report remaining/reset, schedule after backoff.
8. Log counts (requests per agent per hour, cache hit rate, 304 rate,
   top endpoints) so the next quota review uses evidence, not vibes.
