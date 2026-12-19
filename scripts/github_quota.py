#!/usr/bin/env python3
"""GitHub API quota guardrails for the Chilly software factory.

Pure logic only: no network, no file I/O, no GitHub API calls, no secrets.
Callers (coordinator, dispatcher, dashboard sync, agents) feed in the
``x-ratelimit-*`` headers they already received and their own recent-request
ledger, and this module decides: allow, defer, or stop — and how long to
back off, whether a cached answer is still fresh, and how to batch/dedupe.

Budgets (see docs/GITHUB-QUOTA.md for rationale):
    4000  requests/hour factory-wide   (of the 5000/hour authenticated core
                                        limit; 1000/hour stays in reserve)
     400  requests/hour per agent/role (no single agent can starve the rest)
      60  requests/minute factory-wide (burst ceiling, ~1/second smoothed)
      20  requests per poll/batch cycle per agent
     600s cache TTL (10 minutes) + conditional requests (ETag / If-Modified-Since)
     500  remaining = hard stop for polling and all non-essential traffic

Event-driven first: webhooks / workflow events are the primary signal.
Polling is only a slow fallback (15 min healthy, slower as quota falls,
never below the stop threshold). See docs/GITHUB-QUOTA.md.
"""
from __future__ import annotations

from dataclasses import dataclass, replace
from typing import Any, Iterable, Mapping, Optional, Sequence
from urllib.parse import urlsplit

PRIORITIES = ("background", "normal", "essential")


@dataclass(frozen=True)
class Budgets:
    hourly_total: int = 4000
    hourly_per_agent: int = 400
    per_minute_total: int = 60
    per_cycle_per_agent: int = 20
    cache_ttl_s: int = 600
    stop_below_remaining: int = 500
    critical_below_remaining: int = 1000
    warn_below_remaining: int = 1500


DEFAULT_BUDGETS = Budgets()


@dataclass(frozen=True)
class RateLimit:
    limit: Optional[int] = None
    remaining: Optional[int] = None
    used: Optional[int] = None
    reset_epoch: Optional[int] = None
    resource: Optional[str] = None


@dataclass(frozen=True)
class Decision:
    allowed: bool
    action: str  # "allow" | "defer" | "stop"
    reason: str
    alert: str  # "ok" | "warn" | "critical" | "stop" | "unknown"


@dataclass(frozen=True)
class Forecast:
    minutes_to_stop: Optional[float]
    will_hit_stop_before_reset: bool


# --------------------------------------------------------------------------
# Rate-limit state and alerts
# --------------------------------------------------------------------------

def _as_int(value: Any) -> Optional[int]:
    try:
        return int(str(value).strip())
    except (TypeError, ValueError):
        return None


def parse_rate_limit_headers(headers: Mapping[str, Any]) -> RateLimit:
    """Parse x-ratelimit-* headers (any casing). Garbage/missing -> None.

    Never raises: a malformed header must degrade to 'unknown', and unknown
    quota is treated conservatively by evaluate_request(), never as plenty.
    """
    lowered = {str(k).lower(): v for k, v in (headers or {}).items()}
    return RateLimit(
        limit=_as_int(lowered.get("x-ratelimit-limit")),
        remaining=_as_int(lowered.get("x-ratelimit-remaining")),
        used=_as_int(lowered.get("x-ratelimit-used")),
        reset_epoch=_as_int(lowered.get("x-ratelimit-reset")),
        resource=(str(lowered["x-ratelimit-resource"])
                  if lowered.get("x-ratelimit-resource") else None),
    )


def alert_level(remaining: Optional[int],
                budgets: Budgets = DEFAULT_BUDGETS) -> str:
    if remaining is None:
        return "unknown"
    if remaining < budgets.stop_below_remaining:
        return "stop"
    if remaining < budgets.critical_below_remaining:
        return "critical"
    if remaining < budgets.warn_below_remaining:
        return "warn"
    return "ok"


def should_stop(remaining: Optional[int],
                budgets: Budgets = DEFAULT_BUDGETS) -> bool:
    """Hard stop line: remaining < 500 (500 itself is critical, not stop)."""
    return remaining is not None and remaining < budgets.stop_below_remaining


def evaluate_request(remaining: Optional[int], priority: str = "normal",
                     budgets: Budgets = DEFAULT_BUDGETS) -> Decision:
    """Decide one request from the last known remaining quota.

    - remaining < 500 ("stop"): polling/background and normal traffic stop.
      Only essential traffic (merge, deploy, incident response) may proceed,
      and it must raise the stop alert so a human/coordinator sees it.
    - remaining < 1000 ("critical"): background polling stops.
    - remaining unknown: background defers (never poll blind); normal and
      essential may proceed once to learn the real state from response
      headers — that response must then be recorded and shared.
    """
    if priority not in PRIORITIES:
        raise ValueError(f"priority must be one of {PRIORITIES}, got {priority!r}")
    level = alert_level(remaining, budgets)
    if level == "unknown":
        if priority == "background":
            return Decision(False, "defer",
                            "quota unknown: do not poll blind", level)
        return Decision(True, "allow",
                        "quota unknown: single probe, record headers", level)
    if level == "stop" and priority != "essential":
        return Decision(False, "stop",
                        f"remaining {remaining} < {budgets.stop_below_remaining}: "
                        "polling and non-essential traffic stopped until reset",
                        level)
    if level == "critical" and priority == "background":
        return Decision(False, "defer",
                        f"remaining {remaining} < "
                        f"{budgets.critical_below_remaining}: background polling "
                        "deferred, event-driven only", level)
    return Decision(True, "allow", f"remaining {remaining} ({level})", level)


# --------------------------------------------------------------------------
# Sliding-window budgets: 4000/hour, 400/agent/hour, 60/minute, 20/cycle
# --------------------------------------------------------------------------

def check_budgets(events: Iterable[tuple[float, str]], *, agent: str,
                  now: float, cycle_used: int = 0,
                  budgets: Budgets = DEFAULT_BUDGETS) -> Decision:
    """Check a prospective request against the factory budgets.

    ``events`` is the caller's ledger of (epoch_seconds, agent) for requests
    already made. This function does not mutate it; the caller appends on
    allow. Windows are sliding, not clock-aligned, so a burst cannot hide
    across an hour boundary.
    """
    ev = list(events)
    hour = [e for e in ev if now - e[0] < 3600]
    minute = [e for e in ev if now - e[0] < 60]
    checks = [
        ("per_cycle_per_agent", cycle_used, budgets.per_cycle_per_agent),
        ("per_minute_total", len(minute), budgets.per_minute_total),
        ("hourly_per_agent",
         sum(1 for _, a in hour if a == agent), budgets.hourly_per_agent),
        ("hourly_total", len(hour), budgets.hourly_total),
    ]
    for name, used, cap in checks:
        if used >= cap:
            return Decision(False, "defer",
                            f"{name} budget exhausted: {used}/{cap}", "warn")
    return Decision(True, "allow",
                    f"within budgets (hour {len(hour)}/{budgets.hourly_total}, "
                    f"minute {len(minute)}/{budgets.per_minute_total})", "ok")


# --------------------------------------------------------------------------
# Cache (10 minutes) and conditional requests
# --------------------------------------------------------------------------

@dataclass(frozen=True)
class CacheEntry:
    key: str
    stored_at: float
    etag: Optional[str] = None
    last_modified: Optional[str] = None
    payload: Any = None

    def is_fresh(self, now: float,
                 budgets: Budgets = DEFAULT_BUDGETS) -> bool:
        """Fresh strictly inside the 10-minute TTL; at exactly TTL, stale."""
        return 0 <= (now - self.stored_at) < budgets.cache_ttl_s


def conditional_headers(entry: CacheEntry) -> dict[str, str]:
    """Validators for a conditional revalidation request.

    Send these when a cache entry is stale. An authenticated 304 response
    does not count against the primary rate limit, so revalidation is
    near-free compared with an unconditional GET — but it is still a
    request, so it still goes through dedup and the per-cycle budget.
    """
    headers: dict[str, str] = {}
    if entry.etag:
        headers["If-None-Match"] = entry.etag
    if entry.last_modified:
        headers["If-Modified-Since"] = entry.last_modified
    return headers


def refresh_on_304(entry: CacheEntry, now: float) -> CacheEntry:
    """On 304 Not Modified: keep payload/validators, restart the TTL."""
    return replace(entry, stored_at=now)


# --------------------------------------------------------------------------
# Dedup and batching
# --------------------------------------------------------------------------

def dedup_key(method: str, url: str,
              params: Optional[Mapping[str, Any]] = None) -> str:
    """Canonical key for in-flight / same-cycle dedup.

    Query-parameter order does not matter. Credentials never enter the key:
    only method, path, and sorted params are used (no headers at all).
    """
    path = urlsplit(url).path if "://" in url else url.split("?", 1)[0]
    pairs = sorted((str(k), str(v)) for k, v in (params or {}).items())
    query = "&".join(f"{k}={v}" for k, v in pairs)
    return f"{method.upper()} {path}" + (f"?{query}" if query else "")


def dedupe_requests(
        requests: Sequence[tuple[str, str, Mapping[str, Any]]]
) -> list[tuple[str, str, Mapping[str, Any]]]:
    """Drop duplicate (method, url, params), keeping first occurrence order.

    Ten agents asking for the same issue list in one cycle become one
    request whose result is shared — the single biggest polling saving.
    """
    seen: set[str] = set()
    out = []
    for method, url, params in requests:
        key = dedup_key(method, url, params)
        if key not in seen:
            seen.add(key)
            out.append((method, url, params))
    return out


def plan_batches(items: Iterable[Any], batch_size: int = 50) -> list[list[Any]]:
    """Dedupe (order-preserving) then chunk for batched lookups.

    Prefer one GraphQL query with aliased/nodes() lookups, or one REST list
    call with per_page=100, over N single-item GETs. Default chunk 50 keeps
    one batch well inside the 20-requests-per-cycle budget even with
    retries; callers may pass a smaller size for expensive queries.
    """
    if batch_size < 1:
        raise ValueError("batch_size must be >= 1")
    unique = list(dict.fromkeys(items))
    return [unique[i:i + batch_size]
            for i in range(0, len(unique), batch_size)]


def capped_per_page(requested: int) -> int:
    """GitHub list endpoints cap per_page at 100; ask for the cap, not 30.

    One page of 100 replaces up to four default pages of 30 for the same
    data — same quota cost, fewer requests, fewer pagination round-trips.
    """
    return max(1, min(int(requested), 100))


# --------------------------------------------------------------------------
# Backoff
# --------------------------------------------------------------------------

def backoff_delay(attempt: int, *, base_s: float = 2.0, cap_s: float = 300.0,
                  jitter_fraction: float = 0.0,
                  retry_after_s: Optional[float] = None,
                  reset_epoch: Optional[float] = None,
                  now: Optional[float] = None) -> float:
    """Exponential backoff with a hard floor from server signals.

    delay = min(cap, base * 2**attempt) * (1 + jitter_fraction), then raised
    to at least Retry-After and at least (x-ratelimit-reset - now) when the
    server supplied them. Server signals always win over our schedule, and
    they are not capped by cap_s: if GitHub says wait until reset, wait.
    Jitter is injected (callers pass random.uniform(0, 0.5)) so this stays
    pure and deterministic under test.
    """
    if attempt < 0:
        raise ValueError("attempt must be >= 0")
    if not 0.0 <= jitter_fraction <= 1.0:
        raise ValueError("jitter_fraction must be within [0, 1]")
    delay = min(cap_s, base_s * (2 ** attempt)) * (1.0 + jitter_fraction)
    if retry_after_s is not None:
        delay = max(delay, float(retry_after_s))
    if reset_epoch is not None and now is not None:
        delay = max(delay, float(reset_epoch) - float(now))
    return max(delay, 0.0)


# --------------------------------------------------------------------------
# Event-driven polling fallback and burn forecast
# --------------------------------------------------------------------------

def recommended_poll_interval_s(remaining: Optional[int],
                                budgets: Budgets = DEFAULT_BUDGETS
                                ) -> Optional[int]:
    """Fallback poll interval when no event source covers a signal.

    Events/webhooks are primary; this is the safety net only:
    healthy 15 min, warn 30 min, critical 60 min, stop/unknown = no polling
    (None). Never poll on a seconds-scale timer against the GitHub API.
    Add per-agent jitter (+/-20%) at the call site so agents do not align.
    """
    level = alert_level(remaining, budgets)
    return {"ok": 900, "warn": 1800, "critical": 3600}.get(level)


def forecast(remaining: int, burn_per_min: float, *, now: float,
             reset_epoch: Optional[float],
             budgets: Budgets = DEFAULT_BUDGETS) -> Forecast:
    """Minutes until the stop threshold at the current burn rate.

    Lets the coordinator alert *before* the wall: if the stop line will be
    hit before reset, shed background load now instead of at 499.
    """
    headroom = remaining - budgets.stop_below_remaining
    if burn_per_min <= 0:
        return Forecast(None, False)
    minutes = max(headroom, 0) / burn_per_min
    will_hit = (reset_epoch is not None
                and now + minutes * 60 < reset_epoch)
    return Forecast(minutes, will_hit)


# --------------------------------------------------------------------------
# Request classification
# --------------------------------------------------------------------------

_BACKGROUND_GET_SUFFIXES = (
    "/actions/runs", "/actions/jobs", "/check-runs", "/check-suites",
    "/issues", "/pulls", "/commits", "/events", "/notifications",
)
_ESSENTIAL_MARKERS = ("/merge", "/deployments", "/dispatches", "/releases")


def classify_request(method: str, path: str) -> str:
    """Default priority for a request; callers may override with context.

    Read-only list/status polling is background (first to shed). Merges,
    deployments, workflow dispatch and releases are essential (last to
    shed, allowed even below the stop line with an alert). Other writes
    and single-item reads are normal.
    """
    m = method.upper()
    p = path.split("?", 1)[0].rstrip("/")
    if any(marker in p for marker in _ESSENTIAL_MARKERS):
        return "essential"
    if m == "GET" and any(p.endswith(s) for s in _BACKGROUND_GET_SUFFIXES):
        return "background"
    return "normal"


if __name__ == "__main__":  # pragma: no cover - manual smoke demo, no network
    print("budgets:", DEFAULT_BUDGETS)
    for remaining in (4000, 1499, 999, 499):
        print(remaining, alert_level(remaining),
              "poll:", recommended_poll_interval_s(remaining),
              "background:", evaluate_request(remaining, "background").action)
