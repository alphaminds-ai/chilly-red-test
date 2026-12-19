#!/usr/bin/env python3
"""SPEC-063 deterministic trigger log: proof that factory triggers fire.

One append-only JSONL log ($CHILLY_TRIGGER_LOG or
~/workspace/chilly-factory/trigger-log.jsonl) records every trigger from
the 60s idle-watchdog hook, the 5m pull dispatcher, tracker/status/
dashboard crons and GitHub events. Each record carries only allowlisted
fields (source, result, at, detection_ms, detail) -- no secrets, no
payload bodies, no personal data. `summary` derives per-source count,
last_trigger_at, last_result, staleness, detection_ms (last trigger
execution/detection latency) and recovery_ms (how far beyond the
expected interval the previous gap ran before this trigger recovered
the cadence). `header` emits the dashboard-header payload with trigger
proof plus runner metrics. Zero triggers is reported as count 0 /
last_trigger_at null / stale true, never hidden or backfilled.
"""
import argparse, datetime, fcntl, json, os, pathlib, re, sys, time

SOURCES = {  # source -> expected interval seconds (None = event-driven)
    "hook:chilly-idle-watchdog": 60,
    "cron:chilly-pull-dispatcher-5m": 300,
    "cron:notion-linear-tracker-247": 1800,
    "cron:chilly-status-30min": 1800,
    "cron:chilly-devsecops-refresh-30m": 480,  # actual cadence 8m despite name
    "github:workflow-run": None,
    "github:pull-request": None,
    "github:issue-handoff": None,
}
RESULTS = {"wake", "silent", "succeeded", "failed", "queued", "running",
           "success", "failure", "cancelled", "unknown"}
SECRET_RE = re.compile(r"(token|secret|password|passwd|api[_-]?key|authorization|bearer|cookie)\s*[:=]", re.I)

def path():
    return pathlib.Path(os.environ.get(
        "CHILLY_TRIGGER_LOG",
        pathlib.Path.home() / "workspace/chilly-factory/trigger-log.jsonl"))

def load():
    p = path(); rows = []
    if p.exists():
        for line in p.read_text().splitlines():
            try:
                r = json.loads(line)
                if isinstance(r, dict) and r.get("source") in SOURCES: rows.append(r)
            except Exception: pass
    return rows

def append(records):
    """Append deduped records under flock; returns count actually added."""
    p = path(); p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "a+") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        fh.seek(0); seen = set()
        for line in fh:
            try:
                r = json.loads(line)
                seen.add((r.get("source"), r.get("at"), r.get("result")))
            except Exception: pass
        added = 0
        for r in records:
            key = (r["source"], r["at"], r["result"])
            if key in seen: continue
            seen.add(key); fh.write(json.dumps(r, sort_keys=True) + "\n"); added += 1
        fh.flush(); os.fsync(fh.fileno())
    return added

def validate(source, result, detail):
    if source not in SOURCES: return f"unknown source {source}"
    if result not in RESULTS: return f"unknown result {result}"
    if detail and SECRET_RE.search(detail): return "detail looks secret-bearing; refused"
    return None

def record(source, result, at, detection_ms=None, detail=""):
    err = validate(source, result, detail)
    if err: print(json.dumps({"error": err})); return 2
    rec = {"source": source, "result": result, "at": int(at),
           "detection_ms": int(detection_ms) if detection_ms is not None else None,
           "detail": (detail or "")[:120]}
    print(json.dumps({"recorded": append([rec]), **rec})); return 0

def summary(now):
    rows = load(); out = []
    for source in sorted(SOURCES):
        mine = sorted((r for r in rows if r["source"] == source), key=lambda r: r["at"])
        interval = SOURCES[source]
        last = mine[-1] if mine else None
        recovery = None
        if interval and len(mine) >= 2:
            gap = mine[-1]["at"] - mine[-2]["at"]
            recovery = max(0, gap - interval) * 1000
        age = int(now - last["at"]) if last else None
        out.append({
            "source": source, "count": len(mine),
            "last_trigger_at": last["at"] if last else None,
            "last_result": last["result"] if last else None,
            "age_secs": age, "expected_interval_secs": interval,
            "stale": bool(interval and (last is None or age > 2 * interval)),
            "detection_ms": last.get("detection_ms") if last else None,
            "recovery_ms": recovery,
        })
    return {"now": int(now), "total": len(rows), "sources": out}

def runner_metrics(runs_file):
    runs = []
    if runs_file:
        try:
            d = json.loads(pathlib.Path(runs_file).read_text())
            runs = d.get("runs", d if isinstance(d, list) else [])
        except Exception: runs = []
    durations = [r["durationMs"] for r in runs if isinstance(r.get("durationMs"), (int, float))]
    conclusions = [str(r.get("conclusion") or "") for r in runs]
    return {"runs": len(runs),
            "succeeded": conclusions.count("success"),
            "failed": conclusions.count("failure"),
            "avgDurationMs": int(sum(durations) / len(durations)) if durations else None,
            "lastConclusion": conclusions[-1] if conclusions else None,
            "source": "github runs export" if runs else "unknown: no runs export supplied"}

def header(now, runs_file):
    s = summary(now)
    return {"generatedAt": datetime.datetime.fromtimestamp(
                now, datetime.timezone.utc).isoformat().replace("+00:00", "Z"),
            "triggers": s["sources"], "triggerTotal": s["total"],
            "staleSources": [x["source"] for x in s["sources"] if x["stale"]],
            "runnerMetrics": runner_metrics(runs_file)}

def parse_ts(value):
    if isinstance(value, (int, float)): return int(value)
    try:
        return int(datetime.datetime.fromisoformat(
            str(value).replace("Z", "+00:00")).timestamp())
    except Exception: return None

def import_hook_log(file):
    recs = []
    for line in pathlib.Path(file).read_text().splitlines():
        try: e = json.loads(line)
        except Exception: continue
        at = int(e.get("started_at_ms", 0)) // 1000
        if not at: continue
        payload = e.get("payload") or {}
        recs.append({"source": "hook:chilly-idle-watchdog",
                     "result": e.get("outcome") if e.get("outcome") in RESULTS else "unknown",
                     "at": at, "detection_ms": e.get("duration_ms"),
                     "detail": f"idle={payload.get('idle_count')} wake={len(payload.get('wake') or [])}"})
    print(json.dumps({"imported": append(recs)})); return 0

def import_cron_status(file):
    d = json.loads(pathlib.Path(file).read_text())
    source = f"cron:{d.get('job_id', '')}"
    at = d.get("last_run_at_utc") or d.get("last_success_at_utc")
    if source not in SOURCES or not at:
        print(json.dumps({"error": f"unmappable cron status {source}"})); return 2
    result = d.get("last_status") if d.get("last_status") in RESULTS else "unknown"
    rec = {"source": source, "result": result, "at": int(at), "detection_ms": None,
           "detail": f"running={d.get('running_runs')} queued={d.get('queued_runs')}"}
    print(json.dumps({"imported": append([rec])})); return 0

def import_github_runs(file):
    d = json.loads(pathlib.Path(file).read_text())
    runs = d.get("runs", d if isinstance(d, list) else []); recs = []
    for r in runs:
        at = parse_ts(r.get("createdAt") or r.get("created_at"))
        if not at: continue
        result = str(r.get("conclusion") or r.get("status") or "unknown").lower()
        recs.append({"source": "github:workflow-run",
                     "result": result if result in RESULTS else "unknown",
                     "at": at, "detection_ms": r.get("durationMs"),
                     "detail": str(r.get("name") or "")[:60]})
    print(json.dumps({"imported": append(recs)})); return 0

def main():
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("record"); r.add_argument("--source", required=True)
    r.add_argument("--result", required=True); r.add_argument("--at", type=float, default=time.time())
    r.add_argument("--detection-ms", type=float); r.add_argument("--detail", default="")
    s = sub.add_parser("summary"); s.add_argument("--now", type=float, default=time.time())
    h = sub.add_parser("header"); h.add_argument("--now", type=float, default=time.time())
    h.add_argument("--runs-file")
    for name in ("import-hook-log", "import-cron-status", "import-github-runs"):
        p = sub.add_parser(name); p.add_argument("--file", required=True)
    a = ap.parse_args()
    if a.cmd == "record": return record(a.source, a.result, a.at, a.detection_ms, a.detail)
    if a.cmd == "summary": print(json.dumps(summary(a.now))); return 0
    if a.cmd == "header": print(json.dumps(header(a.now, a.runs_file))); return 0
    if a.cmd == "import-hook-log": return import_hook_log(a.file)
    if a.cmd == "import-cron-status": return import_cron_status(a.file)
    if a.cmd == "import-github-runs": return import_github_runs(a.file)
    return 2

if __name__ == "__main__":
    sys.exit(main())
