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
print("FAIL",fails) if fails else print(f"idle_watchdog ok ({checks} checks, 21 charters)")
sys.exit(1 if fails else 0)
