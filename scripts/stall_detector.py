#!/usr/bin/env python3
"""Controlled stall detector for the Chilly software factory.

Pure deterministic logic: no network, no file I/O, no GitHub calls, no
secrets. Callers (watchdog 60s, dispatcher 5m, dashboard sync) feed a
snapshot dict; this returns findings, each with severity, owner, the named
recovery action and its service-level target. A healthy snapshot returns
an empty list. Malformed input degrades to findings/empty, never a crash:
a detector that crashes on bad state is itself a stall.

Thresholds are the factory service levels already in force:
idle >60s (SPEC-033 watchdog), acknowledgement +15m and verdict +1h
(SPEC-055), dashboard stale >10m, caps active9 build3 validation3 ready6
design2 staging2, quota low <1000 and hard stop <500 (scripts/github_quota.py).
Exactly at a threshold is not a breach; one unit past it is.
Live chilly.red stays parked and provisioning dry-run stays ON; nothing
here touches either.
"""
from __future__ import annotations
import json, sys

THRESHOLDS = {
    "idle_s": 60,
    "heartbeat_stale_s": 180,       # 3 missed 60s watchdog cycles, lease held
    "ack_s": 900,                   # pickup/ack due +15m
    "dashboard_stale_s": 600,       # >10m
    "runner_queue_s": 900,          # queued >15m with no steps
    "quota_low_below": 1000,
    "quota_stop_below": 500,
}
CAPS = {"active": 9, "build": 3, "validation": 3, "ready": 6,
        "design": 2, "staging": 2}

# code -> (severity, owner, recovery_action, recovery_sla_s)
RULES = {
    "IDLE_AGENT": ("P2", "coordinator",
                   "spawn highest-severity ready lane work and lease it", 300),
    "CAPS_BREACH": ("P1", "coordinator",
                    "park excess active work back to ready queue, defects first", 900),
    "ACK_MISSED": ("P1", "pull-dispatcher",
                   "spawn unacked next owners in parallel and escalate to coordinator", 300),
    "HEARTBEAT_STALE": ("P1", "coordinator",
                        "probe lane, reallocate work if lease holder is dead", 900),
    "DASHBOARD_STALE": ("P2", "cicd-devsecops",
                        "rerun dashboard sync same cycle and label figures stale until fresh", 600),
    "VALIDATOR_MISSING": ("P1", "pull-dispatcher",
                          "spawn missing validator slice; item cannot pass without it", 900),
    "VALIDATOR_FAIL": ("P1", "coordinator",
                       "route defect to owning lane with failing evidence, fix and retest", 3600),
    "RUNNER_QUEUE_STALE": ("P2", "cicd-devsecops",
                           "check run logs first, cancel superseded runs, verify runner labels", 900),
    "RUNNER_FAILURE": ("P2", "cicd-devsecops",
                       "read failing job log first, classify, fix or rerun once if justified", 3600),
    "RUNNER_ZERO_STEP": ("P1", "cicd-devsecops",
                         "treat as billing/permission block not code failure; check quota and spending limit", 900),
    "QUOTA_LOW": ("P2", "coordinator",
                  "shed background polling, serve dashboard from cache, batch reads", 900),
    "QUOTA_HARD_STOP": ("P1", "coordinator",
                        "stop non-essential API traffic until reset; essential writes only", 300),
}

def _num(v, default=0.0):
    try:
        return default if isinstance(v, bool) else float(v)
    except (TypeError, ValueError):
        return default

def _list(v):
    return v if isinstance(v, list) else []

def _dict(v):
    return v if isinstance(v, dict) else {}

def detect(snapshot):
    """Return a list of stall findings for one snapshot dict."""
    s = _dict(snapshot)
    now = _num(s.get("now"))
    out = []

    def add(code, detail):
        sev, owner, action, sla = RULES[code]
        out.append({"code": code, "severity": sev, "owner": owner,
                    "detail": detail, "recovery_action": action,
                    "recovery_sla_s": sla})

    for lane in _list(s.get("lanes")):
        lane = _dict(lane)
        slug = str(lane.get("slug", "unknown"))
        age = now - _num(lane.get("last_activity"))
        leased = _num(lane.get("lease_until")) > now
        if leased and age > THRESHOLDS["heartbeat_stale_s"]:
            add("HEARTBEAT_STALE", f"{slug} heartbeat {int(age)}s old with active lease")
        elif not leased and age > THRESHOLDS["idle_s"] \
                and str(lane.get("status", "")) != "blocked-external":
            add("IDLE_AGENT", f"{slug} idle {int(age)}s with no lease")

    caps = _dict(s.get("caps"))
    breaches = {k: int(_num(caps.get(k))) for k in CAPS
                if _num(caps.get(k)) > CAPS[k]}
    if breaches:
        add("CAPS_BREACH", f"caps breached {breaches} vs {CAPS}")

    for h in _list(s.get("handoffs")):
        h = _dict(h)
        if not h.get("ack_at") and now - _num(h.get("handoff_at")) > THRESHOLDS["ack_s"]:
            add("ACK_MISSED",
                f"issue {h.get('issue')} unacked {int(now - _num(h.get('handoff_at')))}s, "
                f"next owners {h.get('next_owners')}")

    if s.get("dashboard_updated_at") is not None:
        age = now - _num(s.get("dashboard_updated_at"))
        if age > THRESHOLDS["dashboard_stale_s"]:
            add("DASHBOARD_STALE", f"dashboard {int(age)}s old (>10m)")

    for v in _list(s.get("validators")):
        v = _dict(v)
        verdicts = _dict(v.get("verdicts"))
        for req in _list(v.get("required")):
            verdict = str(verdicts.get(req, "")).upper()
            if verdict == "FAIL":
                add("VALIDATOR_FAIL", f"issue {v.get('issue')} validator {req} FAIL")
            elif verdict != "PASS" and now > _num(v.get("verdict_due_at"), now + 1):
                add("VALIDATOR_MISSING",
                    f"issue {v.get('issue')} validator {req} verdict missing past due")

    for r in _list(s.get("runner_runs")):
        r = _dict(r)
        status = str(r.get("status", ""))
        conclusion = str(r.get("conclusion") or "")
        steps = int(_num(r.get("steps")))
        if status == "queued" and now - _num(r.get("queued_at")) > THRESHOLDS["runner_queue_s"]:
            add("RUNNER_QUEUE_STALE",
                f"run {r.get('id')} queued {int(now - _num(r.get('queued_at')))}s")
        if status == "completed" and conclusion == "failure":
            if steps == 0:
                add("RUNNER_ZERO_STEP", f"run {r.get('id')} failed with zero steps")
            else:
                add("RUNNER_FAILURE", f"run {r.get('id')} failed after {steps} steps")

    quota = _dict(s.get("quota"))
    if quota.get("remaining") is not None:
        remaining = _num(quota.get("remaining"))
        if remaining < THRESHOLDS["quota_stop_below"] or _num(quota.get("hard_stop_until")) > now:
            add("QUOTA_HARD_STOP", f"quota remaining {int(remaining)}, hard stop active")
        elif remaining < THRESHOLDS["quota_low_below"]:
            add("QUOTA_LOW", f"quota remaining {int(remaining)} (<1000)")

    return out

if __name__ == "__main__":
    snap = json.load(sys.stdin) if not sys.stdin.isatty() else {}
    findings = detect(snap)
    print(json.dumps({"healthy": not findings, "findings": findings}, indent=1))
    sys.exit(1 if findings else 0)
