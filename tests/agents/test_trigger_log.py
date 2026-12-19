import json, os, pathlib, subprocess, sys, tempfile, time
root = pathlib.Path(__file__).resolve().parents[2]; fails = []; checks = 0
def has(p, s):
    global checks; checks += 1; f = root / p
    if not f.exists(): fails.append(f"{p} missing")
    elif s not in f.read_text(): fails.append(f"{p} missing {s!r}")
for p in ("specs/063-watchdog-trigger-logging.md", "docs/TRIGGER-LOGGING.md"):
    for s in ("SPEC-063", "chilly-idle-watchdog", "60s", "chilly-pull-dispatcher-5m",
              "notion-linear-tracker-247", "chilly-status-30min",
              "chilly-devsecops-refresh-30m", "github:workflow-run",
              "count", "last_trigger", "source", "result",
              "detection_ms", "recovery_ms", "no secrets",
              "dashboard header", "runner metrics", "HANDOFF",
              "live parked", "dry-run ON"):
        has(p, s)
has("CHANGELOG.md", "SPEC-063")
has("tests/run.py", "test_trigger_log.py")
SCRIPT = root / "scripts/trigger_log.py"
def run(args, log, expect=0):
    global checks; checks += 1
    env = dict(os.environ, CHILLY_TRIGGER_LOG=str(log))
    r = subprocess.run([sys.executable, str(SCRIPT)] + args,
                       capture_output=True, text=True, env=env)
    if r.returncode != expect:
        fails.append(f"{args} rc={r.returncode} {r.stdout} {r.stderr}"); return {}
    try: return json.loads(r.stdout)
    except Exception: fails.append(f"{args} not json: {r.stdout}"); return {}
with tempfile.TemporaryDirectory() as td:
    log = pathlib.Path(td) / "trigger-log.jsonl"
    # record: hook wake then silent 60s later; detection from duration
    run(["record", "--source", "hook:chilly-idle-watchdog", "--result", "wake",
         "--at", "1000", "--detection-ms", "500", "--detail", "idle=15 wake=1"], log)
    run(["record", "--source", "hook:chilly-idle-watchdog", "--result", "silent",
         "--at", "1240", "--detection-ms", "700"], log)  # 180s late => recovery 180000ms
    run(["record", "--source", "cron:chilly-pull-dispatcher-5m", "--result", "succeeded",
         "--at", "1200", "--detection-ms", "2000"], log)
    # secret-like detail and unknown source/result are rejected, nothing appended
    before = log.read_text().count("\n")
    run(["record", "--source", "hook:chilly-idle-watchdog", "--result", "wake",
         "--at", "1300", "--detail", "token=abc123"], log, expect=2)
    run(["record", "--source", "evil:thing", "--result", "wake", "--at", "1300"], log, expect=2)
    run(["record", "--source", "hook:chilly-idle-watchdog", "--result", "bogus",
         "--at", "1300"], log, expect=2)
    checks += 1
    if log.read_text().count("\n") != before: fails.append("rejected record was appended")
    checks += 1
    if "abc123" in log.read_text(): fails.append("secret value in log")
    s = run(["summary", "--now", "1300"], log)
    by = {x["source"]: x for x in s.get("sources", [])}
    checks += 1
    h = by.get("hook:chilly-idle-watchdog", {})
    if not (h.get("count") == 2 and h.get("last_trigger_at") == 1240
            and h.get("last_result") == "silent" and h.get("expected_interval_secs") == 60
            and h.get("detection_ms") == 700 and h.get("recovery_ms") == 180000
            and h.get("stale") is False):
        fails.append(f"hook summary wrong {h}")
    checks += 1
    # every registered source present even with zero triggers; zero is labelled, not hidden
    want = {"hook:chilly-idle-watchdog", "cron:chilly-pull-dispatcher-5m",
            "cron:notion-linear-tracker-247", "cron:chilly-status-30min",
            "cron:chilly-devsecops-refresh-30m", "github:workflow-run",
            "github:pull-request", "github:issue-handoff"}
    if set(by) != want: fails.append(f"sources {sorted(by)} != {sorted(want)}")
    checks += 1
    if by.get("cron:notion-linear-tracker-247", {}).get("count") != 0 \
       or by["cron:notion-linear-tracker-247"].get("last_trigger_at") is not None \
       or by["cron:notion-linear-tracker-247"].get("stale") is not True:
        fails.append(f"zero-count source not honest {by.get('cron:notion-linear-tracker-247')}")
    # stale detection: hook silent for >2 intervals
    s2 = run(["summary", "--now", "2000"], log)
    checks += 1
    if not {x["source"]: x for x in s2["sources"]}["hook:chilly-idle-watchdog"]["stale"]:
        fails.append("stale hook not flagged")
    # import hook jsonl (runtime log shape) + cron status + github runs export
    hooklog = pathlib.Path(td) / "hook.jsonl"
    hooklog.write_text("\n".join(json.dumps(x) for x in [
        {"started_at_ms": 2000000, "finished_at_ms": 2000500, "duration_ms": 500,
         "outcome": "silent", "payload": {"idle_count": 3, "wake": []}},
        {"started_at_ms": 2060000, "finished_at_ms": 2060900, "duration_ms": 900,
         "outcome": "wake", "payload": {"idle_count": 5, "wake": [{"lane": "qa-playwright"}]}}]) + "\n")
    out = run(["import-hook-log", "--file", str(hooklog)], log)
    checks += 1
    if out.get("imported") != 2: fails.append(f"hook import {out}")
    cronf = pathlib.Path(td) / "cron.json"
    cronf.write_text(json.dumps({"job_id": "chilly-pull-dispatcher-5m",
        "last_run_at_utc": 2100, "last_status": "succeeded",
        "running_runs": 1, "queued_runs": 1}))
    out = run(["import-cron-status", "--file", str(cronf)], log)
    checks += 1
    if out.get("imported") != 1: fails.append(f"cron import {out}")
    ghf = pathlib.Path(td) / "runs.json"
    ghf.write_text(json.dumps({"runs": [
        {"name": "CI", "status": "completed", "conclusion": "success",
         "createdAt": "1970-01-01T00:36:40Z", "durationMs": 82000},
        {"name": "CI", "status": "completed", "conclusion": "failure",
         "createdAt": "1970-01-01T00:38:20Z", "durationMs": 60000}]}))
    out = run(["import-github-runs", "--file", str(ghf)], log)
    checks += 1
    if out.get("imported") != 2: fails.append(f"github import {out}")
    # dedupe: re-importing the same files adds nothing
    out = run(["import-hook-log", "--file", str(hooklog)], log)
    checks += 1
    if out.get("imported") != 0: fails.append(f"dedupe failed {out}")
    # dashboard header payload: trigger proof + runner metrics, no secrets
    hdr = run(["header", "--now", "2400", "--runs-file", str(ghf)], log)
    checks += 1
    rm = hdr.get("runnerMetrics", {})
    if not (rm.get("runs") == 2 and rm.get("succeeded") == 1 and rm.get("failed") == 1
            and rm.get("avgDurationMs") == 71000 and rm.get("lastConclusion") == "failure"):
        fails.append(f"runner metrics wrong {rm}")
    checks += 1
    trig = {x["source"]: x for x in hdr.get("triggers", [])}
    if trig.get("hook:chilly-idle-watchdog", {}).get("count") != 4 \
       or trig.get("github:workflow-run", {}).get("count") != 2 \
       or "generatedAt" not in hdr:
        fails.append(f"header triggers wrong {trig}")
    # --- QA+Security regression probes (head 50218690 FAIL) ---
    # Synthetic secret shapes only, built dynamically so no literal
    # credential-shaped string lands in the public repo.
    bearer = "Bear" + "er synthetic-value-123456"
    ghshape = "gh" + "p_" + "synthetic1234567890"
    jwtshape = "ey" + "Jsynthetic.eyJsynthetic.signaturepart"
    # 1. bearer/token-shaped detail (no '=' needed) refused, never logged
    for bad in (bearer, "Authorization: " + bearer, ghshape, jwtshape,
                "api_key synthetic-value-123456"):
        run(["record", "--source", "hook:chilly-idle-watchdog", "--result", "wake",
             "--at", "2500", "--detail", bad], log, expect=2)
    checks += 1
    if "synthetic-value" in log.read_text() or "synthetic1234567890" in log.read_text():
        fails.append("secret-shaped detail reached log")
    # 2. import paths apply the same central validation/sanitisation:
    # workflow name, hook payload fields, cron counts cannot smuggle
    # unvalidated/secret-shaped values into detail.
    ghbad = pathlib.Path(td) / "runs-bad.json"
    ghbad.write_text(json.dumps({"runs": [
        {"name": bearer, "status": "completed", "conclusion": "success",
         "createdAt": "1970-01-01T00:41:40Z", "durationMs": 1000},
        {"name": "CI", "status": "completed", "conclusion": "success",
         "createdAt": "1970-01-01T00:43:20Z", "durationMs": -5}]}))
    out = run(["import-github-runs", "--file", str(ghbad)], log)
    checks += 1
    if out.get("imported") != 0: fails.append(f"bad github import accepted {out}")
    hookbad = pathlib.Path(td) / "hook-bad.jsonl"
    hookbad.write_text("\n".join(json.dumps(x) for x in [
        {"started_at_ms": 2600000, "duration_ms": 500, "outcome": "silent",
         "payload": {"idle_count": bearer, "wake": []}},
        {"started_at_ms": 2660000, "duration_ms": -1, "outcome": "wake",
         "payload": {"idle_count": 1, "wake": []}}]) + "\n")
    out = run(["import-hook-log", "--file", str(hookbad)], log)
    checks += 1
    if out.get("imported") != 0: fails.append(f"bad hook import accepted {out}")
    cronbad = pathlib.Path(td) / "cron-bad.json"
    cronbad.write_text(json.dumps({"job_id": "chilly-pull-dispatcher-5m",
        "last_run_at_utc": 2700, "last_status": "succeeded",
        "running_runs": bearer, "queued_runs": 0}))
    out = run(["import-cron-status", "--file", str(cronbad)], log, expect=2)
    checks += 1
    if out.get("imported") not in (0, None): fails.append(f"bad cron import accepted {out}")
    checks += 1
    if "synthetic-value" in log.read_text():
        fails.append("import smuggled secret-shaped value into log")
    # 4. future timestamps and negative detection durations refused
    future = str(int(time.time()) + 86400)
    run(["record", "--source", "hook:chilly-idle-watchdog", "--result", "wake",
         "--at", future], log, expect=2)
    run(["record", "--source", "hook:chilly-idle-watchdog", "--result", "wake",
         "--at", "2500", "--detection-ms", "-5"], log, expect=2)
    run(["record", "--source", "hook:chilly-idle-watchdog", "--result", "wake",
         "--at", "nan"], log, expect=2)
    ghfuture = pathlib.Path(td) / "runs-future.json"
    ghfuture.write_text(json.dumps({"runs": [
        {"name": "CI", "status": "completed", "conclusion": "success",
         "createdAt": int(time.time()) + 86400, "durationMs": 1000}]}))
    out = run(["import-github-runs", "--file", str(ghfuture)], log)
    checks += 1
    if out.get("imported") != 0: fails.append(f"future github import accepted {out}")
    # 3. malformed pre-existing rows (valid source, missing/bad timestamp,
    # bad result/detection/detail) are skipped, summary never crashes
    with open(log, "a") as fh:
        for row in ({"source": "hook:chilly-idle-watchdog"},
                    {"source": "hook:chilly-idle-watchdog", "at": "soon",
                     "result": "wake"},
                    {"source": "hook:chilly-idle-watchdog", "at": None,
                     "result": "wake"},
                    {"source": "hook:chilly-idle-watchdog", "at": 2800,
                     "result": "wake", "detection_ms": -9},
                    {"source": "hook:chilly-idle-watchdog", "at": 2860,
                     "result": "bogus"},
                    {"source": "hook:chilly-idle-watchdog", "at": 2920,
                     "result": "wake", "detail": bearer}):
            fh.write(json.dumps(row) + "\n")
    s3 = run(["summary", "--now", "3000"], log)
    checks += 1
    h3 = {x["source"]: x for x in s3.get("sources", [])}.get(
        "hook:chilly-idle-watchdog", {})
    if h3.get("count") != 4 or h3.get("last_trigger_at") != 2060:
        fails.append(f"malformed rows not skipped cleanly {h3}")
    # --- pentest 7876583582 + defect 7876615570 regression probes ---
    # 1. invalid-UTF-8 line in the JSONL log: skipped, summary/header live
    with open(log, "ab") as fh: fh.write(b"\xff\xfe not-utf8\n")
    s4 = run(["summary", "--now", "3000"], log)
    checks += 1
    h4 = {x["source"]: x for x in s4.get("sources", [])}.get(
        "hook:chilly-idle-watchdog", {})
    if h4.get("count") != 4: fails.append(f"invalid-utf8 row crashed/changed summary {h4}")
    # 2. secret-shaped / overlong / unknown conclusion never echoed by header:
    # allowlisted to "unknown"; known GitHub conclusions still pass through
    for bad_conclusion in (bearer, ghshape, "success" + "x" * 64, "bogus-value", 42, None):
        bad_runs = pathlib.Path(td) / "runs-conclusion.json"
        bad_runs.write_text(json.dumps({"runs": [
            {"conclusion": bad_conclusion, "durationMs": 1000}]}))
        hdr_bad = run(["header", "--now", "3000", "--runs-file", str(bad_runs)], log)
        checks += 1
        if hdr_bad.get("runnerMetrics", {}).get("lastConclusion") != "unknown" \
           or "synthetic" in json.dumps(hdr_bad):
            fails.append(f"conclusion not allowlisted {hdr_bad.get('runnerMetrics')}")
    ok_runs = pathlib.Path(td) / "runs-conclusion-ok.json"
    ok_runs.write_text(json.dumps({"runs": [{"conclusion": "timed_out", "durationMs": 5}]}))
    hdr_ok = run(["header", "--now", "3000", "--runs-file", str(ok_runs)], log)
    checks += 1
    if hdr_ok.get("runnerMetrics", {}).get("lastConclusion") != "timed_out":
        fails.append(f"known conclusion dropped {hdr_ok.get('runnerMetrics')}")
    # 3. import-github-runs on non-JSON / invalid-UTF-8: graceful rc=2 JSON
    notjson = pathlib.Path(td) / "runs-notjson.json"; notjson.write_text("not json {")
    out = run(["import-github-runs", "--file", str(notjson)], log, expect=2)
    checks += 1
    if "error" not in out: fails.append(f"non-json runs import not graceful {out}")
    badutf = pathlib.Path(td) / "runs-badutf.json"; badutf.write_bytes(b"\xff\xfe{")
    out = run(["import-github-runs", "--file", str(badutf)], log, expect=2)
    checks += 1
    if "error" not in out: fails.append(f"invalid-utf8 runs import not graceful {out}")
    # 4. header --now nan/inf guarded like summary (rc=0, generatedAt present)
    for bad_now in ("nan", "inf", "-inf"):
        hdr_now = run(["header", f"--now={bad_now}"], log)
        checks += 1
        if not hdr_now.get("generatedAt"): fails.append(f"header --now {bad_now} {hdr_now}")
print("FAIL", fails) if fails else print(f"trigger_log checks pass: {checks}")
sys.exit(1 if fails else 0)
