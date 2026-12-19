#!/usr/bin/env python3
"""Controlled stall tests: deterministic fixtures only, no real stall harm.

Each scenario injects one fault into a healthy snapshot at t0, polls the
detector on the production cadence for that signal, records detection time,
applies the named recovery to the fixture, and asserts the finding clears
on the next poll (recovery time). No network, no GitHub calls, no secrets.
Run: python3 tests/agents/test_stall_detector.py [--report PATH]
"""
import copy, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "scripts"))
from stall_detector import detect, THRESHOLDS  # noqa: E402

T0 = 1_800_000_000

def healthy(now=T0):
    return {
        "now": now,
        "lanes": [{"slug": "backend", "last_activity": now - 10,
                   "lease_until": now + 1500, "status": "working"}],
        "caps": {"active": 5, "build": 2, "validation": 2, "ready": 4,
                 "design": 1, "staging": 1},
        "handoffs": [{"issue": 1, "handoff_at": now - 60, "ack_at": now - 30,
                      "next_owners": ["qa-playwright"]}],
        "dashboard_updated_at": now - 60,
        "validators": [{"issue": 1, "verdict_due_at": now - 60,
                        "required": ["qa-playwright", "pentest-security"],
                        "verdicts": {"qa-playwright": "PASS",
                                     "pentest-security": "PASS"}}],
        "runner_runs": [{"id": 1, "status": "in_progress", "queued_at": now - 30,
                         "conclusion": None, "steps": 3}],
        "quota": {"remaining": 4781, "hard_stop_until": None},
    }

def codes(snap):
    return {f["code"] for f in detect(snap)}

# (name, poll cadence s, fault mutator, expected code, recovery mutator)
def _set(path, value):
    def m(s):
        cur = s
        for k in path[:-1]:
            cur = cur[k]
        cur[path[-1]] = value
    return m

SCENARIOS = [
    ("idle_agent", 60,
     lambda s: s["lanes"][0].update(last_activity=T0 - 61, lease_until=0, status="idle"),
     "IDLE_AGENT",
     lambda s: s["lanes"][0].update(last_activity=s["now"], lease_until=s["now"] + 1800, status="working")),
    ("caps_breach", 300,
     lambda s: s["caps"].update(active=10, build=4),
     "CAPS_BREACH",
     lambda s: s["caps"].update(active=9, build=3)),
    ("ack_missed", 300,
     lambda s: s["handoffs"][0].update(handoff_at=T0 - 901, ack_at=None),
     "ACK_MISSED",
     lambda s: s["handoffs"][0].update(ack_at=s["now"])),
    ("heartbeat_stale", 60,
     lambda s: s["lanes"][0].update(last_activity=T0 - 181),
     "HEARTBEAT_STALE",
     lambda s: s["lanes"][0].update(last_activity=s["now"])),
    ("dashboard_stale_gt10m", 300,
     lambda s: s.update(dashboard_updated_at=T0 - 601),
     "DASHBOARD_STALE",
     lambda s: s.update(dashboard_updated_at=s["now"])),
    ("validator_missing", 300,
     lambda s: s["validators"][0]["verdicts"].pop("pentest-security"),
     "VALIDATOR_MISSING",
     lambda s: s["validators"][0]["verdicts"].update({"pentest-security": "PASS"})),
    ("validator_fail", 300,
     lambda s: s["validators"][0]["verdicts"].update({"qa-playwright": "FAIL"}),
     "VALIDATOR_FAIL",
     lambda s: s["validators"][0]["verdicts"].update({"qa-playwright": "PASS"})),
    ("runner_queue", 300,
     lambda s: s["runner_runs"][0].update(status="queued", queued_at=T0 - 901, steps=0),
     "RUNNER_QUEUE_STALE",
     lambda s: s["runner_runs"][0].update(status="in_progress", steps=1)),
    ("runner_failure", 300,
     lambda s: s["runner_runs"][0].update(status="completed", conclusion="failure", steps=5),
     "RUNNER_FAILURE",
     lambda s: s["runner_runs"][0].update(conclusion="success")),
    ("runner_zero_step_failure", 300,
     lambda s: s["runner_runs"][0].update(status="completed", conclusion="failure", steps=0),
     "RUNNER_ZERO_STEP",
     lambda s: s["runner_runs"][0].update(conclusion="success", steps=5)),
    ("quota_low", 300,
     lambda s: s["quota"].update(remaining=999),
     "QUOTA_LOW",
     lambda s: s["quota"].update(remaining=4000)),
    ("quota_hard_stop", 60,
     lambda s: s["quota"].update(remaining=499, hard_stop_until=T0 + 1800),
     "QUOTA_HARD_STOP",
     lambda s: s["quota"].update(remaining=5000, hard_stop_until=None)),
]

def run_scenario(name, cadence, fault, code, recover):
    snap = healthy()
    assert codes(snap) == set(), f"{name}: healthy fixture not clean: {codes(snap)}"
    fault(snap)
    # Poll on cadence from injection; fault already past threshold at T0 for
    # time-based faults, so detection must land within one cadence.
    detected_at = None
    # Worst-case poll phase: fault lands 1s after a poll, next poll is cadence-1s later.
    for tick in range(cadence - 1, 3601, cadence):
        s = copy.deepcopy(snap); s["now"] = T0 + tick
        if code in codes(s):
            detected_at = tick; finding = [f for f in detect(s) if f["code"] == code][0]
            break
    assert detected_at is not None, f"{name}: {code} never detected"
    assert detected_at <= cadence, f"{name}: detection {detected_at}s > cadence {cadence}s"
    for k in ("severity", "owner", "recovery_action", "recovery_sla_s"):
        assert finding.get(k), f"{name}: finding missing {k}"
    # Recovery: apply named recovery, must clear by next poll.
    s = copy.deepcopy(snap); s["now"] = T0 + detected_at; recover(s)
    recovered_at = None
    for tick in range(cadence - 1, 3601, cadence):
        s2 = copy.deepcopy(s); s2["now"] = T0 + detected_at + tick
        # keep time-based fields fresh relative to poll time after recovery
        if code not in codes(s2):
            recovered_at = tick; break
    assert recovered_at is not None and recovered_at <= cadence, \
        f"{name}: recovery did not clear within one cadence ({recovered_at})"
    return {"scenario": name, "code": code, "cadence_s": cadence,
            "detection_s": detected_at, "recovery_s": recovered_at,
            "severity": finding["severity"], "owner": finding["owner"],
            "recovery_action": finding["recovery_action"],
            "recovery_sla_s": finding["recovery_sla_s"], "result": "PASS"}

def boundary_checks():
    # Exactly at threshold = not a breach; one second past = breach.
    s = healthy(); s["dashboard_updated_at"] = T0 - THRESHOLDS["dashboard_stale_s"]
    assert "DASHBOARD_STALE" not in codes(s)
    s["dashboard_updated_at"] -= 1
    assert "DASHBOARD_STALE" in codes(s)
    s = healthy(); s["quota"]["remaining"] = 500
    assert "QUOTA_HARD_STOP" not in codes(s) and "QUOTA_LOW" in codes(s)
    s = healthy(); s["caps"].update(active=9, build=3, validation=3, ready=6, design=2, staging=2)
    assert codes(s) == set(), codes(s)
    # Malformed snapshot never crashes the detector.
    assert isinstance(detect({}), list) and isinstance(detect(None), list)
    assert isinstance(detect({"now": "x", "lanes": "junk", "quota": []}), list)
    return "PASS"

if __name__ == "__main__":
    results = [run_scenario(*sc) for sc in SCENARIOS]
    results.append({"scenario": "boundaries_and_malformed", "result": boundary_checks()})
    for r in results:
        print(json.dumps(r))
    if "--report" in sys.argv:
        pathlib.Path(sys.argv[sys.argv.index("--report") + 1]).write_text(
            json.dumps(results, indent=1) + "\n")
    print(f"stall detector: {len(results)}/{len(results)} PASS")
