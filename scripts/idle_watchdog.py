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

Dispatcher guardrails: a validator lane with handover_issue/handover_head
and no verdict is protected from reassignment -- never generically woken,
leasing it to a different issue is rejected, leasing the same issue is the
respawn path. Dropped/stale leases and unacked handovers appear in check
output `respawn` with dedupe keys and 15/30/60 escalation
(respawn/escalate_coordinator/escalate_coordinator_architect), validation
respawns bounded by cap 3 (excess in respawn_queued_cap). Dispatcher caps
active9 build3 validation3 ready6 design2 staging2 are enforced on lease
(excess rejected queued_cap, own-lease renewal exempt) and reported in
check `caps`; wake excess queues in wake_queued_cap, never silently
dropped or spawned over cap. Parked Backlog (parked_issues) never wakes
or leases (parked_suppressed). A first lease never sets the respawn
dedupe key; the key carries the drop/handover epoch, so a lease dropped
minutes after leasing still respawns the same owner (#334). Countable
HANDOFF/ACK/VERDICT classification lives in scripts/dispatcher_guardrails.py.

Retired lanes (#266): Gemini is retired/removed (SPEC-060, superseding
SPEC-056 dormant) -- absent from KNOWN, never spawned/notified/woken, and
a stale retired heartbeat lane is ignored and pruned on save. There is no
"""
import argparse, fcntl, json, os, pathlib, re, sys, time
PRIORITY={"defect-hunter":0,"qa-playwright":1,"pentest-security":2,"theme-build":3,"backend":4,"cicd-devsecops":5}
BUILD={"theme-build","backend","supplier-api","ui-ux-design"}
VALIDATION={"qa-playwright","pentest-security","defect-hunter","ui-ux-design"}
DESIGN={"ui-ux-design","architect"}  # ui-ux dual-purpose: counts design+validation
STAGING={"cicd-devsecops","wordpress-platform"}
CAPS={"active":9,"build":3,"validation":3,"ready":6,"design":2,"staging":2}
STATIONS={"build":BUILD-VALIDATION,"validation":VALIDATION,"design":DESIGN,"staging":STAGING}
RETIRED={"gemini"}  # retired/removed, not a lane; never spawn/notify/wake
PAUSED_STATUSES={"paused","focus-paused","focus_paused"}
COOLDOWN=5400  # >60m verdict cycle; 600s caused re-wake churn 10-20m after verdict
KNOWN=set("coordinator product scrum-master sdlc-management architect ui-ux-design theme-build backend supplier-api data-engineering database-admin wordpress-platform cicd-devsecops qa-playwright defect-hunter pentest-security growth-localization support-chatbot payments legal-compliance notion-linear reverse-engineering pull-dispatcher".split())
def _num(v):
 try:
  if isinstance(v,bool): return 0
  return float(v)
 except Exception: return 0
def _issue_key(v):
 # Cooldown dedupe canonical form: '#246', '246', ' #246 ' are one issue.
 return str(v or "").strip().lower().replace("#","").replace(" ","")
def _lane(v):
 # Malformed lane (str/list/None/bad types) must never crash the watchdog.
 if not isinstance(v,dict): return {}
 out=dict(v)
 for k in ("last_activity","lease_until","last_wake","last_verdict_at","handover_at","dropped_at","last_respawn_at"):
  out[k]=_num(out.get(k,0))
 for k in ("status","issue","last_wake_issue","last_verdict_issue"):
  if k in out and not isinstance(out[k],str): out[k]=str(out[k])
 return out
def _priority(value):
 if isinstance(value,bool): return None
 if isinstance(value,(int,float)): return int(value)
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
def parked_issues(d):
 raw=d.get("parked_issues") or []
 if isinstance(raw,dict): raw=list(raw)
 if isinstance(raw,(str,int)): raw=[raw]
 return sorted({str(x).strip().lstrip("#") for x in raw if str(x).strip()})
def _parked_keys(value):
 # Canonical issue keys: every digit run is an issue-number token, so
 # '267', '#267', '0267', '267-focus-cleanup', 'ALP-53-#267' and free-form
 # '267.0'/'267abc'/'267/' all carry parked issue 267, while '1267'/'2670'
 # are different numbers and never match. Fail closed on malformed pointers.
 raw=str(value or "").strip().lower(); keys={raw.lstrip("#")} if raw else set()
 for m in re.finditer(r"\d+",raw):
  keys.add(str(int(m.group(0))))
 return keys
def is_parked(value,parked):
 parked_keys=set()
 for item in parked or (): parked_keys |= _parked_keys(item)
 return bool(_parked_keys(value) & parked_keys)
def _lane_parked(v,parked):
 return is_parked(v.get("handover_issue"),parked) or is_parked(v.get("issue"),parked)
def caps_report(lanes,now,ready_used=0):
 out={"active":{"used":sum(1 for v in lanes.values() if v.get("lease_until",0)>now),"cap":CAPS["active"]}}
 for name,members in STATIONS.items():
  out[name]={"used":sum(1 for slug,v in lanes.items() if slug in members and v.get("lease_until",0)>now),"cap":CAPS[name]}
 out["ready"]={"used":min(CAPS["ready"],ready_used),"cap":CAPS["ready"],"demand":ready_used}
 return out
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
def protected_validators(lanes):
 return sorted(slug for slug,v in lanes.items() if slug in VALIDATION
               and v.get("handover_issue") and not v.get("handover_verdict"))
def _escalation(age_secs):
 return "escalate_coordinator_architect" if age_secs>=3600 else "escalate_coordinator" if age_secs>=1800 else "respawn"
def respawn_plan(lanes,now,parked=()):
 plan=[]; suppressed=[]; queued=[]; parked_entries=[]
 val_active=sum(1 for slug,v in lanes.items() if slug in VALIDATION and v.get("lease_until",0)>now)
 slots=max(0,3-val_active)
 for slug in sorted(lanes,key=lambda x:(PRIORITY.get(x,9),x)):
  v=lanes[slug]; reason=None; since=None
  if v.get("dropped_lease"):
   reason,since="dropped_lease",v.get("dropped_at") or v.get("last_activity",now)
  elif slug in VALIDATION and v.get("handover_issue") and not v.get("handover_verdict") and not v.get("handover_acked") and v.get("handover_at") and now-v["handover_at"]>=900:
   reason,since="unacknowledged_handover",v["handover_at"]
  elif v.get("lease_until") and v["lease_until"]<=now and v.get("status")=="working" and v.get("issue"):
   reason,since="stale_lease",v["lease_until"]
  if not reason: continue
  issue=v.get("handover_issue") or v.get("issue","")
  if _lane_parked(v,parked):
   # Parked Backlog is never respawned or queued, and must not consume
   # validation/ready/active candidate budget; report it once instead.
   parked_entries.append({"lane":slug,"issue":str(issue)}); continue
  age=max(0,now-since); esc=_escalation(age)
  key=f"{slug}:{_issue_key(issue)}:{esc}:{int(since)}"  # drop epoch: a new drop is never deduped by an earlier lease
  entry={"lane":slug,"issue":issue,"reason":reason,"age_secs":int(age),"escalation":esc,"dedupe_key":key}
  if v.get("last_respawn_key")==key: suppressed.append(entry)
  elif slug in VALIDATION and len([x for x in plan if x["lane"] in VALIDATION])>=slots: queued.append(entry)
  else: plan.append(entry)
 return plan,suppressed,queued,parked_entries
def check(now):
 d=load(); focus,paused,lanes=live_lanes(d); idle=[]; wake=[]; parked=parked_issues(d); parked_suppressed=[]
 active_leases=sum(1 for v in lanes.values() if v.get("lease_until",0)>now)
 wip=derived_wip(lanes,now)
 dropped=[slug for slug,v in lanes.items() if v.get("dropped_lease") and not _lane_parked(v,parked)]
 protected=[slug for slug in protected_validators(lanes) if not _lane_parked(lanes[slug],parked)]
 respawn,respawn_suppressed,respawn_queued,parked_respawn=respawn_plan(lanes,now,parked)
 for entry in parked_respawn:
  if entry["lane"] not in {x["lane"] for x in parked_suppressed}: parked_suppressed.append(entry)
 # ready6 + active9 bound ALL candidates (wake+respawn); excess queues.
 candidate_budget=max(0,min(CAPS["ready"],CAPS["active"]-active_leases))
 ready_demand=len(respawn)
 if len(respawn)>candidate_budget:
  cap_name="active" if CAPS["active"]-active_leases<CAPS["ready"] else "ready"
  respawn_queued+=[{**x,"queued_cap":True,"cap":cap_name} for x in respawn[candidate_budget:]]
  respawn=respawn[:candidate_budget]
 for slug,v in lanes.items():
  age=now-v.get("last_activity",0)
  if age>60 and v.get("lease_until",0)<=now and is_parked(v.get("issue"),parked):
   entry={"lane":slug,"issue":str(v.get("issue",""))}
   if slug not in {x["lane"] for x in parked_suppressed}: parked_suppressed.append(entry)
   continue
  if age>60 and v.get("status")!="blocked-external" and v.get("lease_until",0)<=now:
   idle.append(slug)
   if v.get("last_wake",0)>0 and now-v.get("last_wake",0)<COOLDOWN and _issue_key(v.get("issue","")) in ("",_issue_key(v.get("last_wake_issue")),_issue_key(v.get("last_verdict_issue"))): continue  # dedupe issue+verdict; unknown issue = conservative
   if v.get("last_verdict_at",0)>0 and now-v.get("last_verdict_at",0)<COOLDOWN and _issue_key(v.get("issue",""))==_issue_key(v.get("last_verdict_issue")): continue
   if slug in protected: continue  # reserved for its handover; respawn path only
   if slug in BUILD and slug not in VALIDATION and wip>=3: continue
   wake.append({"lane":slug,"idle_secs":int(age),"issue":v.get("issue","")})
 wake.sort(key=lambda w:(PRIORITY.get(w["lane"],9),-w["idle_secs"]))
 # SPEC-055: validation cap (3 parallel slices) is separate from Build WIP/lease
 # cap; a full build lease pool must never starve In Review validators.
 val_leases=sum(1 for slug,v in lanes.items() if slug in VALIDATION and v.get("lease_until",0)>now)
 val_candidates=[w for w in wake if w["lane"] in VALIDATION]
 val=val_candidates[:max(0,CAPS["validation"]-val_leases)]
 queued=[{**w,"queued_cap":True,"cap":"validation"} for w in val_candidates[len(val):]]
 nonval_leases=sum(1 for slug,v in lanes.items() if slug not in VALIDATION and v.get("lease_until",0)>now)
 other_candidates=[w for w in wake if w["lane"] not in VALIDATION]
 other=other_candidates[:max(0,3-nonval_leases)]  # SPEC-055: validation cap separate; validation leases must not shrink other-lane cap
 queued+=[{**w,"queued_cap":True,"cap":"other"} for w in other_candidates[len(other):]]
 wake=sorted(val+other,key=lambda w:(PRIORITY.get(w["lane"],9),-w["idle_secs"]))
 ready_demand+=len(wake)+len(queued)
 ready_slots=max(0,candidate_budget-len(respawn))
 cap_name="active" if CAPS["active"]-active_leases<CAPS["ready"] else "ready"
 queued+=[{**w,"queued_cap":True,"cap":cap_name} for w in wake[ready_slots:]]
 wake=wake[:ready_slots]
 return {"now":now,"idle_count":len(idle),"idle":sorted(idle),"wake":wake,
         "active_leases":active_leases,"wip_build":wip,"dropped_leases":dropped,
         "focus_mode":focus,"focus_paused":paused,"paused_count":len(paused),
         "caps":caps_report(lanes,now,ready_demand),
         "parked_issues":parked,"parked_suppressed":sorted(parked_suppressed,key=lambda x:x["lane"]),
         "wake_queued_cap":queued,
         "protected_validators":protected,"respawn":respawn,
         "respawn_suppressed_dedupe":respawn_suppressed,"respawn_queued_cap":respawn_queued,
         "retired":sorted(RETIRED & set(d.get("lanes",{}) if isinstance(d.get("lanes"),dict) else {})),"corrupt_backup":d.get("_corrupt_backup")}
def main():
 ap=argparse.ArgumentParser(); sub=ap.add_subparsers(dest="cmd",required=True)
 c=sub.add_parser("check"); c.add_argument("--now",type=float,default=time.time()); c.add_argument("--mark-wake",action="store_true")
 h=sub.add_parser("heartbeat"); h.add_argument("slug"); h.add_argument("status",nargs="?",default="working"); h.add_argument("--priority",type=int)
 l=sub.add_parser("lease"); l.add_argument("slug"); l.add_argument("issue"); l.add_argument("--minutes",type=int,default=30); l.add_argument("--priority",type=int)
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
 if a.cmd=="lease" and a.slug in protected_validators(live) and not _lane_parked(lane,parked_issues(d)) and _issue_key(a.issue)!=_issue_key(lane.get("handover_issue")):
  print(json.dumps({"error":f"lane {a.slug} protected from reassignment: unacknowledged handover {lane.get('handover_issue')} head={lane.get('handover_head','')}","protected_validators":protected_validators(live)})); return 2
 if a.cmd=="lease" and a.slug in paused and is_paused(a.slug,{**lane,"status":"working","paused":False,"focus_paused":False,"priority":a.priority if a.priority is not None else lane.get("priority")},focus):
  print(json.dumps({"error":f"lane {a.slug} is focus-paused; Priority {focus['priority']} only","focus_paused":paused})); return 2
 if a.cmd=="lease" and is_parked(a.issue,parked_issues(d)):
  print(json.dumps({"error":f"issue {a.issue} is parked Backlog; do not spawn/validate/patch/merge","parked_issues":parked_issues(d)})); return 2
 if a.cmd=="lease" and lane.get("lease_until",0)<=now:  # new lease; own renewal exempt
  caps=caps_report(live,now)
  for name in ("active","build","validation","design","staging"):
   members=STATIONS.get(name)
   if members is not None and a.slug not in members: continue
   if caps[name]["used"]>=caps[name]["cap"]:
    msg="build WIP cap 3 reached" if name=="build" else f"{name} cap {caps[name]['cap']} reached"
    print(json.dumps({"error":msg,"queued_cap":True,"cap":name,"caps":caps,"wip_build":derived_wip(live,now)})); return 2
 if a.cmd=="heartbeat":
  # dropped-lease prevention: heartbeat never clears an active lease/verdict duty
  lane.update(last_activity=now,status="working" if lane.get("lease_until",0)>now else a.status)
  if a.priority is not None: lane["priority"]=a.priority
 elif a.cmd=="lease":
  since=lane.get("dropped_at") or (lane.get("handover_at") if lane.get("handover_issue") and not lane.get("handover_acked") else 0)
  respawn_key=f"{a.slug}:{_issue_key(a.issue)}:{_escalation(now-since)}:{int(since)}" if since else ""
  lane.update(last_activity=now,status="working",lease_until=now+max(1,min(120,a.minutes))*60,issue=a.issue,dropped_lease=False,dropped_at=0,last_respawn_at=now if since else lane.get("last_respawn_at",0),last_respawn_key=respawn_key)
  if a.priority is not None: lane["priority"]=a.priority
 elif a.cmd=="release":
  dropped=lane.get("lease_until",0)>now and not a.verdict
  lane.update(last_activity=now,status=a.status,lease_until=0,dropped_lease=bool(dropped),dropped_at=now if dropped else lane.get("dropped_at",0))
  if a.verdict: lane.update(last_verdict_at=now,last_verdict_issue=lane.get("issue",""))
 focus,paused,live=live_lanes(d); d["wip_build"]=derived_wip(live,now); save(d)
 print(json.dumps({a.slug:lane,"wip_build":d["wip_build"]})); return 0
if __name__=="__main__":
 # per-process flock: parallel lanes must not overwrite shared heartbeat.json
 _lock=path().with_suffix(".lock"); _lock.parent.mkdir(parents=True,exist_ok=True)
 with open(_lock,"w") as _f:
  fcntl.flock(_f,fcntl.LOCK_EX); sys.exit(main())
