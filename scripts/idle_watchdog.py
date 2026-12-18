#!/usr/bin/env python3
"""SPEC-033 deterministic idle watchdog. Zero model tokens when silent.
State: $CHILLY_HEARTBEAT or ~/workspace/chilly-factory/heartbeat.json
{"wip_build":int,"lanes":{slug:{"last_activity":epoch,"status":str,
 "lease_until":epoch,"last_wake":epoch,"issue":str}}}
"""
import argparse, fcntl, json, os, pathlib, sys, time
PRIORITY={"defect-hunter":0,"qa-playwright":1,"pentest-security":2,"theme-build":3,"backend":4,"cicd-devsecops":5}
BUILD={"theme-build","backend","supplier-api","ui-ux-design"}
VALIDATION={"qa-playwright","pentest-security","defect-hunter","ui-ux-design"}
RETIRED={"gemini"}  # Gemini retired/removed 2026-12-18 18:02 Asia/Dubai (supersedes SPEC-056 dormant): never assign/wake/call
COOLDOWN=5400  # >60m verdict cycle; 600s caused re-wake churn 10-20m after verdict
KNOWN=set("coordinator product scrum-master sdlc-management architect ui-ux-design theme-build backend supplier-api data-engineering database-admin wordpress-platform cicd-devsecops qa-playwright defect-hunter pentest-security growth-localization support-chatbot payments legal-compliance notion-linear gemini reverse-engineering pull-dispatcher".split())
def derived_wip(lanes,now):
 # SPEC-055 fix 2026-12-18: wip_build is DERIVED from active build leases,
 # never the stored static value (stale 3 starved BUILD lanes for hours).
 return sum(1 for slug,v in lanes.items() if slug in BUILD and slug not in VALIDATION and v.get("lease_until",0)>now)  # ui-ux validation slice exempt+uncounted, never wip 4
def path():
 return pathlib.Path(os.environ.get("CHILLY_HEARTBEAT",pathlib.Path.home()/"workspace/chilly-factory/heartbeat.json"))
def load():
 p=path()
 if not p.exists(): return {"wip_build":0,"lanes":{}}
 try:
  d=json.loads(p.read_text())
  return d if isinstance(d,dict) and isinstance(d.get("lanes",{}),dict) else {"wip_build":0,"lanes":{}}
 except Exception: return {"wip_build":0,"lanes":{}}
def save(d):
 p=path(); p.parent.mkdir(parents=True,exist_ok=True)
 tmp=p.with_suffix(f".tmp{os.getpid()}"); tmp.write_text(json.dumps(d,indent=1)); tmp.replace(p)
def check(now):
 d=load(); lanes=d.get("lanes",{}); idle=[]; wake=[]
 active_leases=sum(1 for slug,v in lanes.items() if slug in KNOWN and slug not in RETIRED and v.get("lease_until",0)>now)
 wip=derived_wip(lanes,now)
 dropped=[slug for slug,v in lanes.items() if slug in KNOWN and slug not in RETIRED and v.get("dropped_lease")]
 for slug,v in lanes.items():
  if slug in RETIRED or slug not in KNOWN: continue
  age=now-v.get("last_activity",0)
  if age>60 and v.get("status")!="blocked-external" and v.get("lease_until",0)<=now:
   idle.append(slug)
   if v.get("lease_until",0)>now: continue
   if v.get("last_wake",0)>0 and now-v.get("last_wake",0)<COOLDOWN and v.get("issue","") in ("",v.get("last_wake_issue"),v.get("last_verdict_issue")): continue  # dedupe issue+verdict; unknown issue = conservative
   if v.get("last_verdict_at",0)>0 and now-v.get("last_verdict_at",0)<COOLDOWN and v.get("issue","")==v.get("last_verdict_issue"): continue
   if slug in BUILD and slug not in VALIDATION and wip>=3: continue
   wake.append({"lane":slug,"idle_secs":int(age),"issue":v.get("issue","")})
 wake.sort(key=lambda w:(PRIORITY.get(w["lane"],9),-w["idle_secs"]))
 # SPEC-055: validation cap (3 parallel slices) is separate from Build WIP/lease
 # cap; a full build lease pool must never starve In Review validators.
 val_leases=sum(1 for slug,v in lanes.items() if slug in VALIDATION and v.get("lease_until",0)>now)
 val=[w for w in wake if w["lane"] in VALIDATION][:max(0,3-val_leases)]
 nonval_leases=sum(1 for slug,v in lanes.items() if slug in KNOWN and slug not in VALIDATION and slug not in RETIRED and v.get("lease_until",0)>now)
 other=[w for w in wake if w["lane"] not in VALIDATION][:max(0,3-nonval_leases)]  # SPEC-055: validation cap separate; validation leases must not shrink other-lane cap
 wake=sorted(val+other,key=lambda w:(PRIORITY.get(w["lane"],9),-w["idle_secs"]))
 return {"now":now,"idle_count":len(idle),"idle":sorted(idle),"wake":wake,"active_leases":active_leases,"wip_build":wip,"dropped_leases":dropped,"retired":sorted(RETIRED & set(lanes))}
def main():
 ap=argparse.ArgumentParser(); sub=ap.add_subparsers(dest="cmd",required=True)
 c=sub.add_parser("check"); c.add_argument("--now",type=float,default=time.time()); c.add_argument("--mark-wake",action="store_true")
 h=sub.add_parser("heartbeat"); h.add_argument("slug"); h.add_argument("status",nargs="?",default="working")
 l=sub.add_parser("lease"); l.add_argument("slug"); l.add_argument("issue"); l.add_argument("--minutes",type=int,default=30)
 r=sub.add_parser("release"); r.add_argument("slug"); r.add_argument("status",nargs="?",default="idle"); r.add_argument("--verdict",action="store_true")
 a=ap.parse_args(); now=time.time()
 if a.cmd=="check":
  out=check(a.now)
  d0=load()
  if d0.get("wip_build")!=out["wip_build"]: d0["wip_build"]=out["wip_build"]; save(d0)
  if a.mark_wake and out["wake"]:
   d=load()
   for w in out["wake"]: d["lanes"][w["lane"]].update(last_wake=a.now,last_wake_issue=w["issue"])
   save(d)
  print(json.dumps(out)); return 0
 if a.slug not in KNOWN: print(json.dumps({"error":f"unknown lane {a.slug}"})); return 2
 if a.slug in RETIRED and a.cmd in ("lease","heartbeat"): print(json.dumps({"error":f"retired lane {a.slug}: Gemini retired/removed, never assign/wake/call"})); return 2
 d=load(); lane=d.setdefault("lanes",{}).setdefault(a.slug,{})
 if a.cmd=="lease" and a.slug in BUILD and a.slug not in VALIDATION and lane.get("lease_until",0)<=now and derived_wip(d["lanes"],now)>=3:
  print(json.dumps({"error":"build WIP cap 3 reached","wip_build":derived_wip(d["lanes"],now)})); return 2
 if a.cmd=="heartbeat":
  # dropped-lease prevention: heartbeat never clears an active lease/verdict duty
  lane.update(last_activity=now,status="working" if lane.get("lease_until",0)>now else a.status)
 elif a.cmd=="lease": lane.update(last_activity=now,status="working",lease_until=now+max(1,min(120,a.minutes))*60,issue=a.issue,dropped_lease=False)
 elif a.cmd=="release":
  dropped=lane.get("lease_until",0)>now and not a.verdict
  lane.update(last_activity=now,status=a.status,lease_until=0,dropped_lease=bool(dropped))
  if a.verdict: lane.update(last_verdict_at=now,last_verdict_issue=lane.get("issue",""))
 d["wip_build"]=derived_wip(d["lanes"],now); save(d); print(json.dumps({a.slug:lane,"wip_build":d["wip_build"]})); return 0
if __name__=="__main__":
 # per-process flock: parallel lanes must not overwrite shared heartbeat.json
 _lock=path().with_suffix(".lock"); _lock.parent.mkdir(parents=True,exist_ok=True)
 with open(_lock,"w") as _f:
  fcntl.flock(_f,fcntl.LOCK_EX); sys.exit(main())
