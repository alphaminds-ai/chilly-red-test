#!/usr/bin/env python3
"""GitHub native events trigger config/spec/router gate (dry-run, VM spawner)."""
import importlib.util, json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
fails = []
def chk(cond, msg):
    if not cond: fails.append(msg)
def read(p):
    f = ROOT / p
    chk(f.exists(), f"missing {p}")
    return f.read_text() if f.exists() else ""

cfg = json.loads(read("config/github-events.json") or "{}")
chk(cfg.get("dry_run") is True, "dry_run must stay ON")
chk(cfg.get("live") == "parked", "live must stay parked")
sp = cfg.get("spawner", {})
chk(sp.get("location") == "muse-vm-only", "spawner must be Muse VM only")
chk(sp.get("runner_may_spawn") is False, "GitHub runner must never spawn agents")
chk("gemini" in str(cfg.get("excluded_agents", [])).lower(), "Gemini retired/excluded")
iv = cfg.get("intervals", {})
for k, v in {"ack_minutes":15,"heartbeat_minutes":30,"verdict_minutes":60,
             "watchdog_seconds":60,"dashboard_freshness_minutes":10,
             "schedule_fallback_minutes":15,"polling_dispatcher_minutes":5}.items():
    chk(iv.get(k) == v, f"interval {k} != {v}")
ev = cfg.get("events", {})
for name in ("issues","issue_comment","pull_request","workflow_run","push","schedule"):
    chk(name in ev, f"event {name} missing from config")
chk("HANDOFF" in str(ev.get("issue_comment")) and "ACK" in str(ev.get("issue_comment"))
    and "verdict" in str(ev.get("issue_comment")).lower(), "issue_comment HANDOFF/ACK/verdict")
chk(ev.get("schedule", {}).get("cron") == "*/15 * * * *", "schedule fallback cron */15")
q = cfg.get("quota", {})
chk(q.get("pat_total_per_hour") == 4000 and q.get("dispatcher_per_hour") == 600, "quota budgets")
chk(q.get("writes_per_hour") == 400 and q.get("writes_per_minute") == 60, "write quota")
chk(q.get("warn_below_remaining") == 1000 and q.get("stop_nonessential_below_remaining") == 500, "quota thresholds")
chk("hard stop" in str(q.get("rate_limit_403_429","")).lower(), "403/429 hard stop")

wf = read(".github/workflows/factory-dispatch.yml")
for t in ("issues:","issue_comment:","pull_request:","workflow_run:","push:","schedule:"):
    chk(t in wf, f"workflow trigger {t} missing")
chk("pull_request_target" not in wf, "pull_request_target forbidden")
chk("github_event_router.py" in wf, "workflow must run router classifier")
chk("secrets." not in wf, "workflow must not reference secrets in this lane")
chk("persist-credentials: false" in wf, "checkout persist-credentials false")
chk("concurrency:" in wf, "concurrency guard")

docs = read("docs/FACTORY-TRIGGERS.md")
for s in ("Intervals","event","schedule","hook","polling","ACK 15","heartbeat 30",
          "verdict 60","watchdog 60s","dashboard 10m","quota","Muse VM only",
          "runner","never spawn","dry-run","Gemini retired"):
    chk(s.lower() in docs.lower(), f"docs missing {s!r}")
spec = read("specs/github-native-events-trigger.md")
for s in ("issues","issue_comment","HANDOFF","pull_request","workflow_run","push",
          "schedule","acceptance","quota","VM only"):
    chk(s.lower() in spec.lower(), f"spec missing {s!r}")
chk("test_github_events_trigger" in read("tests/run.py"), "test wired into tests/run.py")

router_path = ROOT / "scripts/github_event_router.py"
chk(router_path.exists(), "missing scripts/github_event_router.py")
if router_path.exists():
    specmod = importlib.util.spec_from_file_location("router", router_path)
    r = importlib.util.module_from_spec(specmod); specmod.loader.exec_module(r)
    cases = [
        ("issues", {"action":"opened","issue":{"number":7,"labels":[{"name":"bug"}]}}, "triage"),
        ("issue_comment", {"action":"created","issue":{"number":7},"comment":{"id":11,"body":"HANDOFF next=qa-playwright pickup-ack due +15m"}}, "handoff"),
        ("issue_comment", {"action":"created","issue":{"number":7},"comment":{"id":12,"body":"ACK qa-playwright lease-30m"}}, "ack"),
        ("issue_comment", {"action":"created","issue":{"number":7},"comment":{"id":13,"body":"VERDICT PASS evidence attached"}}, "verdict-pass"),
        ("issue_comment", {"action":"created","issue":{"number":7},"comment":{"id":14,"body":"verdict: FAIL defect reopened"}}, "verdict-fail"),
        ("issue_comment", {"action":"created","issue":{"number":7},"comment":{"id":15,"body":"thanks, looking"}}, "ignore"),
        ("pull_request", {"action":"closed","pull_request":{"number":9,"merged":True}}, "merged"),
        ("workflow_run", {"action":"completed","workflow_run":{"id":99,"name":"CI","conclusion":"failure","head_branch":"main"}}, "workflow-failure"),
        ("workflow_run", {"action":"completed","workflow_run":{"id":100,"name":"CI","conclusion":"success","head_branch":"main"}}, "workflow-success"),
        ("push", {"ref":"refs/heads/main","after":"abc123"}, "push-main"),
        ("schedule", {}, "schedule-fallback"),
        ("watch", {"action":"started"}, "ignore"),
    ]
    for name, payload, want in cases:
        d = r.classify(name, payload)
        chk(d["route"] == want, f"{name} route {d['route']} != {want}")
        chk(d["dry_run"] is True and d["spawn"]["target"] == "vm-dispatcher"
            and d["spawn"]["runner_may_spawn"] is False, f"{name} spawn contract")
        chk(bool(d["dedupe_key"]), f"{name} dedupe_key")
        blob = json.dumps(d)
        chk("thanks, looking" not in blob and "evidence attached" not in blob,
            "router output must not echo comment bodies/PII")
    a = r.classify("issue_comment", cases[1][1]); b = r.classify("issue_comment", cases[2][1])
    chk(a["dedupe_key"] != b["dedupe_key"], "dedupe keys distinct per comment")
    chk(a["sla"] == {"ack_minutes":15,"heartbeat_minutes":30,"verdict_minutes":60}, "handoff SLA")

if fails:
    print("FAIL github_events_trigger:", fails); sys.exit(1)
print("github_events_trigger ok")
