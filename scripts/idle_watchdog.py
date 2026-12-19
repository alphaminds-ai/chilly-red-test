#!/usr/bin/env python3
"""SPEC-033 deterministic idle watchdog. Zero model tokens when silent.
State: $CHILLY_HEARTBEAT or ~/workspace/chilly-factory/heartbeat.json
{"wip_build":int,
 "focus_mode":{"enabled":bool,"priority":1,"allowed_lanes":[slug],
               "paused_lanes":[slug]},
 "lanes":{slug:{"last_activity":epoch,"status":str,"lease_until":epoch,
                 "last_wake":epoch,"issue":str,"priority":int}}}

Focus mode (#267): when enabled, only Priority 1 work is live. A lane is
focus-paused unless it is in focus_mode.allowed_lanes or its lane priority
equals focus_mode.priority (default 1); an explicit paused_lanes entry or
a paused status/flag always wins. Focus-paused lanes are never counted
idle, never woken, and their leases/dropped leases do not consume caps.
Lane-level paused status/flags are honoured even without focus_mode.

Retired lanes (#266): Gemini is retired/removed (SPEC-060, superseding
SPEC-056 dormant) -- absent from KNOWN, never spawned/notified/woken, and
a stale retired heartbeat lane is ignored and pruned on save. There is no
"""
import argparse, fcntl, hashlib, json, math, os, pathlib, sys, time
PRIORITY={"defect-hunter":0,"qa-playwright":1,"pentest-security":2,"theme-build":3,"backend":4,"cicd-devsecops":5}
BUILD={"theme-build","backend","supplier-api","ui-ux-design"}
VALIDATION={"qa-playwright","pentest-security","defect-hunter","ui-ux-design"}
RETIRED={"gemini"}  # retired/removed, not a lane; never spawn/notify/wake
PAUSED_STATUSES={"paused","focus-paused","focus_paused"}
CAPS={"active":9,"build":3,"validation":3,"ready":6,"design":2,"staging":2}
DESIGN={"architect","ui-ux-design"}; STAGING={"cicd-devsecops","wordpress-platform"}
ACK_SLA=900; VERDICT_SLA=3600; DASHBOARD_MAX_AGE=600; RUNNER_QUEUE_MAX=900
COOLDOWN=5400  # >60m verdict cycle; 600s caused re-wake churn 10-20m after verdict
KNOWN=set("coordinator product scrum-master sdlc-management architect ui-ux-design theme-build backend supplier-api data-engineering database-admin wordpress-platform cicd-devsecops qa-playwright defect-hunter pentest-security growth-localization support-chatbot payments legal-compliance notion-linear reverse-engineering pull-dispatcher".split())
def _num(v):
 # Malformed heartbeat numbers (inf/nan/1e999/huge) must never crash int()
 # conversions or comparisons downstream: non-finite is treated as 0.
 try:
  if isinstance(v,bool): return 0
  f=float(v)
  return f if math.isfinite(f) else 0
 except Exception: return 0
def _finite_or_none(v):
 if isinstance(v,bool) or v is None: return None
 try:
  f=float(v)
  return f if math.isfinite(f) else None
 except Exception: return None
def _issue_key(v):
 # Cooldown dedupe canonical form: '#246', '246', ' #246 ' are one issue.
 return str(v or "").strip().lower().replace("#","").replace(" ","")
def _lane(v):
 # Malformed lane (str/list/None/bad types) must never crash the watchdog.
 if not isinstance(v,dict): return {}
 out=dict(v)
 for k in ("last_activity","lease_until","last_wake","last_verdict_at","handoff_at","ack_at","ack_due","verdict_due"):
  out[k]=_num(out.get(k,0))
 for k in ("status","issue","last_wake_issue","last_verdict_issue"):
  if k in out and not isinstance(out[k],str): out[k]=str(out[k])
 return out
def _priority(value):
 if isinstance(value,bool): return None
 if isinstance(value,(int,float)):
  f=_finite_or_none(value); return int(f) if f is not None else None
 if isinstance(value,str):
  s=value.strip().lower().replace("priority","").replace(":","").replace("-","").replace("_","").replace(" ","")
  if s.startswith("p"): s=s[1:]
  if s.isdigit(): return int(s)
 return None
def focus_config(d):
 raw=d.get("focus_mode",False)
 if isinstance(raw,bool): raw={"enabled":raw}
 if not isinstance(raw,dict): raw={}
 allowed=raw.get("allowed_lanes") or raw.get("allow") or []
 paused=raw.get("paused_lanes") or raw.get("paused") or []
 if not isinstance(allowed,(list,tuple,set)): allowed=[allowed]
 if not isinstance(paused,(list,tuple,set)): paused=[paused]
 return {"enabled":bool(raw.get("enabled",False)),
         "priority":_priority(raw.get("priority",1)) or 1,
         "allowed_lanes":sorted({str(x) for x in allowed} & KNOWN),
         "paused_lanes":sorted({str(x) for x in paused} & KNOWN)}
def is_paused(slug,v,focus):
 if slug in focus["paused_lanes"]: return True
 if isinstance(v,dict) and (v.get("focus_paused") or v.get("paused")
        or str(v.get("status","")).strip().lower() in PAUSED_STATUSES): return True
 if not focus["enabled"]: return False
 if slug in focus["allowed_lanes"]: return False
 return _priority(v.get("priority",v.get("focus_priority")))!=focus["priority"]
def live_lanes(d):
 # Retired/unknown heartbeat lanes and focus-paused lanes are not live:
 # excluded from idle, wake, lease/WIP caps and dropped-lease reporting.
 focus=focus_config(d); lanes={s:_lane(v) for s,v in (d.get("lanes") or {}).items() if isinstance(v,dict)} if isinstance(d.get("lanes"),dict) else {}  # malformed lane: excluded, never woken/crashes
 paused=sorted(s for s,v in lanes.items() if s in KNOWN and is_paused(s,v,focus))
 live={s:v for s,v in lanes.items() if s in KNOWN and s not in paused}
 return focus,paused,live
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
  if isinstance(d,dict) and isinstance(d.get("lanes",{}),dict): return d
  raise ValueError("heartbeat root/lanes not an object")
 except Exception:
  # Corrupt heartbeat: quarantine a copy for recovery; never silently
  # reset-and-overwrite the only state (leases/verdicts would be lost).
  backup=p.with_name(p.name+f".corrupt-{int(time.time())}")
  try:
   if not backup.exists(): backup.write_bytes(p.read_bytes())
  except Exception: backup=None
  return {"wip_build":0,"lanes":{},"_corrupt_backup":str(backup) if backup else None}
def save(d):
 d={k:v for k,v in d.items() if not str(k).startswith("_")}
 if not isinstance(d.get("lanes"),dict): d["lanes"]={}
 d["lanes"]={s:_lane(v) for s,v in d["lanes"].items()}
 # Prune retired lanes so a stale heartbeat entry cannot resurrect one.
 lanes=d.get("lanes",{})
 for slug in [s for s in lanes if s in RETIRED]: del lanes[slug]
 p=path(); p.parent.mkdir(parents=True,exist_ok=True)
 tmp=p.with_suffix(f".tmp{os.getpid()}-{int(time.time()*1000)}"); tmp.write_text(json.dumps(d,indent=1)); tmp.replace(p)
def fingerprint(kind,lane="",issue=""):
 # Alert dedup fingerprint: same condition+lane+issue is one alert.
 return hashlib.sha256(f"{kind}|{lane}|{_issue_key(issue)}".encode()).hexdigest()[:12]
def _quota(d,now):
 # Single quota gate for wake AND direct lease: hard-stop/low remaining
 # blocks spawning however it is attempted. Malformed values are unknown
 # (None), never invented as 0-remaining or as healthy.
 quota_in=d.get("github_quota") if isinstance(d.get("github_quota"),dict) else {}
 rem=_finite_or_none(quota_in.get("remaining"))
 remaining=int(rem) if rem is not None else None
 hard_stop=_finite_or_none(quota_in.get("hard_stop_until")) or 0
 lim=_finite_or_none(quota_in.get("limit"))
 return {"remaining":remaining,"limit":int(lim) if lim is not None else None,
  "hard_stop_until":hard_stop or None,
  "alert":bool(remaining is not None and remaining<1000),
  "spawn_blocked":bool((hard_stop and hard_stop>now) or (remaining is not None and remaining<500))}
def stall_checks(d,lanes,now,wip,val_leases,active_leases):
 # Deterministic stall audit (2026-12-19): caps, ack/verdict SLA, dashboard
 # freshness, GitHub quota snapshot, hosted runner queue, alert recovery.
 # Inputs are heartbeat snapshots only -- zero API calls, unknown stays
 # unknown (None), never invented as a breach or as healthy.
 esc=[]
 def add(kind,lane="",issue="",detail=None):
  e={"kind":kind,"lane":lane,"issue":str(issue or ""),"fingerprint":fingerprint(kind,lane,issue)}
  if detail: e["detail"]=detail
  if e["fingerprint"] not in {x["fingerprint"] for x in esc}: esc.append(e)
 q=d.get("queues") or d.get("packages") or {}
 if not isinstance(q,dict): q={}
 def qnum(k):
  return int(_num(q[k])) if k in q else None
 leased=lambda group: sum(1 for s2,v in lanes.items() if s2 in group and v.get("lease_until",0)>now)
 counts={"active":qnum("active") if qnum("active") is not None else active_leases,
  "build":wip,"validation":val_leases,"ready":qnum("ready"),
  "design":qnum("design") if qnum("design") is not None else leased(DESIGN),
  "staging":qnum("staging") if qnum("staging") is not None else leased(STAGING)}
 breaches={k:{"count":v,"cap":CAPS[k]} for k,v in counts.items() if v is not None and v>CAPS[k]}
 for k in breaches: add("cap_breach",issue=k,detail=breaches[k])
 for slug,v in sorted(lanes.items()):
  handoff=_num(v.get("handoff_at")); ack=_num(v.get("ack_at"))
  ack_due=_num(v.get("ack_due")) or (handoff+ACK_SLA if handoff else 0)
  verdict_due=_num(v.get("verdict_due")) or (handoff+VERDICT_SLA if handoff else 0)
  verdict=_num(v.get("last_verdict_at"))
  if handoff and not ack and ack_due and now>ack_due:
   add("ack_breach",slug,v.get("issue"),{"ack_due":ack_due,"overdue_secs":int(now-ack_due)})
  elif handoff and verdict_due and now>verdict_due and (verdict<handoff or _issue_key(v.get("last_verdict_issue"))!=_issue_key(v.get("issue"))):
   add("verdict_breach",slug,v.get("issue"),{"verdict_due":verdict_due,"overdue_secs":int(now-verdict_due)})
  if v.get("status")=="working" and 0<v.get("lease_until",0)<=now and (verdict<v.get("lease_until",0) or _issue_key(v.get("last_verdict_issue"))!=_issue_key(v.get("issue"))):
   # Expired working lease with no verdict: stalled, not silently idle.
   if not any(e["lane"]==slug and e["kind"] in ("ack_breach","verdict_breach") for e in esc):
    add("expired_lease",slug,v.get("issue"),{"lease_until":v.get("lease_until")})
 dash_at=_num(d.get("dashboard_updated_at") or (d.get("dashboard") or {}).get("updated_at") if isinstance(d.get("dashboard"),dict) else d.get("dashboard_updated_at"))
 dashboard={"updated_at":dash_at or None,"age_secs":int(now-dash_at) if dash_at else None,
  "max_age_secs":DASHBOARD_MAX_AGE,"stale":(now-dash_at>DASHBOARD_MAX_AGE) if dash_at else None}
 if dashboard["stale"]: add("dashboard_stale",detail={"age_secs":dashboard["age_secs"]})
 quota_in=d.get("github_quota") if isinstance(d.get("github_quota"),dict) else {}
 quota=_quota(d,now)
 if quota["spawn_blocked"]: add("quota_hard_stop",detail={"remaining":quota["remaining"],"hard_stop_until":quota["hard_stop_until"]})
 budgets=quota_in.get("budgets") if isinstance(quota_in.get("budgets"),dict) else {}
 for name,b in sorted(budgets.items()):
  if isinstance(b,dict) and _num(b.get("used"))>_num(b.get("limit"))>0:
   add("quota_budget",issue=name,detail={"used":b.get("used"),"limit":b.get("limit")})
 runner=d.get("runner_queue") if isinstance(d.get("runner_queue"),dict) else {}
 runner_out={"queued":int(_num(runner.get("queued"))) if runner else None,
  "runs_on":runner.get("runs_on"),"oldest_queued_at":_num(runner.get("oldest_queued_at")) or None}
 if runner and runner.get("runs_on") not in (None,"ubuntu-latest"):
  add("runner_not_hosted",detail={"runs_on":runner.get("runs_on")})
 if runner_out["queued"] and runner_out["oldest_queued_at"] and now-runner_out["oldest_queued_at"]>RUNNER_QUEUE_MAX:
  add("runner_queue_stall",detail={"queued":runner_out["queued"],"age_secs":int(now-runner_out["oldest_queued_at"])})
 live_fps={e["fingerprint"] for e in esc}; seen=set(); to_close=[]
 for a in d.get("alerts") if isinstance(d.get("alerts"),list) else []:
  if not isinstance(a,dict) or str(a.get("status","open")).lower() in ("closed","resolved"): continue
  fp=str(a.get("fingerprint") or fingerprint(a.get("kind",""),a.get("lane",""),a.get("issue","")))
  if str(a.get("run_conclusion","")).lower()=="success" and "fail" in str(a.get("kind","")):
   reason="false_alert_success"  # #300/PR301: success run must not alert
  elif fp in seen: reason="duplicate"
  elif fp not in live_fps: reason="stale_recovered"
  else: seen.add(fp); continue
  seen.add(fp); _id=a.get("id"); to_close.append({"id":_id if isinstance(_id,(str,int)) and not isinstance(_id,bool) else (str(_id) if _id is not None else None),"fingerprint":fp,"reason":reason})
 return {"caps":CAPS,"queue_counts":counts,"cap_breaches":breaches,
  "escalations":esc,"dashboard":dashboard,"quota":quota,
  "spawn_blocked":quota["spawn_blocked"],"runner_queue":runner_out,
  "alerts_to_close":to_close}

def check(now):
 d=load(); focus,paused,lanes=live_lanes(d); idle=[]; wake=[]
 active_leases=sum(1 for v in lanes.values() if v.get("lease_until",0)>now)
 wip=derived_wip(lanes,now)
 dropped=[slug for slug,v in lanes.items() if v.get("dropped_lease")]
 for slug,v in lanes.items():
  age=now-v.get("last_activity",0)
  if age>60 and v.get("status")!="blocked-external" and v.get("lease_until",0)<=now:
   idle.append(slug)
   if v.get("last_wake",0)>0 and now-v.get("last_wake",0)<COOLDOWN and _issue_key(v.get("issue","")) in ("",_issue_key(v.get("last_wake_issue")),_issue_key(v.get("last_verdict_issue"))): continue  # dedupe issue+verdict; unknown issue = conservative
   if v.get("last_verdict_at",0)>0 and now-v.get("last_verdict_at",0)<COOLDOWN and _issue_key(v.get("issue",""))==_issue_key(v.get("last_verdict_issue")): continue
   if slug in BUILD and slug not in VALIDATION and wip>=3: continue
   wake.append({"lane":slug,"idle_secs":int(age),"issue":v.get("issue","")})
 wake.sort(key=lambda w:(PRIORITY.get(w["lane"],9),-w["idle_secs"]))
 # SPEC-055: validation cap (3 parallel slices) is separate from Build WIP/lease
 # cap; a full build lease pool must never starve In Review validators.
 val_leases=sum(1 for slug,v in lanes.items() if slug in VALIDATION and v.get("lease_until",0)>now)
 val=[w for w in wake if w["lane"] in VALIDATION][:max(0,3-val_leases)]
 nonval_leases=sum(1 for slug,v in lanes.items() if slug not in VALIDATION and v.get("lease_until",0)>now)
 other=[w for w in wake if w["lane"] not in VALIDATION][:max(0,3-nonval_leases)]  # SPEC-055: validation cap separate; validation leases must not shrink other-lane cap
 wake=sorted(val+other,key=lambda w:(PRIORITY.get(w["lane"],9),-w["idle_secs"]))
 stall=stall_checks(d,lanes,now,wip,val_leases,active_leases)
 if stall["spawn_blocked"]: wake=[]  # quota hard-stop: escalate, never spawn
 return {**stall,"now":now,"idle_count":len(idle),"idle":sorted(idle),"wake":wake,
         "active_leases":active_leases,"wip_build":wip,"dropped_leases":dropped,
         "focus_mode":focus,"focus_paused":paused,"paused_count":len(paused),
         "retired":sorted(RETIRED & set(d.get("lanes",{}) if isinstance(d.get("lanes"),dict) else {})),"corrupt_backup":d.get("_corrupt_backup")}
def main():
 ap=argparse.ArgumentParser(); sub=ap.add_subparsers(dest="cmd",required=True)
 c=sub.add_parser("check"); c.add_argument("--now",type=float,default=time.time()); c.add_argument("--mark-wake",action="store_true")
 h=sub.add_parser("heartbeat"); h.add_argument("slug"); h.add_argument("status",nargs="?",default="working"); h.add_argument("--priority",type=int)
 l=sub.add_parser("lease"); l.add_argument("slug"); l.add_argument("issue"); l.add_argument("--minutes",type=int,default=30); l.add_argument("--priority",type=int); l.add_argument("--handoff-at",type=float)
 r=sub.add_parser("release"); r.add_argument("slug"); r.add_argument("status",nargs="?",default="idle"); r.add_argument("--verdict",action="store_true")
 f=sub.add_parser("focus"); f.add_argument("--off",action="store_true"); f.add_argument("--priority",type=int,default=1); f.add_argument("--allow",default=""); f.add_argument("--pause",default="")
 a=ap.parse_args(); now=time.time()
 if a.cmd=="check":
  out=check(a.now)
  d0=load()
  if d0.get("wip_build")!=out["wip_build"] or out["retired"]:
   d0["wip_build"]=out["wip_build"]; save(d0)  # save also prunes retired lanes
  if a.mark_wake and out["wake"]:
   d=load()
   for w in out["wake"]: d["lanes"][w["lane"]].update(last_wake=a.now,last_wake_issue=w["issue"])
   save(d)
  print(json.dumps(out)); return 0
 if a.cmd=="focus":
  allow=[s for s in a.allow.split(",") if s]; pause=[s for s in a.pause.split(",") if s]
  unknown=[s for s in allow+pause if s not in KNOWN]
  if unknown: print(json.dumps({"error":f"unknown lane {unknown[0]}"})); return 2
  d=load(); d["focus_mode"]={"enabled":not a.off,"priority":a.priority,
                             "allowed_lanes":sorted(set(allow)),"paused_lanes":sorted(set(pause))}
  focus,paused,live=live_lanes(d); d["wip_build"]=derived_wip(live,now); save(d)
  print(json.dumps({"focus_mode":focus,"focus_paused":paused,"wip_build":d["wip_build"]})); return 0
 if a.slug in RETIRED: print(json.dumps({"error":f"retired lane {a.slug}: retired/removed, never spawn/notify/wake"})); return 2
 if a.slug not in KNOWN: print(json.dumps({"error":f"unknown lane {a.slug}"})); return 2
 d=load()
 if not isinstance(d.get("lanes"),dict): d["lanes"]={}
 lane=_lane(d["lanes"].get(a.slug)); d["lanes"][a.slug]=lane
 focus,paused,live=live_lanes(d)
 if a.cmd=="lease" and a.slug in paused and is_paused(a.slug,{**lane,"status":"working","paused":False,"focus_paused":False,"priority":a.priority if a.priority is not None else lane.get("priority")},focus):
  print(json.dumps({"error":f"lane {a.slug} is focus-paused; Priority {focus['priority']} only","focus_paused":paused})); return 2
 if a.cmd=="lease" and _quota(d,now)["spawn_blocked"]:
  print(json.dumps({"error":"quota hard-stop: spawn blocked","quota":_quota(d,now)})); return 2
 if a.cmd=="lease" and lane.get("lease_until",0)<=now:
  _leased=lambda g: sum(1 for s2,v in live.items() if s2 in g and v.get("lease_until",0)>now)
  if a.slug in VALIDATION and _leased(VALIDATION)>=CAPS["validation"]:
   print(json.dumps({"error":"validation cap 3 reached","caps":CAPS})); return 2
  if sum(1 for v in live.values() if v.get("lease_until",0)>now)>=CAPS["active"]:
   print(json.dumps({"error":"active cap 9 reached","caps":CAPS})); return 2
  if a.slug in DESIGN and _leased(DESIGN)>=CAPS["design"]:
   print(json.dumps({"error":"design cap 2 reached","caps":CAPS})); return 2
  if a.slug in STAGING and _leased(STAGING)>=CAPS["staging"]:
   print(json.dumps({"error":"staging cap 2 reached","caps":CAPS})); return 2
 if a.cmd=="lease" and a.slug in BUILD and a.slug not in VALIDATION and lane.get("lease_until",0)<=now and derived_wip(live,now)>=3:
  print(json.dumps({"error":"build WIP cap 3 reached","wip_build":derived_wip(live,now)})); return 2
 if a.cmd=="heartbeat":
  # dropped-lease prevention: heartbeat never clears an active lease/verdict duty
  lane.update(last_activity=now,status="working" if lane.get("lease_until",0)>now else a.status)
  if a.priority is not None: lane["priority"]=a.priority
 elif a.cmd=="lease":
  _h=a.handoff_at or now
  lane.update(last_activity=now,status="working",lease_until=now+max(1,min(120,a.minutes))*60,issue=a.issue,dropped_lease=False,handoff_at=_h,ack_at=now,ack_due=_h+ACK_SLA,verdict_due=_h+VERDICT_SLA)
  if a.priority is not None: lane["priority"]=a.priority
 elif a.cmd=="release":
  dropped=lane.get("lease_until",0)>now and not a.verdict
  lane.update(last_activity=now,status=a.status,lease_until=0,dropped_lease=bool(dropped))
  if a.verdict: lane.update(last_verdict_at=now,last_verdict_issue=lane.get("issue",""))
 focus,paused,live=live_lanes(d); d["wip_build"]=derived_wip(live,now); save(d)
 print(json.dumps({a.slug:lane,"wip_build":d["wip_build"]})); return 0
if __name__=="__main__":
 # per-process flock: parallel lanes must not overwrite shared heartbeat.json
 _lock=path().with_suffix(".lock"); _lock.parent.mkdir(parents=True,exist_ok=True)
 with open(_lock,"w") as _f:
  fcntl.flock(_f,fcntl.LOCK_EX); sys.exit(main())
