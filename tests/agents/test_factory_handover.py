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
          {"body": "ACK pentest-security lease-30m", "created_at": "2026-12-18T13:56:00Z"},
          {"body": "ACK defect-hunter lease-30m", "created_at": "2026-12-18T13:57:00Z"},
          {"body": "VERDICT PASS qa-playwright evidence", "created_at": "2026-12-18T14:30:00Z"},
          {"body": "VERDICT PASS pentest-security evidence", "created_at": "2026-12-18T14:31:00Z"},
          {"body": "VERDICT PASS defect-hunter evidence", "created_at": "2026-12-18T14:32:00Z"}]
st = evaluate(issue, ok, parse_ts("2026-12-18T15:00:00Z"))
check("ack-recorded", st["ack"] is not None)
check("pass-merge", "close-or-merge" in st["actions"])
check("no-breach-ok", st["breaches"] == [])
bad = h + [{"body": "VERDICT FAIL qa-playwright defect", "created_at": "2026-12-18T14:30:00Z"}]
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
# #255 remaining cases (red-to-green 2026-12-18)
import factory_handover as fh
# 1 bot HANDOFF: marker same line / heading form still handoff; quote is not
check("bot-handoff-sameline", classify_comment("<!-- factory-dispatch:factory-handoff:1 --> HANDOFF next")=="handoff")
check("quote-handoff-not", classify_comment("> HANDOFF earlier, still waiting")=="other")
# 2 false Done: single validator PASS never close-or-merge; all 3 required
one=bot+[{"body":"ACK qa-playwright lease-30m","created_at":"2026-12-18T13:55:00Z"},
 {"body":"VERDICT PASS qa-playwright evidence","created_at":"2026-12-18T14:20:00Z"}]
st=evaluate(issue,one,parse_ts("2026-12-18T14:30:00Z"))
check("single-pass-no-close", "close-or-merge" not in st["actions"] and st["verdict"] is None)
allv=one+[{"body":"ACK pentest-security lease-30m","created_at":"2026-12-18T13:56:00Z"},
 {"body":"ACK defect-hunter lease-30m","created_at":"2026-12-18T13:57:00Z"},
 {"body":"VERDICT PASS pentest-security evidence","created_at":"2026-12-18T14:21:00Z"},
 {"body":"VERDICT PASS defect-hunter evidence","created_at":"2026-12-18T14:22:00Z"}]
st=evaluate(issue,allv,parse_ts("2026-12-18T14:30:00Z"))
check("all-validators-pass-close", "close-or-merge" in st["actions"] and st["breaches"]==[])
# non-validator PASS / spoofed name position never counts
spoof=bot+[{"body":"VERDICT PASS backend qa-playwright mentioned","created_at":"2026-12-18T14:20:00Z"},
 {"body":"ACK someone qa-playwright","created_at":"2026-12-18T13:55:00Z"}]
st=evaluate(issue,spoof,parse_ts("2026-12-18T14:30:00Z"))
check("spoof-no-verdict-ack", "close-or-merge" not in st["actions"] and st["ack"] is None)
# validator ACK counts even when finisher omitted validator labels (QA #250)
nolab={"number":250,"labels":[{"name":"status:in-review"},{"name":"agent:architect"},{"name":"agent:cicd-devsecops"}]}
st=evaluate(nolab,bot+[{"body":"ACK qa-playwright lease-30m","created_at":"2026-12-18T13:55:00Z"}],parse_ts("2026-12-18T14:30:00Z"))
check("validator-ack-counts", st["ack"] is not None and st["ack_missing"]==["pentest-security","defect-hunter"] and "ack-ceiling-30m" in st["breaches"])
check("gemini-ack-never", evaluate(nolab,bot+[{"body":"ACK gemini lease","created_at":"2026-12-18T13:55:00Z"}],parse_ts("2026-12-18T14:30:00Z"))["ack"] is None)
# 3 re-HANDOFF / quote before verdict never resets clocks; after FAIL it may
reset=bot+[{"body":"HANDOFF reminder quoting earlier handoff","created_at":"2026-12-18T16:45:00Z"}]
st=evaluate(issue,reset,parse_ts("2026-12-18T16:50:00Z"))
check("rehandoff-no-reset", "ack-ceiling-30m" in st["breaches"] and "verdict-60m" in st["breaches"] and st["handoff_id"]==9)
# 4 dedupe pagination + exact marker + fail-closed on fetch error
pages={1:[{"body":f"x{i}"} for i in range(100)],2:[{"body":"<!-- factory-dispatch:k:1 -->"}]}
orig=fh.api
fh.api=lambda m,p,payload=None: pages[int(p.rsplit("page=",1)[1])] if m=="GET" else {"id":42}
check("api-all-pagination", len(fh.api_all("/x"))==101)
check("comment-once-page2", fh.comment_once("o/r",1,"factory-dispatch:k:1","HANDOFF x") is None)
fh.api=lambda m,p,payload=None: ([{"body":"<!-- factory-dispatch:k:12 -->"}] if m=="GET" else {"id":43})
check("marker-prefix-no-false-dedupe", fh.comment_once("o/r",1,"factory-dispatch:k:1","HANDOFF x")==43)
fh.api=lambda m,p,payload=None: None
check("dedupe-fail-closed", fh.comment_once("o/r",1,"factory-dispatch:k:9","HANDOFF x") is None and fh.api_all("/x") is None)
fh.api=orig
# retry1 pentest FAIL 7844226769: (3) re-HANDOFF after single incomplete
# PASS must not reset clocks / switch handoff_id / discard the verdict
inc=bot+[{"body":"VERDICT PASS qa-playwright evidence","created_at":"2026-12-18T14:20:00Z"},
 {"id":10,"body":"HANDOFF re-handoff incomplete pass","created_at":"2026-12-18T16:45:00Z"}]
st=evaluate(issue,inc,parse_ts("2026-12-18T16:50:00Z"))
check("rehandoff-incomplete-pass-no-reset", st["handoff_id"]==9
      and "ack-ceiling-30m" in st["breaches"] and "verdict-60m" in st["breaches"])
check("rehandoff-incomplete-pass-keeps-verdict",
      any(a=="awaiting-validators:pentest-security,defect-hunter" for a in st["actions"])
      and "close-or-merge" not in st["actions"])
# new cycle only after FAIL disposition or complete verdict set
failc=bot+[{"body":"VERDICT FAIL qa-playwright defect","created_at":"2026-12-18T14:20:00Z"},
 {"id":11,"body":"HANDOFF fix ready retry","created_at":"2026-12-18T16:45:00Z"}]
st=evaluate(issue,failc,parse_ts("2026-12-18T16:50:00Z"))
check("rehandoff-after-fail-new-cycle", st["handoff_id"]==11 and st["breaches"]==[])
donec=allv+[{"id":12,"body":"HANDOFF next slice","created_at":"2026-12-18T16:45:00Z"}]
st=evaluate(issue,donec,parse_ts("2026-12-18T16:50:00Z"))
check("rehandoff-after-complete-pass-new-cycle", st["handoff_id"]==12 and st["breaches"]==[])
# (4) workflow_run alert dedupe fetch error: fail closed, never POST /issues
calls=[]
fh.api=lambda m,p,payload=None: (calls.append((m,p)), None)[1]
fh.handle_event("workflow_run",{"workflow_run":{"name":"CI","conclusion":"failure",
 "pull_requests":[],"id":7,"head_branch":"main"}},"o/r")
check("wf-alert-fetch-error-no-post", not any(m=="POST" for m,p in calls))
fh.api=orig

# retry2 defect FAIL 7844748917: next-owner: labels drive owners/required/ACK
ui={"number":255,"labels":[{"name":"status:in-review"},{"name":"agent:theme-build"},
 {"name":"agent:cicd-devsecops"},{"name":"next-owner:qa-playwright"},
 {"name":"next-owner:pentest-security"},{"name":"next-owner:defect-hunter"},
 {"name":"next-owner:ui-ux-design"},{"name":"next-owner:gemini"}]}
uipass=bot+[{"body":"ACK qa-playwright lease-30m","created_at":"2026-12-18T13:55:00Z"},
 {"body":"ACK pentest-security lease-30m","created_at":"2026-12-18T13:56:00Z"},
 {"body":"ACK defect-hunter lease-30m","created_at":"2026-12-18T13:57:00Z"},
 {"body":"ACK ui-ux-design lease-30m","created_at":"2026-12-18T13:58:00Z"},
 {"body":"VERDICT PASS qa-playwright evidence","created_at":"2026-12-18T14:20:00Z"},
 {"body":"VERDICT PASS pentest-security evidence","created_at":"2026-12-18T14:21:00Z"},
 {"body":"VERDICT PASS defect-hunter evidence","created_at":"2026-12-18T14:22:00Z"}]
st=evaluate(ui,uipass,parse_ts("2026-12-18T14:30:00Z"))
check("next-owner-owners", st["owners"]==["qa-playwright","pentest-security","defect-hunter","ui-ux-design"]
      and st["nextOwner"]==st["owners"])
check("pending-ui-no-close", "close-or-merge" not in st["actions"] and st["verdict"] is None
      and "awaiting-validators:ui-ux-design" in st["actions"])
st=evaluate(ui,uipass+[{"body":"VERDICT PASS ui-ux-design evidence","created_at":"2026-12-18T14:23:00Z"}],
            parse_ts("2026-12-18T14:30:00Z"))
check("ui-pass-then-close", "close-or-merge" in st["actions"] and st["breaches"]==[])
st=evaluate(ui,uipass+[{"body":"VERDICT PASS cicd-devsecops evidence","created_at":"2026-12-18T14:23:00Z"}],
            parse_ts("2026-12-18T14:30:00Z"))
check("builder-verdict-not-ui", "close-or-merge" not in st["actions"])
# builder agent: ACK never suppresses validator ACK breach (with/without next-owner)
for lab in (ui, {"number":255,"labels":[{"name":"status:in-review"},{"name":"agent:cicd-devsecops"}]}):
    st=evaluate(lab,bot+[{"body":"ACK cicd-devsecops lease-30m","created_at":"2026-12-18T13:55:00Z"}],
                parse_ts("2026-12-18T14:30:00Z"))
    check("builder-ack-no-suppress", st["ack"] is None and "ack-ceiling-30m" in st["breaches"])
# but a named next-owner builder (fix loop) ACK does count; gemini never
fix={"number":255,"labels":[{"name":"status:in-review"},{"name":"agent:cicd-devsecops"},
     {"name":"next-owner:cicd-devsecops"},{"name":"next-owner:gemini"}]}
st=evaluate(fix,bot+[{"body":"ACK cicd-devsecops lease-30m","created_at":"2026-12-18T13:55:00Z"}],
            parse_ts("2026-12-18T14:30:00Z"))
check("next-owner-builder-ack-counts", st["ack"] is not None and st["owners"]==["cicd-devsecops"])
st=evaluate(fix,bot+[{"body":"ACK gemini lease","created_at":"2026-12-18T13:55:00Z"}],
            parse_ts("2026-12-18T14:30:00Z"))
check("next-owner-gemini-never", st["ack"] is None)

# #262: per-validator ACK; single ACK/verdict never masks missing slices
c262=bot+[{"body":"ACK defect-hunter lease-30m","created_at":"2026-12-18T13:55:00Z"},
 {"body":"VERDICT PASS defect-hunter evidence","created_at":"2026-12-18T13:58:00Z"}]
st=evaluate(nolab,c262,parse_ts("2026-12-18T14:10:00Z"))  # builder labels only, age 20m
check("262-validator-ack-counts", st["ack"] is not None and list(st["acks"])==["defect-hunter"])
check("262-single-ack-missing-breach", st["ack_missing"]==["qa-playwright","pentest-security"]
      and "ack-due-15m" in st["breaches"] and "close-or-merge" not in st["actions"]
      and "awaiting-acks:qa-playwright,pentest-security" in st["actions"])
four={"number":262,"labels":[{"name":"status:in-review"},{"name":"agent:qa-playwright"},
 {"name":"agent:pentest-security"},{"name":"agent:defect-hunter"},{"name":"agent:ui-ux-design"}]}
st=evaluate(four,c262,parse_ts("2026-12-18T14:10:00Z"))
check("262-four-slice-masking", st["ack_missing"]==["qa-playwright","pentest-security","ui-ux-design"]
      and "close-or-merge" not in st["actions"])
# dispatch dedupe is per cycle; CI green is an anchored HANDOFF
posted=[]
fh.api=lambda m,p,payload=None: (posted.append((m,p,payload)), [] if m=="GET" else {"id":99})[1]
fh.handle_event("repository_dispatch",{"action":"factory-handoff",
 "client_payload":{"issue":262,"handoff_id":"cycle-a"}},"o/r")
fh.handle_event("repository_dispatch",{"action":"factory-handoff",
 "client_payload":{"issue":262,"handoff_id":"cycle-b"}},"o/r")
bodies=[pl["body"] for m,p,pl in posted if m=="POST" and pl and "body" in pl]
check("262-dispatch-cycle-keys", any("factory-handoff:262:cycle-a" in b for b in bodies)
      and any("factory-handoff:262:cycle-b" in b for b in bodies))
posted.clear()
fh.handle_event("workflow_run",{"workflow_run":{"name":"CI","conclusion":"success",
 "pull_requests":[{"number":262}],"id":123,"head_branch":"agent/x"}},"o/r")
bodies=[pl["body"] for m,p,pl in posted if m=="POST" and pl and "body" in pl]
check("262-ci-green-handoff", bodies and classify_comment(bodies[0])=="handoff")
fh.api=orig
print("FAIL " + ",".join(fails) if fails else "PASS factory_handover")
sys.exit(1 if fails else 0)
