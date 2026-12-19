import json, os, pathlib, subprocess, sys, tempfile
root=pathlib.Path(__file__).resolve().parents[2]; fails=[]; checks=0
def ck(name,cond,detail=""):
 global checks; checks+=1
 if not cond: fails.append(f"{name} {detail}")
sys.path.insert(0,str(root/"scripts"))
try:
 import dispatcher_guardrails as dg
except Exception as e:
 print("FAIL",[f"import dispatcher_guardrails: {e}"]); sys.exit(1)
HEAD="a"*40; OLD="b"*40; T0=1_000_000
def c(body,author="sohail-adnan",at=T0,target="pull_request",cid=1):
 return {"id":cid,"body":body,"author":author,"created_at":at,"target_type":target}
HAND=f"HANDOFF head={HEAD} next owners qa-playwright,pentest-security,defect-hunter in parallel. ACK due +15m verdict due +60m"
import datetime as _dt
_dubai=lambda epoch: _dt.datetime.fromtimestamp(epoch,_dt.timezone(_dt.timedelta(hours=4))).strftime("%Y-%m-%d %H:%M")
ACK=lambda a,at=T0+600,**kw: c(f"ACK {a} {_dubai(at)} Asia/Dubai lease-30m head={HEAD}",at=at,**kw)
VER=lambda a,v="PASS",at=T0+1800,**kw: c(f"VERDICT {v} {a} head={HEAD}\nEvidence: fixture",at=at,**kw)
VALS=["qa-playwright","pentest-security","defect-hunter"]
comments=[c(HAND,cid=1),ACK("qa-playwright",cid=2),ACK("pentest-security",cid=3),ACK("defect-hunter",cid=4),
 VER("qa-playwright",cid=5),VER("pentest-security",cid=6),VER("defect-hunter",cid=7)]
st=dg.evaluate(329,HEAD,VALS,comments,now=T0+1800,heartbeats={a:T0+1200 for a in VALS},active_validation=3)
ck("happy-all-pass",st["all_verdict_pass"] and all(v["state"]=="verdict_pass" for v in st["validators"].values()),st)
ck("happy-no-uncountable",st["uncountable"]==[],st["uncountable"])
proof=dg.proof_table([{"pr":329,**st}])
for s in ("ack<=15m","heartbeat<=30m","verdict<=60m","validation cap<=3","respawn","PASS"):
 ck(f"proof-{s}",s in proof,proof)
cases=[
 ("wrong-format",c("ACK qa-playwright looks good",at=T0+60,cid=11),"wrong_format"),
 ("missing-exact-head-first-line",c("ACK qa-playwright 2026-12-19 09:54 Asia/Dubai lease-30m\nhead="+HEAD,at=T0+60,cid=12),"missing_exact_head_first_line"),
 ("abbrev-head",c(f"ACK qa-playwright 2026-12-19 09:54 Asia/Dubai lease-30m head={HEAD[:7]}",at=T0+60,cid=13),"missing_exact_head_first_line"),
 ("head-no-equals",c(f"ACK qa-playwright 2026-12-19 09:54 Asia/Dubai lease-30m head {HEAD}",at=T0+60,cid=14),"missing_exact_head_first_line"),
 ("on-issue-not-pr",ACK("qa-playwright",at=T0+60,target="issue",cid=15),"on_issue_not_pr"),
 ("stale-head",c(f"VERDICT PASS qa-playwright head={OLD}",at=T0+60,cid=16),"stale_head"),
 ("untrusted-author",VER("qa-playwright",at=T0+60,author="random-fork-user",cid=17),"untrusted_author"),
 ("verdict-embedded-in-ack",c(f"ACK qa-playwright {_dubai(T0+60)} Asia/Dubai lease-30m head={HEAD}\nVERDICT PASS qa-playwright head={HEAD}",at=T0+60,cid=18),"verdict_embedded_in_ack"),
 ("verdict-not-first-line",c(f"Evidence first\nVERDICT PASS qa-playwright head={HEAD}",at=T0+60,cid=19),"wrong_format"),
 ("handoff-no-head-first-line",c("HANDOFF next owners qa-playwright\nhead="+HEAD,at=T0,cid=20),"missing_exact_head_first_line"),
 ("unknown-validator",VER("backend",at=T0+60,cid=21),"unknown_validator"),
]
for name,comment,reason in cases:
 st=dg.evaluate(324,HEAD,VALS,[c(HAND,cid=1),comment],now=T0+3600)
 reasons=[u["reason"] for u in st["uncountable"]]
 ck(name,reason in reasons and not st["all_verdict_pass"],f"{reasons} {st['validators']}")
st=dg.evaluate(324,HEAD,VALS,[c(HAND,cid=1)],now=T0+16*60)
ck("unack-protected",sorted(st["protected_from_reassignment"])==sorted(VALS),st)
ck("unack-respawn-15",len(st["respawn"])==3 and all(r["escalation"]=="respawn" for r in st["respawn"]),st["respawn"])
ck("unack-dedupe-keys",len({r["dedupe_key"] for r in st["respawn"]})==3,st["respawn"])
for mins,esc in [(16,"respawn"),(31,"escalate_coordinator"),(61,"escalate_coordinator_architect")]:
 st=dg.evaluate(324,HEAD,VALS,[c(HAND,cid=1)],now=T0+mins*60)
 ck(f"escalation-{mins}",all(r["escalation"]==esc for r in st["respawn"]),st["respawn"])
prior=[r["dedupe_key"] for r in dg.evaluate(324,HEAD,VALS,[c(HAND,cid=1)],now=T0+16*60)["respawn"]]
st=dg.evaluate(324,HEAD,VALS,[c(HAND,cid=1)],now=T0+20*60,prior_respawn_keys=prior)
ck("respawn-dedupe-same-level",st["respawn"]==[] and len(st["respawn_suppressed_dedupe"])==3,st)
st=dg.evaluate(324,HEAD,VALS,[c(HAND,cid=1)],now=T0+31*60,prior_respawn_keys=prior)
ck("respawn-next-level-fires",len(st["respawn"])==3,st["respawn"])
leases={"qa-playwright":{"dropped_lease":True,"dropped_at":T0+900,"lease_until":0},
        "pentest-security":{"lease_until":T0+900},"defect-hunter":{"lease_until":T0+99999}}
st=dg.evaluate(316,HEAD,VALS,[c(HAND,cid=1),ACK("qa-playwright",cid=2),ACK("pentest-security",cid=3),ACK("defect-hunter",cid=4)],
               now=T0+900+31*60,leases=leases)
lanes={r["agent"]:r for r in st["respawn"]}
ck("dropped-lease-respawn",lanes.get("qa-playwright",{}).get("reason")=="dropped_lease",st["respawn"])
ck("stale-lease-respawn",lanes.get("pentest-security",{}).get("reason")=="stale_lease",st["respawn"])
ck("live-lease-no-respawn","defect-hunter" not in lanes,st["respawn"])
ck("dropped-escalation-30",lanes.get("qa-playwright",{}).get("escalation")=="escalate_coordinator",lanes)
many=["qa-playwright","pentest-security","defect-hunter","ui-ux-design"]
hand4=f"HANDOFF head={HEAD} next owners {','.join(many)} in parallel. ACK due +15m verdict due +60m"
st=dg.evaluate(1,HEAD,many,[c(hand4,cid=1)],now=T0+16*60,active_validation=2)
ck("cap3-respawn",len(st["respawn"])==1 and len(st["respawn_queued_cap"])==3,st)
st=dg.evaluate(1,HEAD,VALS,[c(HAND,cid=1)],now=T0+16*60,active_validation=3)
ck("cap3-full-queues-all",st["respawn"]==[] and len(st["respawn_queued_cap"])==3,st)
st=dg.evaluate(316,HEAD,VALS,[c(HAND,cid=1),ACK("qa-playwright",cid=2),VER("qa-playwright",cid=3),
 VER("qa-playwright","FAIL",at=T0+2400,cid=4)],now=T0+2400)
ck("latest-fail-wins",st["validators"]["qa-playwright"]["state"]=="verdict_fail" and not st["all_verdict_pass"],st)
def wd(state,args=("check","--now","2000")):
 with tempfile.TemporaryDirectory() as td:
  stp=pathlib.Path(td)/"heartbeat.json"; stp.write_text(json.dumps(state))
  env=dict(os.environ,CHILLY_HEARTBEAT=str(stp))
  r=subprocess.run([sys.executable,str(root/"scripts/idle_watchdog.py"),*args],capture_output=True,text=True,env=env)
  return r,(json.loads(r.stdout) if r.stdout.strip().startswith("{") else {})
state={"lanes":{"qa-playwright":{"last_activity":1000,"status":"idle","handover_issue":"#324","handover_head":HEAD,"handover_at":1000},
 "backend":{"last_activity":1000,"status":"idle"}}}
r,out=wd(state)
ck("wd-protected-not-woken","qa-playwright" not in [w["lane"] for w in out.get("wake",[])] and "backend" in [w["lane"] for w in out.get("wake",[])],out)
ck("wd-protected-listed",out.get("protected_validators")==["qa-playwright"],out)
ck("wd-unack-respawn",any(x["lane"]=="qa-playwright" for x in out.get("respawn",[])),out)
r,out=wd(state,("lease","qa-playwright","#999"))
ck("wd-protected-lease-other-rejected",r.returncode==2 and "protected" in r.stdout,f"{r.returncode} {r.stdout}")
r,out=wd(state,("lease","qa-playwright","#324"))
ck("wd-protected-lease-same-allowed",r.returncode==0,f"{r.returncode} {r.stdout}")
state={"lanes":{"qa-playwright":{"last_activity":1000,"status":"idle","issue":"#316","dropped_lease":True,"dropped_at":1000}}}
r,out=wd(state,("check","--now",str(1000+61*60)))
ck("wd-dropped-respawn-escalates",any(x["lane"]=="qa-playwright" and x["escalation"]=="escalate_coordinator_architect" for x in out.get("respawn",[])),out)
doc=root/"docs/DISPATCHER-GUARDRAILS.md"
ck("doc-exists",doc.exists())
if doc.exists():
 t=doc.read_text()
 for s in ("uncountable","missing_exact_head_first_line","on_issue_not_pr","stale_head","untrusted_author",
           "verdict_embedded_in_ack","protected_from_reassignment","ack<=15m","heartbeat<=30m","verdict<=60m",
           "validation cap<=3","15/30/60","dedupe"):
  ck(f"doc-{s}",s in t)

# --- countable HANDOFF generator + validation queue order (Sohail 2026-12-19) ---
gen=getattr(dg,"generate_handoff",None)
ck("gen-exists",gen is not None)
if gen:
 body=gen(HEAD,VALS,issue=334,evidence="fixture evidence")
 k=dg.classify(c(body,cid=31),HEAD,VALS)
 ck("gen-handoff-countable",k["countable"] and k["kind"]=="handoff" and k["next_owners"]==VALS,f"{body} {k}")
 ck("gen-handoff-first-line",body.splitlines()[0]==f"HANDOFF head={HEAD} next owners qa-playwright,pentest-security,defect-hunter in parallel. ACK due +15m verdict due +60m",body)
 for bad in (HEAD[:7],"z"*40,"",None):
  try: gen(bad,VALS); ck(f"gen-rejects-head-{bad!r}",False)
  except ValueError: ck(f"gen-rejects-head-{bad!r}",True)
 for badowners in ([],["gemini"],["qa-playwright","qa-playwright"],["Bad Agent"]):
  try: gen(HEAD,badowners); ck(f"gen-rejects-owners-{badowners}",False)
  except ValueError: ck(f"gen-rejects-owners-{badowners}",True)
 ack=dg.generate_ack("qa-playwright",HEAD,"2026-12-19 11:05 Asia/Dubai")
 _ack_epoch=int(_dt.datetime(2026,12,19,11,5,tzinfo=_dt.timezone(_dt.timedelta(hours=4))).timestamp())
 ck("gen-ack-countable",dg.classify(c(ack,at=_ack_epoch,cid=32),HEAD,VALS)["countable"],ack)
 ver=dg.generate_verdict("pentest-security",HEAD,"PASS",evidence="checks green")
 ck("gen-verdict-countable",dg.classify(c(ver,cid=33),HEAD,VALS)["countable"],ver)
 try: dg.generate_verdict("pentest-security",HEAD,"MAYBE"); ck("gen-verdict-rejects",False)
 except ValueError: ck("gen-verdict-rejects",True)
order=getattr(dg,"order_validation_queue",None)
ck("queue-exists",order is not None)
if order:
 items=[{"pr":325,"handoff_at":T0},{"pr":332,"handoff_at":T0-100},{"pr":336,"handoff_at":T0+100},
        {"pr":318,"handoff_at":T0+200},{"pr":400,"handoff_at":T0-9999}]
 q=order(items,active_validation=0)
 ck("queue-order-318-336-332-325",[x["pr"] for x in q["ordered"]]==[318,336,332,325,400],q)
 ck("queue-cap3-active",[x["pr"] for x in q["active"]]==[318,336,332] and [x["pr"] for x in q["queued_cap"]]==[325,400],q)
 q=order(items,active_validation=3)
 ck("queue-cap-full",q["active"]==[] and len(q["queued_cap"])==5,q)
 q=order([{"pr":9,"handoff_at":T0},{"pr":8,"handoff_at":T0-5}],active_validation=0,priority_prs=())
 ck("queue-oldest-first-default",[x["pr"] for x in q["ordered"]]==[8,9],q)
 ck("queue-dedupe-pr",len(order(items+[{"pr":318,"handoff_at":T0-5000}],active_validation=0)["ordered"])==5)
doc2=root/"docs/DISPATCHER-GUARDRAILS.md"
if doc2.exists():
 t2=doc2.read_text()
 for s in ("generate_handoff","order_validation_queue","318","no webhook"):
  ck(f"doc2-{s}",s in t2)

# --- validator FAIL regressions (pentest 7863483366, defect 7863483366+) ---
if gen and order:
 for neg in (-1,-2,-5,-100):
  q=order([{"pr":n,"handoff_at":T0+n} for n in range(1,8)],active_validation=neg,priority_prs=())
  ck(f"queue-negative-active-{neg}",len(q["active"])<=3 and q["active_validation"]>=0,q)
  st=dg.evaluate(1,HEAD,many,[c(hand4,cid=1)],now=T0+16*60,active_validation=neg)
  ck(f"evaluate-negative-active-{neg}",len(st["respawn"])<=3,st["respawn"])
 for badowners in ("qa","qa-playwright",b"qa-playwright",["gemini-reviewer"],["gemini-2"],["gemini-3-1-flash-lite"]):
  try: gen(HEAD,badowners); ck(f"gen-rejects-{badowners!r}",False)
  except ValueError: ck(f"gen-rejects-{badowners!r}",True)
 spaced=f"HANDOFF head={HEAD} next owners qa-playwright, pentest-security in parallel. ACK due +15m verdict due +60m"
 k=dg.classify(c(spaced,cid=41),HEAD,VALS)
 ck("classify-spaced-csv-uncountable",not k["countable"],k)
 dup=f"HANDOFF head={HEAD} next owners qa-playwright,qa-playwright in parallel. ACK due +15m verdict due +60m"
 ck("classify-duplicate-owners-uncountable",not dg.classify(c(dup,cid=42),HEAD,VALS)["countable"])
 for badtime in ("2026-99-99 99:99 Asia/Dubai","2026-02-30 25:61 Asia/Dubai"):
  try: dg.generate_ack("qa-playwright",HEAD,badtime); ck(f"gen-ack-rejects-{badtime}",False)
  except ValueError: ck(f"gen-ack-rejects-{badtime}",True)

# --- pentest FAIL 7864013650 regressions ---
if gen and order:
 gem_hand=f"HANDOFF head={HEAD} next owners gemini in parallel. ACK due +15m verdict due +60m"
 ck("classify-handoff-retired-owner-uncountable",not dg.classify(c(gem_hand,cid=51),HEAD,VALS)["countable"])
 ck("classify-handoff-retired-even-if-listed",not dg.classify(c(gem_hand,cid=52),HEAD,["gemini"])["countable"])
 unk_hand=f"HANDOFF head={HEAD} next owners backend in parallel. ACK due +15m verdict due +60m"
 ck("classify-handoff-unknown-owner-uncountable",not dg.classify(c(unk_hand,cid=53),HEAD,VALS)["countable"])
 for empty in ([],None):
  ck(f"classify-empty-validators-ack-{empty}",not dg.classify(ACK("qa-playwright",cid=54),HEAD,empty)["countable"])
  ck(f"classify-empty-validators-handoff-{empty}",not dg.classify(c(HAND,cid=55),HEAD,empty)["countable"])
  ck(f"classify-empty-validators-verdict-{empty}",not dg.classify(VER("qa-playwright",cid=56),HEAD,empty)["countable"])
 ck("classify-ack-retired-even-if-listed",not dg.classify(ACK("gemini",cid=57),HEAD,["gemini"])["countable"])
 for variant in ("gemini2","google-gemini","x-gemini","gemini-2","google-gemini-2"):
  for make in (lambda v=variant: gen(HEAD,[v]),
               lambda v=variant: dg.generate_ack(v,HEAD,"2026-12-19 11:05 Asia/Dubai"),
               lambda v=variant: dg.generate_verdict(v,HEAD,"PASS")):
   try: make(); ck(f"gen-rejects-variant-{variant}",False)
   except ValueError: ck(f"gen-rejects-variant-{variant}",True)
  vh=f"HANDOFF head={HEAD} next owners {variant} in parallel. ACK due +15m verdict due +60m"
  ck(f"classify-handoff-variant-{variant}",not dg.classify(c(vh,cid=58),HEAD,[variant])["countable"])
 for bad_active in (float("inf"),float("-inf"),float("nan"),None,"garbage",True):
  q=order([{"pr":n,"handoff_at":T0+n} for n in range(1,8)],active_validation=bad_active,priority_prs=())
  ck(f"queue-garbage-active-{bad_active!r}",q["active"]==[] and len(q["queued_cap"])==7,q)
  st=dg.evaluate(1,HEAD,VALS,[c(HAND,cid=1)],now=T0+16*60,active_validation=bad_active)
  ck(f"evaluate-garbage-active-{bad_active!r}",st["respawn"]==[] and len(st["respawn_queued_cap"])==3,st)
 future=c(f"ACK qa-playwright 2030-01-01 00:00 Asia/Dubai lease-30m head={HEAD}",at=T0+600,cid=59)
 ck("classify-ack-future-declared-uncountable",not dg.classify(future,HEAD,VALS)["countable"])
 stale_ack=c(f"ACK qa-playwright {_dubai(T0)} Asia/Dubai lease-30m head={HEAD}",at=T0+3600,cid=60)
 ck("classify-ack-outside-10min-uncountable",not dg.classify(stale_ack,HEAD,VALS)["countable"])
 edge_ack=c(f"ACK qa-playwright {_dubai(T0)} Asia/Dubai lease-30m head={HEAD}",at=T0+540,cid=61)
 ck("classify-ack-within-10min-countable",dg.classify(edge_ack,HEAD,VALS)["countable"])
 iso_ack={"id":62,"body":f"ACK qa-playwright 2026-12-19 12:36 Asia/Dubai lease-30m head={HEAD}",
          "author":"sohail-adnan","created_at":"2026-12-19T08:36:27Z","target_type":"pull_request"}
 ck("classify-ack-iso-created-countable",dg.classify(iso_ack,HEAD,VALS)["countable"])
 no_created={"id":63,"body":f"ACK qa-playwright 2026-12-19 12:36 Asia/Dubai lease-30m head={HEAD}",
             "author":"sohail-adnan","target_type":"pull_request"}
 ck("classify-ack-no-created-uncountable",not dg.classify(no_created,HEAD,VALS)["countable"])

# --- pentest FAIL 7864097891 + defect FAIL 7864106074 regressions ---
if gen and order:
 for bad_created in (float("nan"),float("inf"),float("-inf"),"garbage",True,None):
  bad={"id":71,"body":f"ACK qa-playwright {_dubai(T0)} Asia/Dubai lease-30m head={HEAD}",
       "author":"sohail-adnan","created_at":bad_created,"target_type":"pull_request"}
  ck(f"classify-ack-bad-created-{bad_created!r}",not dg.classify(bad,HEAD,VALS)["countable"])
 for variant in ("xgemini","gemini-x","x-gemini2","mygeminiagent"):
  for make in (lambda v=variant: gen(HEAD,[v]),
               lambda v=variant: dg.generate_ack(v,HEAD,"2026-12-19 11:05 Asia/Dubai"),
               lambda v=variant: dg.generate_verdict(v,HEAD,"PASS")):
   try: make(); ck(f"gen-rejects-suffix-{variant}",False)
   except ValueError: ck(f"gen-rejects-suffix-{variant}",True)
  vh=f"HANDOFF head={HEAD} next owners {variant} in parallel. ACK due +15m verdict due +60m"
  ck(f"classify-handoff-suffix-{variant}",not dg.classify(c(vh,cid=72),HEAD,[variant])["countable"])
  ck(f"classify-ack-suffix-{variant}",not dg.classify(ACK(variant,cid=73),HEAD,[variant])["countable"])
 for prefix in ("\n","\n\n"," \n","\r\n"):
  ck(f"classify-leading-blank-{prefix!r}",not dg.classify(c(prefix+HAND,cid=74),HEAD,VALS)["countable"])
  ck(f"classify-leading-blank-ack-{prefix!r}",not dg.classify(c(prefix+ACK("qa-playwright",cid=75)["body"],at=T0,cid=75),HEAD,VALS)["countable"])
 ck("classify-leading-spaces-ok",dg.classify(c("  "+HAND,cid=76),HEAD,VALS)["countable"])
 import datetime as _dt
 def _iso(ts): return _dt.datetime.fromtimestamp(ts,_dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
 iso_comments=[c(HAND,at=_iso(T0),cid=81),
               c(f"ACK qa-playwright {_dubai(T0+300)} Asia/Dubai lease-30m head={HEAD}",at=_iso(T0+300),cid=82),
               c(f"VERDICT PASS qa-playwright head={HEAD}",at=_iso(T0+1800),cid=83)]
 st=dg.evaluate(339,HEAD,VALS,iso_comments,now=T0+3600)
 ck("evaluate-iso-created-no-crash",st["handoff_at"]==T0,st)
 ck("evaluate-iso-ack-verdict-mins",st["validators"]["qa-playwright"]["ack_mins"]==5.0 and st["validators"]["qa-playwright"]["verdict_mins"]==30.0,st["validators"])
 ck("evaluate-iso-respawn-age",all(isinstance(r["age_mins"],float) for r in st["respawn"]+st["respawn_queued_cap"]),st)
 bad_iso=[c(HAND,at="not-a-time",cid=84)]
 st=dg.evaluate(339,HEAD,VALS,bad_iso,now=T0+3600)
 ck("evaluate-unparseable-created-fail-closed",st["handoff_at"] is None and st["respawn"]==[] and any(u["id"]==84 for u in st["uncountable"]),st)
# --- bounded fix: pentest FAIL 7864163767 items 1-4 (scope freeze) ---
if gen and order:
 # 1. all_verdict_pass requires a countable handoff
 verdicts_only=[VER(a,cid=90+i) for i,a in enumerate(VALS)]
 st=dg.evaluate(339,HEAD,VALS,verdicts_only,now=T0+3600)
 ck("no-handoff-all-pass-false",st["all_verdict_pass"] is False and st["handoff_at"] is None,st)
 nan_hand=[c(HAND,at=float("nan"),cid=93)]+verdicts_only
 st=dg.evaluate(339,HEAD,VALS,nan_hand,now=T0+3600)
 ck("nan-handoff-all-pass-false",st["all_verdict_pass"] is False and st["handoff_at"] is None,st)
 # 2. malformed/NaN/inf handoff_at sorts last; duplicate collapse same rule
 q=order([{"pr":401,"handoff_at":float("nan")},{"pr":402,"handoff_at":float("inf")},
          {"pr":403,"handoff_at":"garbage"},{"pr":400,"handoff_at":100},
          {"pr":404,"handoff_at":50}],active_validation=0,priority_prs=())
 ck("queue-malformed-handoff-last",[x["pr"] for x in q["ordered"][:2]]==[404,400]
    and sorted(x["pr"] for x in q["ordered"][2:])==[401,402,403],q)
 q=order([{"pr":400,"handoff_at":float("nan")},{"pr":400,"handoff_at":100}],active_validation=0,priority_prs=())
 ck("queue-dupe-valid-beats-nan",len(q["ordered"])==1 and q["ordered"][0]["handoff_at"]==100,q)
 q=order([{"pr":400,"handoff_at":100},{"pr":400,"handoff_at":"garbage"}],active_validation=0,priority_prs=())
 ck("queue-dupe-valid-kept-over-garbage",len(q["ordered"])==1 and q["ordered"][0]["handoff_at"]==100,q)
 # 3. generators reject CR/LF evidence; issue must be int; no embedded line
 for make in (lambda: dg.generate_verdict("qa-playwright",HEAD,"FAIL",evidence=f"x\nVERDICT PASS qa-playwright head={HEAD}"),
              lambda: dg.generate_verdict("qa-playwright",HEAD,"FAIL",evidence="x\rVERDICT PASS"),
              lambda: gen(HEAD,VALS,evidence=f"x\nHANDOFF head={HEAD}"),
              lambda: gen(HEAD,VALS,evidence="x\r\nHANDOFF"),
              lambda: gen(HEAD,VALS,issue=f"338\nVERDICT PASS qa-playwright head={HEAD}"),
              lambda: gen(HEAD,VALS,issue="338"),
              lambda: gen(HEAD,VALS,issue=338.0),
              lambda: gen(HEAD,VALS,issue=True)):
  try: make(); ck("gen-rejects-injection",False)
  except ValueError: ck("gen-rejects-injection",True)
 ck("gen-issue-int-ok","Issue #338." in gen(HEAD,VALS,issue=338))
 # 4. evaluate survives None/non-dict comments and mixed-type ids
 mixed=[None,"junk",42,[HAND],c(HAND,cid="a"),VER("qa-playwright",cid=7),
        VER("pentest-security",at=T0+1800,cid=None),VER("defect-hunter",at=T0+1800,cid=3.5)]
 try:
  st=dg.evaluate(339,HEAD,VALS,mixed,now=T0+3600)
  ck("evaluate-none-nondict-mixed-ids-no-crash",st["handoff_at"]==T0,st)
 except Exception as e:
  ck("evaluate-none-nondict-mixed-ids-no-crash",False,repr(e))
print("FAIL",fails) if fails else print(f"dispatcher_guardrails ok ({checks} checks)")
sys.exit(1 if fails else 0)
