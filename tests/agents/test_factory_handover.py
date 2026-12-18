#!/usr/bin/env python3
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "scripts"))
from factory_handover import evaluate, caps, classify_comment, parse_ts, owners_from_labels

fails = []
def check(name, cond):
    if not cond: fails.append(name)

now = parse_ts("2026-12-18T14:00:00Z")
issue = {"number": 1, "labels": [{"name": "status:in-review"},
         {"name": "agent:qa-playwright"}, {"name": "agent:gemini"}]}
h = [{"body": "HANDOFF next owners", "created_at": "2026-12-18T13:50:00Z"}]
st = evaluate(issue, h, now)
check("gemini-suppressed", st["owners"] == ["qa-playwright"])
check("no-breach-10m", st["breaches"] == [])
st = evaluate(issue, h, parse_ts("2026-12-18T14:10:00Z"))
check("ack-breach-15", "ack-due-15m" in st["breaches"])
st = evaluate(issue, h, parse_ts("2026-12-18T14:25:00Z"))
check("ack-ceiling-30", "ack-ceiling-30m" in st["breaches"])
st = evaluate(issue, h, parse_ts("2026-12-18T15:00:00Z"))
check("verdict-breach-60", "verdict-60m" in st["breaches"])
ok = h + [{"body": "ACK qa-playwright lease-30m", "created_at": "2026-12-18T13:55:00Z"},
          {"body": "VERDICT PASS qa-playwright evidence", "created_at": "2026-12-18T14:30:00Z"}]
st = evaluate(issue, ok, parse_ts("2026-12-18T15:00:00Z"))
check("ack-recorded", st["ack"] is not None)
check("pass-merge", "close-or-merge" in st["actions"])
check("no-breach-ok", st["breaches"] == [])
bad = ok[:-1] + [{"body": "VERDICT FAIL qa-playwright defect", "created_at": "2026-12-18T14:30:00Z"}]
check("fail-reopen", "reopen-to-builder" in evaluate(issue, bad, now)["actions"])
check("missing-handoff", "missing-handoff" in evaluate(issue, [], now)["breaches"])
dec = {"number": 2, "labels": [{"name": "type:decision"}, {"name": "status:in-progress"}]}
check("decision-excluded", "exclude-from-conwip" in evaluate(dec, [], now)["actions"])
retry = h + [{"body": "RETRY 1", "created_at": "2026-12-18T13:51:00Z"}] * 3
check("retry-limit", any("retry-limit" in a for a in evaluate(issue, retry, now)["actions"]))
c = caps([issue, dec], ["a", "b"], ["x", "y", "z"])
check("caps-derived", c["conwip"] == 1 and c["wip_build"] == 2 and c["validation_ok"])
check("classify", classify_comment("HANDOFF x") == "handoff"
      and classify_comment("ACK y") == "ack"
      and classify_comment("<!-- factory-dispatch:k -->") == "dispatch")
check("owners", owners_from_labels(["agent:backend", "agent:gemini"]) == ["backend"])
wf = pathlib.Path(__file__).resolve().parents[2] / ".github/workflows/factory-dispatch.yml"
if wf.exists():
    t = wf.read_text()
    for token in ["issues:", "issue_comment:", "pull_request:", "workflow_run:",
                  "check_run:", "repository_dispatch:", "workflow_dispatch:",
                  "factory-handoff", "factory-alert", "cancel-in-progress"]:
        check(f"workflow-{token}", token in t)
iw = pathlib.Path(__file__).resolve().parents[2] / "scripts/idle_watchdog.py"
if iw.exists():
    t = iw.read_text()
    check("cooldown-5400", "COOLDOWN=5400" in t)
    check("verdict-dedupe", "last_verdict_issue" in t and "last_wake_issue" in t)

# cycle1 validator probes (#255)
bot=[{"id":9,"body":"<!-- factory-dispatch:factory-handoff:1 -->\nHANDOFF next","created_at":"2026-12-18T13:50:00Z"}]
check("bot-handoff", classify_comment(bot[0]["body"])=="handoff")
check("quote-no-reset", classify_comment("reminder: HANDOFF was earlier")=="other")
check("pass-word-no-verdict", classify_comment("CI tests PASS, nice")=="other")
check("no-ack-no-ack", classify_comment("no ACK yet")=="other")
wrong=bot+[{"body":"ACK backend lease","created_at":"2026-12-18T13:55:00Z"}]
check("wrong-owner-ack", "ack-due-15m" in evaluate(issue,wrong,parse_ts("2026-12-18T14:10:00Z"))["breaches"])
check("handoff-id", evaluate(issue,bot,now).get("handoff_id")==9)
if wf.exists():
    wt=wf.read_text()
    check("checkout-main", "ref: main" in wt)
    check("no-actions-read", "actions: read" not in wt)
print("FAIL " + ",".join(fails) if fails else "PASS factory_handover")
sys.exit(1 if fails else 0)
