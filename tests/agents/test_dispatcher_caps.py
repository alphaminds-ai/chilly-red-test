#!/usr/bin/env python3
"""Dispatcher caps + dropped-lease dedupe + parked guard (issue #334).

Caps: active9 build3 validation3 ready6 design2 staging2. Excess is
queued (queued_cap / wake_queued_cap / respawn_queued_cap), never spawned
over cap. A first lease must not poison the respawn dedupe key: a lease
dropped minutes later still respawns the same owner (live proof #334,
2026-12-19: hook woke, respawn plan suppressed the drop).
Live parked, dry-run ON, Gemini retired.
"""
import json, os, pathlib, subprocess, sys, tempfile, time
root = pathlib.Path(__file__).resolve().parents[2]
fails = []; checks = 0
def ck(name, cond, detail=""):
    global checks; checks += 1
    if not cond: fails.append(f"{name}: {detail}")
def run(state, *args):
    with tempfile.TemporaryDirectory() as td:
        st = pathlib.Path(td) / "heartbeat.json"; st.write_text(json.dumps(state))
        env = dict(os.environ, CHILLY_HEARTBEAT=str(st))
        r = subprocess.run([sys.executable, str(root / "scripts/idle_watchdog.py"), *args],
                           capture_output=True, text=True, env=env)
        try: out = json.loads(r.stdout)
        except Exception: out = {}
        return r, out, json.loads(st.read_text())
def leased(*slugs, until=9999999999):
    return {s: {"last_activity": 1000, "status": "working", "lease_until": until,
                "issue": "1"} for s in slugs}

# 1. dedupe poison: lease -> drop -> respawn plan must contain same owner
now = int(time.time())
with tempfile.TemporaryDirectory() as td:
    st = pathlib.Path(td) / "heartbeat.json"; st.write_text(json.dumps({"lanes": {}}))
    env = dict(os.environ, CHILLY_HEARTBEAT=str(st)); wd = str(root / "scripts/idle_watchdog.py")
    for args in (["lease", "cicd-devsecops", "334"], ["release", "cicd-devsecops", "idle"]):
        subprocess.run([sys.executable, wd, *args], capture_output=True, text=True, env=env)
    r = subprocess.run([sys.executable, wd, "check"], capture_output=True, text=True, env=env)
    out = json.loads(r.stdout)
    ck("dropped-respawn-not-suppressed",
       [x["lane"] for x in out.get("respawn", [])] == ["cicd-devsecops"]
       and out["respawn"][0]["reason"] == "dropped_lease"
       and not out.get("respawn_suppressed_dedupe"), out)
    # same drop checked again after respawn lease: no duplicate respawn
    subprocess.run([sys.executable, wd, "lease", "cicd-devsecops", "334"],
                   capture_output=True, text=True, env=env)
    r = subprocess.run([sys.executable, wd, "check"], capture_output=True, text=True, env=env)
    out = json.loads(r.stdout)
    ck("respawn-clears-drop", out.get("dropped_leases") == [] and out.get("respawn") == [], out)

# 2. caps report + active9 lease enforcement, renewal exempt
nine = leased("coordinator", "product", "architect", "theme-build", "backend",
              "cicd-devsecops", "qa-playwright", "pentest-security", "defect-hunter")
r, out, _ = run({"lanes": nine}, "check", "--now", "2000")
caps = out.get("caps", {})
ck("caps-report", caps.get("active") == {"used": 9, "cap": 9}
   and caps.get("build") == {"used": 2, "cap": 3}
   and caps.get("validation") == {"used": 3, "cap": 3}
   and caps.get("design") == {"used": 1, "cap": 2}
   and caps.get("staging") == {"used": 1, "cap": 2}
   and caps.get("ready", {}).get("cap") == 6, caps)
r, out, _ = run({"lanes": dict(nine)}, "lease", "legal-compliance", "9")
ck("active9-lease-queued", r.returncode == 2 and out.get("queued_cap") is True
   and out.get("cap") == "active", (r.returncode, out))
r, out, _ = run({"lanes": dict(nine)}, "lease", "cicd-devsecops", "1")
ck("renewal-exempt-active9", r.returncode == 0, (r.returncode, out))

# 3. validation3 / build3 lease enforcement queues excess
r, out, _ = run({"lanes": leased("qa-playwright", "pentest-security", "defect-hunter")},
                "lease", "ui-ux-design", "9")
ck("validation3-lease-queued", r.returncode == 2 and out.get("queued_cap") is True
   and out.get("cap") == "validation", (r.returncode, out))
r, out, _ = run({"lanes": leased("theme-build", "backend", "supplier-api")},
                "lease", "theme-build", "9")  # renewal of own build lease
ck("build-renewal-ok", r.returncode == 0, (r.returncode, out))

# 4. ready6: wake excess queued, never silently dropped, wake <= 6
idle = {s: {"last_activity": 1000, "status": "idle", "issue": str(i)}
        for i, s in enumerate("coordinator product architect theme-build backend "
                              "supplier-api cicd-devsecops qa-playwright "
                              "pentest-security defect-hunter legal-compliance "
                              "payments".split())}
r, out, _ = run({"lanes": idle}, "check", "--now", "2000")
ck("ready6-wake-queued", len(out.get("wake", [])) <= 6
   and len(out.get("wake_queued_cap", [])) >= 1
   and out.get("caps", {}).get("ready", {}).get("used", 99) <= 6,
   {k: out.get(k) for k in ("wake", "wake_queued_cap", "caps")})

# 5. parked Backlog never wakes, never leases, reported suppressed
state = {"parked_issues": ["267", "267-focus-cleanup-tracker"],
         "lanes": {"notion-linear": {"last_activity": 1000, "status": "idle",
                                     "issue": "267-focus-cleanup-tracker"},
                   "database-admin": {"last_activity": 1000, "status": "idle",
                                      "issue": "#267"},
                   "coordinator": {"last_activity": 1000, "status": "idle", "issue": "9"}}}
r, out, _ = run(state, "check", "--now", "2000")
ck("parked-suppressed", [w["lane"] for w in out.get("wake", [])] == ["coordinator"]
   and {x["lane"] for x in out.get("parked_suppressed", [])} == {"notion-linear", "database-admin"},
   out)
r, out, _ = run(state, "lease", "backend", "267")
ck("parked-lease-rejected", r.returncode == 2 and "parked" in out.get("error", ""), out)

# 6. validation respawn excess queues at cap3
state = {"lanes": dict(leased("qa-playwright", "pentest-security", "defect-hunter"),
                       **{"ui-ux-design": {"last_activity": 1000, "status": "idle",
                                           "issue": "9", "dropped_lease": True,
                                           "dropped_at": 1500}})}
r, out, _ = run(state, "check", "--now", "2000")
ck("respawn-queued-cap3", [x["lane"] for x in out.get("respawn_queued_cap", [])] == ["ui-ux-design"]
   and out.get("respawn") == [], out)


# 7. validator FAIL regressions: parked variants, ready6 respawn, active9 wake
state={"parked_issues":["267"],"lanes":{}}
for variant in ("267","#267","0267","267-focus-cleanup","267-focus-cleanup-tracker","#267-focus-cleanup","ALP-53-#267"):
    r,out,_=run(state,"lease","backend",variant)
    ck(f"parked-variant-{variant}",r.returncode==2 and "parked" in out.get("error",""),(variant,r.returncode,out))
dropped={s:{"last_activity":1000,"status":"idle","issue":str(i),"dropped_lease":True,"dropped_at":1500}
 for i,s in enumerate("coordinator product architect theme-build backend supplier-api cicd-devsecops legal-compliance payments".split())}
r,out,_=run({"lanes":dropped},"check","--now","2000")
ck("ready6-respawn-bounded",len(out.get("respawn",[]))<=6 and len(out.get("respawn_queued_cap",[]))>=3,
   {k:out.get(k) for k in ("respawn","respawn_queued_cap","caps")})
ck("ready-demand-uncapped",out.get("caps",{}).get("ready",{}).get("demand",0)>=9,out.get("caps"))
state={"lanes":dict(nine,**{"legal-compliance":{"last_activity":1000,"status":"idle","issue":"9"}})}
# nine leased lanes are not idle; legal is idle candidate while active=9
r,out,_=run(state,"check","--now","2000")
ck("active9-wake-queued",out.get("wake")==[] and any(w["lane"]=="legal-compliance" for w in out.get("wake_queued_cap",[])),
   {k:out.get(k) for k in ("wake","wake_queued_cap","caps")})
state={"lanes":dict(nine)}
# respawn candidate while active full: drop one leased lane status working expired? use dropped legal + nine active
state["lanes"]["legal-compliance"]={"last_activity":1000,"status":"idle","issue":"9","dropped_lease":True,"dropped_at":1500}
r,out,_=run(state,"check","--now","2000")
ck("active9-respawn-queued",out.get("respawn")==[] and any(x["lane"]=="legal-compliance" for x in out.get("respawn_queued_cap",[])),
   {k:out.get(k) for k in ("respawn","respawn_queued_cap","caps")})
# 8. pentest FAIL: parked lanes never proposed for respawn (dropped/stale/unacked),
# reported once in parked_suppressed; free-form parked strings rejected on lease
parked_cases = [
    ("dropped", {"parked_issues": ["102", "267"], "lanes": {
        "backend": {"last_activity": 1000, "status": "idle", "issue": "267",
                    "dropped_lease": True, "dropped_at": 1500}}}),
    ("unacked", {"parked_issues": ["267"], "lanes": {
        "qa-playwright": {"last_activity": 1000, "status": "idle", "issue": "267",
                          "handover_issue": "267", "handover_at": 1000}}}),
    ("stale", {"parked_issues": ["267"], "lanes": {
        "backend": {"last_activity": 1000, "status": "working",
                    "issue": "ALP-53-#267", "lease_until": 1500}}}),
]
for name, state in parked_cases:
    r, out, _ = run(state, "check", "--now", "5000")
    lanes_suppressed = [x["lane"] for x in out.get("parked_suppressed", [])]
    ck(f"parked-{name}-no-respawn",
       out.get("respawn") == [] and out.get("respawn_queued_cap") == []
       and not out.get("respawn_suppressed_dedupe")
       and out.get("dropped_leases") == [] and out.get("protected_validators") == []
       and len(lanes_suppressed) == 1,
       {k: out.get(k) for k in ("respawn", "respawn_queued_cap", "parked_suppressed")})
# parked respawn must not consume ready/active candidate budget
state = {"parked_issues": ["267"], "lanes": {
    "backend": {"last_activity": 1000, "status": "idle", "issue": "267",
                "dropped_lease": True, "dropped_at": 1500},
    "coordinator": {"last_activity": 1000, "status": "idle", "issue": "9",
                    "dropped_lease": True, "dropped_at": 1500}}}
r, out, _ = run(state, "check", "--now", "5000")
ck("parked-respawn-no-budget", [x["lane"] for x in out.get("respawn", [])] == ["coordinator"]
   and out.get("caps", {}).get("ready", {}).get("demand") == 2, out)
for variant in ("267.0", "267abc", "267/", "#267.0", "ALP-53-#267abc"):
    r, out, _ = run({"parked_issues": ["267"], "lanes": {}}, "lease", "backend", variant)
    ck(f"parked-freeform-{variant}", r.returncode == 2 and "parked" in out.get("error", ""),
       (variant, r.returncode, out))
for allowed in ("1267", "2670", "334"):
    r, out, _ = run({"parked_issues": ["267"], "lanes": {}}, "lease", "backend", allowed)
    ck(f"parked-allowed-{allowed}", r.returncode == 0, (allowed, r.returncode, out))
print("FAIL", fails) if fails else print(f"dispatcher_caps ok ({checks} checks)")
sys.exit(1 if fails else 0)
