import json, pathlib, subprocess, sys, tempfile, os
root=pathlib.Path(__file__).resolve().parents[2]; fails=[]; checks=0
def has(p,s):
 global checks; checks+=1; f=root/p
 if not f.exists(): fails.append(f"{p} missing")
 elif s not in f.read_text(): fails.append(f"{p} missing {s!r}")
for p in ("specs/033-idle-agent-watchdog.md","docs/IDLE-AGENT-WATCHDOG.md"):
 for s in ("SPEC-033","60 seconds","heartbeat","lease","cooldown","WIP cap 3","defects first","highest severity","no duplicate spawn","token budget","CLI>MCP>browser","live parked","dry-run ON","idle count"):
  has(p,s)
for p in ("docs/AGENTS-REGISTRY.md","docs/SOFTWARE-FACTORY-OPERATING-MODEL.md","docs/ASSEMBLY-LANE-CHAIN.md","CHANGELOG.md"):
 has(p,"SPEC-033")
ACTIVE="coordinator product scrum-master sdlc-management architect ui-ux-design theme-build backend supplier-api data-engineering database-admin wordpress-platform cicd-devsecops qa-playwright defect-hunter pentest-security growth-localization support-chatbot payments legal-compliance notion-linear".split()
for slug in ACTIVE:
 p=f"agents/{slug}.md"; has(p,"Idle watchdog (SPEC-033):")
 checks+=1; f=root/p
 if f.exists() and f.read_text().count("Idle watchdog (SPEC-033):")!=1: fails.append(f"{p} rule not exactly once")
# functional watchdog
checks+=1
with tempfile.TemporaryDirectory() as td:
 state=pathlib.Path(td)/"heartbeat.json"
 state.write_text(json.dumps({"wip_build":1,"lanes":{"qa-playwright":{"last_activity":1000,"status":"idle"},"theme-build":{"last_activity":1000,"status":"idle","lease_until":9999},"backend":{"last_activity":1950,"status":"working"}}}))
 env=dict(os.environ,CHILLY_HEARTBEAT=str(state))
 r=subprocess.run([sys.executable,str(root/"scripts/idle_watchdog.py"),"check","--now","2000"],capture_output=True,text=True,env=env)
 try:
  out=json.loads(r.stdout); wake=[w["lane"] for w in out["wake"]]
  if wake!=["qa-playwright"] or out["idle_count"]!=1: fails.append(f"watchdog functional {out}")
 except Exception as e: fails.append(f"watchdog functional {r.stdout} {r.stderr} {e}")
# LC-A5: cooldown, blocked-external, build WIP cap, wake cap
for name,state,expect in [
 ("cooldown",{"wip_build":0,"lanes":{"qa-playwright":{"last_activity":1000,"status":"idle","last_wake":1900}}},[]),
 ("verdict-cooldown-5400",{"wip_build":0,"lanes":{"qa-playwright":{"last_activity":1000,"status":"idle","issue":"#246","last_verdict_at":1900,"last_verdict_issue":"#246"}}},[]),
 ("blocked-external",{"wip_build":0,"lanes":{"qa-playwright":{"last_activity":1000,"status":"blocked-external"}}},[]),
 ("wip-cap",{"wip_build":0,"lanes":{"backend":{"last_activity":1000,"status":"working","lease_until":9999},"supplier-api":{"last_activity":1000,"status":"working","lease_until":9999},"theme-build":{"last_activity":1000,"status":"working","lease_until":9999},"qa-playwright":{"last_activity":1000,"status":"idle"}}},["qa-playwright"]),
 ("stale-static-wip-ignored",{"wip_build":3,"lanes":{"backend":{"last_activity":1000,"status":"idle"},"theme-build":{"last_activity":1000,"status":"idle"}}},["theme-build","backend"]),
 ("wake-cap",{"wip_build":0,"lanes":{k:{"last_activity":1000,"status":"idle"} for k in ("qa-playwright","defect-hunter","pentest-security","coordinator")}},["defect-hunter","qa-playwright","pentest-security","coordinator"]),
 ("uiux-uncounted-valcap",{"wip_build":0,"lanes":{"backend":{"last_activity":1000,"status":"working","lease_until":9999},"theme-build":{"last_activity":1000,"status":"working","lease_until":9999},"supplier-api":{"last_activity":1000,"status":"working","lease_until":9999},"ui-ux-design":{"last_activity":1000,"status":"idle"}}},["ui-ux-design"]),
 ("val-leases-cap",{"wip_build":0,"lanes":{"qa-playwright":{"last_activity":1000,"status":"working","lease_until":9999},"pentest-security":{"last_activity":1000,"status":"working","lease_until":9999},"defect-hunter":{"last_activity":1000,"status":"working","lease_until":9999},"ui-ux-design":{"last_activity":1000,"status":"idle"}}},[]),
 ("leased-not-idle-gemini-retired",{"wip_build":0,"lanes":{"qa-playwright":{"last_activity":1000,"status":"working","lease_until":9999},"gemini":{"last_activity":1000,"status":"idle"},"backend":{"last_activity":1000,"status":"idle"}}},["backend"]),
 ("retired-lease-doesnt-shrink-other",{"wip_build":0,"lanes":{"gemini":{"last_activity":1000,"status":"working","lease_until":9999},"coordinator":{"last_activity":1000,"status":"idle"},"backend":{"last_activity":1000,"status":"idle"},"architect":{"last_activity":1000,"status":"idle"}}},["backend","coordinator","architect"]),
 ("unknown-lane-not-woken",{"wip_build":0,"lanes":{"Backend":{"last_activity":1000,"status":"idle"},"backend":{"last_activity":1000,"status":"idle"}}},["backend"]),
 ("validation-leases-dont-shrink-other",{"wip_build":0,"lanes":{"qa-playwright":{"last_activity":1000,"status":"working","lease_until":9999},"pentest-security":{"last_activity":1000,"status":"working","lease_until":9999},"defect-hunter":{"last_activity":1000,"status":"working","lease_until":9999},"coordinator":{"last_activity":1000,"status":"idle"},"backend":{"last_activity":1000,"status":"idle"}}},["backend","coordinator"]),
]:
 checks+=1
 with tempfile.TemporaryDirectory() as td:
  st=pathlib.Path(td)/"heartbeat.json"; st.write_text(json.dumps(state))
  env=dict(os.environ,CHILLY_HEARTBEAT=str(st))
  r=subprocess.run([sys.executable,str(root/"scripts/idle_watchdog.py"),"check","--now","2000"],capture_output=True,text=True,env=env)
  try:
   wake=[w["lane"] for w in json.loads(r.stdout)["wake"]]
   if wake!=expect: fails.append(f"watchdog {name}: {wake} != {expect}")
  except Exception as e: fails.append(f"watchdog {name} {r.stdout} {r.stderr} {e}")
# Gemini retired/removed: retired lane cannot be leased or heartbeat-as-working
for cmd in (["lease","gemini","#1"],["heartbeat","gemini","working"]):
 checks+=1
 with tempfile.TemporaryDirectory() as td:
  st=pathlib.Path(td)/"heartbeat.json"; st.write_text(json.dumps({"wip_build":0,"lanes":{}}))
  env=dict(os.environ,CHILLY_HEARTBEAT=str(st))
  r=subprocess.run([sys.executable,str(root/"scripts/idle_watchdog.py")]+cmd,capture_output=True,text=True,env=env)
  if r.returncode!=2 or "retired" not in r.stdout: fails.append(f"retired {cmd[0]} not rejected rc={r.returncode} {r.stdout}")
# flock + verdict tracking: release --verdict persists last_verdict_at/issue under lock file
checks+=1
with tempfile.TemporaryDirectory() as td:
 st=pathlib.Path(td)/"heartbeat.json"; st.write_text(json.dumps({"wip_build":0,"lanes":{"qa-playwright":{"last_activity":1000,"status":"working","lease_until":9999999999,"issue":"#246"}}}))
 env=dict(os.environ,CHILLY_HEARTBEAT=str(st))
 r=subprocess.run([sys.executable,str(root/"scripts/idle_watchdog.py"),"release","qa-playwright","idle","--verdict"],capture_output=True,text=True,env=env)
 lane=json.loads(st.read_text())["lanes"]["qa-playwright"]
 if r.returncode!=0 or not lane.get("last_verdict_at") or lane.get("last_verdict_issue")!="#246" or not (pathlib.Path(td)/"heartbeat.lock").exists(): fails.append(f"flock/verdict-tracking rc={r.returncode} {lane} {r.stdout} {r.stderr}")

# #267 focus mode Priority 1 only + #266 Gemini retired/removed (not dormant)
def run_wd(state,args=("check","--now","2000")):
 with tempfile.TemporaryDirectory() as td:
  st=pathlib.Path(td)/"heartbeat.json"; st.write_text(json.dumps(state))
  env=dict(os.environ,CHILLY_HEARTBEAT=str(st))
  r=subprocess.run([sys.executable,str(root/"scripts/idle_watchdog.py"),*args],capture_output=True,text=True,env=env)
  saved=json.loads(st.read_text()) if st.exists() else {}
  return r,(json.loads(r.stdout) if r.stdout.strip().startswith("{") else {}),saved
for name,state,wake,idle,paused in [
 ("focus-bool-p1-only",{"focus_mode":True,"lanes":{"coordinator":{"last_activity":1000,"status":"idle","priority":1},"backend":{"last_activity":1000,"status":"idle"}}},["coordinator"],["coordinator"],["backend"]),
 ("focus-allow-pause-priority",{"focus_mode":{"enabled":True,"priority":1,"allowed_lanes":["cicd-devsecops"],"paused_lanes":["qa-playwright"]},"lanes":{"cicd-devsecops":{"last_activity":1000,"status":"idle"},"theme-build":{"last_activity":1000,"status":"idle","priority":"P1"},"backend":{"last_activity":1000,"status":"idle","priority":2},"qa-playwright":{"last_activity":1000,"status":"idle","priority":1}}},["theme-build","cicd-devsecops"],["cicd-devsecops","theme-build"],["backend","qa-playwright"]),
 ("lane-focus-paused-status",{"lanes":{"backend":{"last_activity":1000,"status":"focus-paused"},"coordinator":{"last_activity":1000,"status":"idle"}}},["coordinator"],["coordinator"],["backend"]),
 ("focus-paused-leases-no-cap",{"focus_mode":{"enabled":True,"priority":1,"allowed_lanes":["qa-playwright"]},"lanes":{"qa-playwright":{"last_activity":1000,"status":"idle"},"backend":{"last_activity":1000,"status":"working","lease_until":9999,"dropped_lease":True},"theme-build":{"last_activity":1000,"status":"working","lease_until":9999},"supplier-api":{"last_activity":1000,"status":"working","lease_until":9999}}},["qa-playwright"],["qa-playwright"],["backend","supplier-api","theme-build"]),
]:
 checks+=1; r,out,_=run_wd(state)
 got=[w["lane"] for w in out.get("wake",[])]
 if got!=wake or out.get("idle")!=idle or out.get("focus_paused")!=paused or out.get("idle_count")!=len(idle):
  fails.append(f"watchdog {name}: wake={got} idle={out.get('idle')} paused={out.get('focus_paused')}")
 if name=="focus-paused-leases-no-cap" and (out.get("active_leases")!=0 or out.get("wip_build")!=0 or out.get("dropped_leases")!=[]):
  fails.append(f"watchdog {name} caps: {out}")
# retired lane: ignored, reported retired (never dormant), pruned, heartbeat rejected
checks+=1; r,out,saved=run_wd({"lanes":{"gemini":{"last_activity":1000,"status":"idle"},"backend":{"last_activity":1000,"status":"idle"}}})
if [w["lane"] for w in out.get("wake",[])]!=["backend"] or out.get("idle")!=["backend"] or out.get("retired")!=["gemini"] or "dormant" in out or "gemini" in saved.get("lanes",{}):
 fails.append(f"watchdog retired-lane: {out} saved={saved}")
checks+=1; r,out,_=run_wd({"lanes":{}},("heartbeat","gemini"))
if r.returncode!=2: fails.append(f"watchdog retired heartbeat accepted: {r.returncode} {out}")
# focus CLI + lease guard: paused lease rejected, Priority 1 lease allowed, --off restores
checks+=1
with tempfile.TemporaryDirectory() as td:
 st=pathlib.Path(td)/"heartbeat.json"; st.write_text(json.dumps({"lanes":{"backend":{"last_activity":1000,"status":"idle"}}}))
 env=dict(os.environ,CHILLY_HEARTBEAT=str(st)); wd=str(root/"scripts/idle_watchdog.py")
 def cli(*args): return subprocess.run([sys.executable,wd,*args],capture_output=True,text=True,env=env)
 seq=[cli("focus","--priority","1","--allow","coordinator").returncode,
      cli("lease","backend","#999").returncode,
      cli("lease","backend","#267","--priority","1").returncode]
 out=json.loads(cli("check","--now","9999999999").stdout)
 if seq!=[0,2,0] or "backend" in out.get("focus_paused",[]): fails.append(f"watchdog focus-cli seq={seq} out={out}")
 cli("focus","--off"); out=json.loads(cli("check","--now","9999999999").stdout)
 if out.get("focus_mode",{}).get("enabled") or out.get("focus_paused"): fails.append(f"watchdog focus-off {out}")
# source: no DORMANT state, Gemini retired/removed and absent from KNOWN
checks+=1; src=(root/"scripts/idle_watchdog.py").read_text()
if "DORMANT" in src or "retired/removed" not in src: fails.append("watchdog source DORMANT/retired wording")
import ast
vals={}
for node in ast.parse(src).body:
 if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name) and node.targets[0].id in ("KNOWN","RETIRED"):
  vals[node.targets[0].id]=set(node.value.args[0].func.value.value.split()) if node.targets[0].id=="KNOWN" else ast.literal_eval(node.value)
if "gemini" in vals.get("KNOWN",set()) or vals.get("RETIRED")!={"gemini"}: fails.append(f"watchdog KNOWN/RETIRED {vals}")
for p in ("specs/033-idle-agent-watchdog.md","docs/IDLE-AGENT-WATCHDOG.md"):
 for s in ("focus mode","Priority 1","focus-paused","retired/removed","#267","#266"):
  has(p,s)
# CONWIP: decision cards excluded from active WIP (SPEC-043/055)
checks+=1
sys.path.insert(0,str(root/"scripts"))
try:
 import conwip_check
 act=[{"number":i,"title":"[decision] x","labels":["status:in-progress"]} for i in range(10)]+[{"number":100+i,"title":"work","labels":["status:in-progress","station:build"]} for i in range(3)]
 out=conwip_check.check(act)
 if out["active_work"]!=3 or out["decision_cards_excluded"]!=10 or out["breaches"]: fails.append(f"conwip decision-exclude {out}")
 out2=conwip_check.check([{"number":i,"title":"work","labels":["status:in-progress"]} for i in range(10)])
 if not out2["breaches"]: fails.append("conwip breach not detected")
except Exception as e: fails.append(f"conwip_check {e}")
skill=pathlib.Path.home()/"workspace/custom-skills/chilly-cicd/SKILL.md"
checks+=1
if not skill.exists() or "SPEC-033" not in skill.read_text(): fails.append("skill missing SPEC-033")

# #266 watchdog defects: malformed lane, corrupt heartbeat, #246 vs 246 dedupe
for name,state in [
 ("malformed-lane-str",{"lanes":{"backend":"oops","coordinator":{"last_activity":1000,"status":"idle"}}}),
 ("malformed-lane-types",{"focus_mode":True,"lanes":{"backend":{"last_activity":"x","lease_until":None,"priority":[]},"coordinator":{"last_activity":1000,"status":"idle","priority":1}}}),
 ("cooldown-hash-vs-plain",{"lanes":{"qa-playwright":{"last_activity":1000,"status":"idle","issue":"246","last_verdict_at":1900,"last_verdict_issue":"#246"}}}),
 ("cooldown-wake-hash-vs-plain",{"lanes":{"qa-playwright":{"last_activity":1000,"status":"idle","issue":"#246","last_wake":1900,"last_wake_issue":"246"}}}),
]:
 checks+=1; r,out,_=run_wd(state)
 expect=[] if name.startswith("cooldown") else ["coordinator"]
 if r.returncode!=0 or [w["lane"] for w in out.get("wake",[])]!=expect:
  fails.append(f"watchdog {name}: rc={r.returncode} out={out} err={r.stderr[-200:]}")
checks+=1
with tempfile.TemporaryDirectory() as td:
 st=pathlib.Path(td)/"heartbeat.json"; st.write_text("{corrupt json!!")
 env=dict(os.environ,CHILLY_HEARTBEAT=str(st))
 r=subprocess.run([sys.executable,str(root/"scripts/idle_watchdog.py"),"check","--now","2000"],capture_output=True,text=True,env=env)
 backups=list(pathlib.Path(td).glob("heartbeat.json.corrupt-*"))
 out=json.loads(r.stdout) if r.stdout.strip().startswith("{") else {}
 if r.returncode!=0 or not backups or backups[0].read_text()!="{corrupt json!!" or not out.get("corrupt_backup"):
  fails.append(f"watchdog corrupt-heartbeat: rc={r.returncode} backups={backups} out={out} err={r.stderr[-200:]}")
# Watchdog stall audit 2026-12-19: caps active9/build3/validation3/ready6/
# design2/staging2, ack15m/verdict1h, dashboard<10m, quota, runner queue,
# alert fingerprint dedup + stale/false alert close (#300/PR301 recovery).
NOW=100000
def stall(state):
 checks_inc=1
 r,out,_=run_wd(state,("check","--now",str(NOW)))
 return r,out
# caps: queue counts over cap breach; unknown queues reported, not invented
checks+=1; r,out=stall({"queues":{"active":10,"ready":7,"design":3,"staging":3},"lanes":{}})
if out.get("caps")!={"active":9,"build":3,"validation":3,"ready":6,"design":2,"staging":2} or set(out.get("cap_breaches",{}))!={"active","ready","design","staging"}:
 fails.append(f"stall caps {out.get('caps')} {out.get('cap_breaches')}")
checks+=1; r,out=stall({"lanes":{"backend":{"last_activity":NOW-10,"status":"idle"}}})
if out.get("queue_counts",{}).get("ready") is not None or out.get("cap_breaches"):
 fails.append(f"stall unknown-queues invented {out.get('queue_counts')} {out.get('cap_breaches')}")
# ack 15m / verdict 1h breaches + expired working lease = escalation, deduped
checks+=1; r,out=stall({"lanes":{
 "backend":{"last_activity":NOW-2000,"status":"working","issue":"10","handoff_at":NOW-1000},
 "qa-playwright":{"last_activity":NOW-5000,"status":"working","issue":"11","handoff_at":NOW-4000,"ack_at":NOW-3900},
 "theme-build":{"last_activity":NOW-2000,"status":"working","issue":"12","lease_until":NOW-100,"ack_at":NOW-1900}}})
kinds=sorted(e["kind"] for e in out.get("escalations",[]))
fps=[e["fingerprint"] for e in out.get("escalations",[])]
if kinds!=["ack_breach","expired_lease","verdict_breach"] or len(fps)!=len(set(fps)):
 fails.append(f"stall ack/verdict/expired {out.get('escalations')}")
# lease stamps ack/verdict dues (ack due handoff+15m, verdict handoff+1h)
checks+=1
with tempfile.TemporaryDirectory() as td:
 st=pathlib.Path(td)/"heartbeat.json"; st.write_text(json.dumps({"lanes":{}}))
 env=dict(os.environ,CHILLY_HEARTBEAT=str(st))
 r=subprocess.run([sys.executable,str(root/"scripts/idle_watchdog.py"),"lease","backend","10","--handoff-at",str(NOW-600)],capture_output=True,text=True,env=env)
 lane=json.loads(st.read_text())["lanes"]["backend"] if r.returncode==0 else {}
 if r.returncode!=0 or lane.get("ack_due")!=NOW-600+900 or lane.get("verdict_due")!=NOW-600+3600 or not lane.get("ack_at"):
  fails.append(f"stall lease dues rc={r.returncode} {lane} {r.stdout} {r.stderr}")
# dashboard freshness <10m: stale and unknown both flagged, fresh not
checks+=1; r,out=stall({"dashboard_updated_at":NOW-601,"lanes":{}})
if out.get("dashboard",{}).get("stale") is not True or "dashboard_stale" not in [e["kind"] for e in out.get("escalations",[])]:
 fails.append(f"stall dashboard stale {out.get('dashboard')} {out.get('escalations')}")
checks+=1; r,out=stall({"dashboard_updated_at":NOW-60,"lanes":{}})
if out.get("dashboard",{}).get("stale") is not False: fails.append(f"stall dashboard fresh {out.get('dashboard')}")
# quota hard-stop / low remaining blocks spawn (wake), alert below 1000
checks+=1; r,out=stall({"github_quota":{"remaining":400,"limit":5000,"hard_stop_until":NOW+600},
 "lanes":{"backend":{"last_activity":NOW-1000,"status":"idle"}}})
if out.get("wake") or not out.get("spawn_blocked") or out.get("quota",{}).get("alert") is not True:
 fails.append(f"stall quota block {out.get('wake')} {out.get('spawn_blocked')} {out.get('quota')}")
checks+=1; r,out=stall({"github_quota":{"remaining":4800,"limit":5000,"budgets":{"writes_per_hour":{"used":401,"limit":400}}},"lanes":{}})
if "quota_budget" not in [e["kind"] for e in out.get("escalations",[])]: fails.append(f"stall quota budget {out.get('escalations')}")
# runner queue: hosted ubuntu-latest only; queued >15m stalls
checks+=1; r,out=stall({"runner_queue":{"queued":2,"oldest_queued_at":NOW-1000,"runs_on":"self-hosted"},"lanes":{}})
rk=sorted(e["kind"] for e in out.get("escalations",[]))
if rk!=["runner_not_hosted","runner_queue_stall"]: fails.append(f"stall runner {out.get('escalations')}")
checks+=1; r,out=stall({"runner_queue":{"queued":1,"oldest_queued_at":NOW-60,"runs_on":"ubuntu-latest"},"lanes":{}})
if out.get("escalations"): fails.append(f"stall runner fresh {out.get('escalations')}")
# alert dedup fingerprint + stale close + false alert (success run, #300)
checks+=1; r,out=stall({"dashboard_updated_at":NOW-601,"lanes":{},"alerts":[
 {"id":1,"kind":"dashboard_stale","lane":"","issue":"","status":"open"},
 {"id":2,"kind":"dashboard_stale","lane":"","issue":"","status":"open"},
 {"id":3,"kind":"deploy_failed","lane":"cicd-devsecops","issue":"300","status":"open","run_conclusion":"success"},
 {"id":4,"kind":"ack_breach","lane":"backend","issue":"10","status":"open"}]})
# dashboard stale here -> dashboard_stale is live, so id1 kept, id2 dup close;
# id3 false alert close; id4 condition gone -> stale close
close={c["id"]:c["reason"] for c in out.get("alerts_to_close",[])}
if close!={2:"duplicate",3:"false_alert_success",4:"stale_recovered"}:
 fails.append(f"stall alert close {close} {out.get('alerts_to_close')}")
for p in ("docs/IDLE-AGENT-WATCHDOG.md",):
 for s in ("active9","ack 15m","verdict 1h","dashboard freshness","quota","ubuntu-latest","fingerprint","stale alert"):
  has(p,s)

# Pentest FAIL PR322: malformed heartbeat must never crash (non-finite
# numbers via _num isfinite; alerts honoured only when a list).
for name,state in [
 ("nonfinite-lane",{"lanes":{"backend":{"last_activity":float("inf"),"lease_until":float("nan"),"status":"idle","priority":float("inf")},"coordinator":{"last_activity":1000,"status":"idle"}}}),
 ("nonfinite-strings",{"lanes":{"backend":{"last_activity":"-inf","lease_until":"1e999","status":"idle"}}}),
 ("nonfinite-top",{"dashboard_updated_at":float("inf"),"queues":{"active":float("inf"),"ready":"nan"},
   "github_quota":{"remaining":float("inf"),"limit":float("nan"),"hard_stop_until":float("inf"),
                   "budgets":{"writes":{"used":float("inf"),"limit":400}}},
   "runner_queue":{"queued":float("nan"),"oldest_queued_at":float("inf"),"runs_on":"ubuntu-latest"},
   "lanes":{"backend":{"last_activity":NOW-1000,"status":"idle"}}}),
 ("alerts-int",{"alerts":123,"lanes":{}}),
 ("alerts-dict",{"alerts":{"kind":"ack_breach"},"lanes":{}}),
 ("alerts-string",{"alerts":"ack_breach","lanes":{}}),
 ("alerts-unhashable-fp",{"alerts":[{"id":9,"kind":"ack_breach","lane":"backend","issue":"10","fingerprint":["x"]}],"lanes":{}}),
]:
 checks+=1; r,out=stall(state)
 if r.returncode!=0 or not out: fails.append(f"malformed {name}: rc={r.returncode} out={out} err={r.stderr[-200:]}")
checks+=1; r,out=stall({"github_quota":{"remaining":float("inf")},"lanes":{"backend":{"last_activity":NOW-1000,"status":"idle"}}})
if out.get("quota",{}).get("remaining") is not None or out.get("spawn_blocked"):
 fails.append(f"malformed quota-unknown invented {out.get('quota')}")
# Defect FAIL 7861607819: validation cap 3 on direct lease (4th rejected,
# renewal of an already-leased validation lane still allowed).
checks+=1
with tempfile.TemporaryDirectory() as td:
 st=pathlib.Path(td)/"heartbeat.json"
 st.write_text(json.dumps({"lanes":{k:{"last_activity":1000,"status":"working","lease_until":9999999999} for k in ("qa-playwright","pentest-security","defect-hunter")}}))
 env=dict(os.environ,CHILLY_HEARTBEAT=str(st)); wd=str(root/"scripts/idle_watchdog.py")
 r=subprocess.run([sys.executable,wd,"lease","ui-ux-design","322"],capture_output=True,text=True,env=env)
 saved=json.loads(st.read_text())["lanes"].get("ui-ux-design",{})
 r2=subprocess.run([sys.executable,wd,"lease","qa-playwright","322"],capture_output=True,text=True,env=env)
 if r.returncode!=2 or "validation cap 3" not in r.stdout or saved.get("lease_until",0)>2000000000 or r2.returncode!=0:
  fails.append(f"validation-cap lease rc={r.returncode} {r.stdout} saved={saved} renew_rc={r2.returncode} {r2.stdout}")
# Defect FAIL 7861607819: verdict SLA honours last_verdict_issue -- a verdict
# for another issue does not satisfy this handoff; matching (#-variant) does.
checks+=1; r,out=stall({"lanes":{"backend":{"last_activity":NOW-5000,"status":"working","issue":"322",
 "handoff_at":NOW-4000,"ack_at":NOW-3900,"last_verdict_at":NOW-100,"last_verdict_issue":"999"}}})
if "verdict_breach" not in [e["kind"] for e in out.get("escalations",[])]:
 fails.append(f"verdict-sla other-issue verdict suppressed breach {out.get('escalations')}")
checks+=1; r,out=stall({"lanes":{"backend":{"last_activity":NOW-5000,"status":"working","issue":"322",
 "handoff_at":NOW-4000,"ack_at":NOW-3900,"last_verdict_at":NOW-100,"last_verdict_issue":"#322"}}})
if out.get("escalations"): fails.append(f"verdict-sla matching verdict breached {out.get('escalations')}")
# Defect FAIL 7861607819: quota hard-stop blocks direct lease, not only wake.
for name,quota in [("hard-stop",{"remaining":4800,"hard_stop_until":9999999999}),
                   ("low-remaining",{"remaining":100,"limit":5000})]:
 checks+=1
 with tempfile.TemporaryDirectory() as td:
  st=pathlib.Path(td)/"heartbeat.json"; st.write_text(json.dumps({"github_quota":quota,"lanes":{}}))
  env=dict(os.environ,CHILLY_HEARTBEAT=str(st))
  r=subprocess.run([sys.executable,str(root/"scripts/idle_watchdog.py"),"lease","backend","322"],capture_output=True,text=True,env=env)
  saved=json.loads(st.read_text())["lanes"].get("backend",{})
  if r.returncode!=2 or "quota" not in r.stdout or saved.get("lease_until"):
   fails.append(f"quota direct-lease {name} rc={r.returncode} {r.stdout} saved={saved}")
checks+=1
with tempfile.TemporaryDirectory() as td:
 st=pathlib.Path(td)/"heartbeat.json"
 st.write_text(json.dumps({"github_quota":{"remaining":4800,"limit":5000,"hard_stop_until":1},"lanes":{}}))
 env=dict(os.environ,CHILLY_HEARTBEAT=str(st))
 r=subprocess.run([sys.executable,str(root/"scripts/idle_watchdog.py"),"lease","backend","322"],capture_output=True,text=True,env=env)
 if r.returncode!=0: fails.append(f"quota healthy lease blocked rc={r.returncode} {r.stdout}")
print("FAIL",fails) if fails else print(f"idle_watchdog ok ({checks} checks, 21 charters)")
sys.exit(1 if fails else 0)
