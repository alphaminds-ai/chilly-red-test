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
import argparse, datetime, fcntl, json, math, os, pathlib, re, sys, time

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
# Runner conclusions are emitted in the dashboard header payload, so they
# get the same allowlist treatment as every other field: known GitHub
# workflow-run conclusions plus RESULTS, length-capped, anything else
# (including secret-shaped values) becomes "unknown" and is never echoed.
CONCLUSIONS = RESULTS | {"skipped", "timed_out", "action_required",
                         "neutral", "stale", "startup_failure", "completed"}
MAX_CONCLUSION_LEN = 32

def _conclusion(value):
    if not isinstance(value, str): return "unknown"
    value = value.strip().lower()
    if len(value) > MAX_CONCLUSION_LEN or value not in CONCLUSIONS:
        return "unknown"
    return value
# Secret-shaped detail is refused in every entry path (record + all
# imports + pre-existing log rows), not only "keyword=value": bearer
# credentials, keyword-then-value, known token prefixes, JWT shape and
# long opaque blobs. Synthetic shapes only in tests; never log a value.
SECRET_RE = re.compile(
    r"(token|secret|password|passwd|api[_-]?key|access[_-]?key|"
    r"authorization|cookie|private[_-]?key)\b\s*[:=]\s*\S+"
    r"|\bbearer\b\s+\S{4,}"
    r"|\b(token|secret|password|passwd|api[_-]?key|access[_-]?key|"
    r"authorization|cookie)\b\s+(?=[A-Za-z0-9_\-+/=]{6,}\b)"
    r"(?=[A-Za-z0-9_\-+/=]*[0-9_\-])[A-Za-z0-9_\-+/=]+"
    r"|\b(gh[pousr]_|github_pat_|sk-(proj-)?|xox[baprs]-|AIza)[A-Za-z0-9_\-]{8,}"
    r"|\bAKIA[0-9A-Z]{16}\b"
    r"|-----BEGIN [A-Z ]*PRIVATE KEY-----"
    r"|\beyJ[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+"
    r"|\b[A-Za-z0-9+/=_\-]{40,}\b", re.I)
MAX_FUTURE_SKEW_SECS = 300
MAX_DETECTION_MS = 30 * 24 * 3600 * 1000

def _is_number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) \
        and math.isfinite(v)

def _valid_count(v):
    """Allowlisted non-negative integer count, or None if unvalidated."""
    if v is None: return None
    if isinstance(v, bool) or not isinstance(v, int) or v < 0: return False
    return v

def validate_record(source, result, at, detection_ms=None, detail="", now=None):
    """Central validation/sanitisation for record, every import path and
    rows read back from the log. Returns (record, None) or (None, error);
    error text never echoes the refused value."""
    if now is None: now = time.time()
    if not _is_number(now): return None, "invalid now"
    if source not in SOURCES: return None, "unknown source"
    if result not in RESULTS: return None, "unknown result"
    if not _is_number(at) or int(at) <= 0: return None, "invalid timestamp"
    if at > now + MAX_FUTURE_SKEW_SECS: return None, "future timestamp refused"
    if detection_ms is not None:
        if not _is_number(detection_ms) or detection_ms < 0 \
                or detection_ms > MAX_DETECTION_MS:
            return None, "invalid detection_ms"
        detection_ms = int(detection_ms)
    if detail is None: detail = ""
    if not isinstance(detail, str): return None, "invalid detail"
    detail = "".join(c if c.isprintable() else " " for c in detail).strip()[:120]
    if detail and SECRET_RE.search(detail):
        return None, "detail looks secret-bearing; refused"
    return {"source": source, "result": result, "at": int(at),
            "detection_ms": detection_ms, "detail": detail}, None

def normalize_row(row, now=None):
    if not isinstance(row, dict): return None
    rec, err = validate_record(row.get("source"), row.get("result"),
                               row.get("at"), row.get("detection_ms"),
                               row.get("detail", ""), now=now)
    return rec

def path():
    return pathlib.Path(os.environ.get(
        "CHILLY_TRIGGER_LOG",
        pathlib.Path.home() / "workspace/chilly-factory/trigger-log.jsonl"))

def load(now=None):
    """Rows are re-validated on read: a malformed row (valid source but
    missing/bad/future timestamp, bad result/detection, secret-shaped
    detail) is skipped, never crashes or pollutes summary."""
    p = path(); rows = []
    if p.exists():
        for line in p.read_text(errors="replace").splitlines():  # invalid-UTF-8 rows skipped, never crash
            try: rec = normalize_row(json.loads(line), now=now)
            except Exception: rec = None
            if rec: rows.append(rec)
    return rows

def append(records):
    """Append deduped records under flock; returns count actually added."""
    p = path(); p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "a+", errors="replace") as fh:
        fcntl.flock(fh, fcntl.LOCK_EX)
        fh.seek(0); seen = set()
        for line in fh:
            try:
                r = json.loads(line)
                seen.add((r.get("source"), r.get("at"), r.get("result")))
            except Exception: pass
        added = 0
        for raw in records:
            r = normalize_row(raw)
            if not r: continue
            key = (r["source"], r["at"], r["result"])
            if key in seen: continue
            seen.add(key); fh.write(json.dumps(r, sort_keys=True) + "\n"); added += 1
        fh.flush(); os.fsync(fh.fileno())
    return added

def record(source, result, at, detection_ms=None, detail=""):
    rec, err = validate_record(source, result, at, detection_ms, detail)
    if err: print(json.dumps({"error": err})); return 2
    print(json.dumps({"recorded": append([rec]), **rec})); return 0

def summary(now):
    if not _is_number(now): now = time.time()
    rows = load(now=now); out = []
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
            d = json.loads(pathlib.Path(runs_file).read_text(errors="replace"))
            runs = d.get("runs", d if isinstance(d, list) else [])
            if not isinstance(runs, list): runs = []
            runs = [r for r in runs if isinstance(r, dict)]
        except Exception: runs = []
    durations = [r["durationMs"] for r in runs if _is_number(r.get("durationMs")) and 0 <= r["durationMs"] <= MAX_DETECTION_MS]
    conclusions = [_conclusion(r.get("conclusion")) for r in runs]
    return {"runs": len(runs),
            "succeeded": conclusions.count("success"),
            "failed": conclusions.count("failure"),
            "avgDurationMs": int(sum(durations) / len(durations)) if durations else None,
            "lastConclusion": conclusions[-1] if conclusions else None,
            "source": "github runs export" if runs else "unknown: no runs export supplied"}

def header(now, runs_file):
    if not _is_number(now): now = time.time()  # nan/inf guarded like summary
    s = summary(now)
    try:
        generated = datetime.datetime.fromtimestamp(
            now, datetime.timezone.utc).isoformat().replace("+00:00", "Z")
    except (OverflowError, OSError, ValueError):
        generated = datetime.datetime.fromtimestamp(
            time.time(), datetime.timezone.utc).isoformat().replace("+00:00", "Z")
    return {"generatedAt": generated,
            "triggers": s["sources"], "triggerTotal": s["total"],
            "staleSources": [x["source"] for x in s["sources"] if x["stale"]],
            "runnerMetrics": runner_metrics(runs_file)}

def parse_ts(value):
    if _is_number(value): return int(value)
    if not isinstance(value, str): return None
    try:
        return int(datetime.datetime.fromisoformat(
            str(value).replace("Z", "+00:00")).timestamp())
    except Exception: return None

def import_hook_log(file):
    recs = []
    try: lines = pathlib.Path(file).read_text(errors="replace").splitlines()
    except Exception:
        print(json.dumps({"error": "unmappable hook log"})); return 2
    for line in lines:
        try: e = json.loads(line)
        except Exception: continue
        if not isinstance(e, dict): continue
        started = e.get("started_at_ms")
        if not _is_number(started): continue
        payload = e.get("payload") if isinstance(e.get("payload"), dict) else {}
        idle = _valid_count(payload.get("idle_count"))
        wake = payload.get("wake")
        if idle is False or (wake is not None and not isinstance(wake, list)):
            continue  # unvalidated payload field: refuse, never store raw
        rec, err = validate_record(
            "hook:chilly-idle-watchdog",
            e.get("outcome") if e.get("outcome") in RESULTS else "unknown",
            int(started) // 1000, e.get("duration_ms"),
            f"idle={idle} wake={len(wake or [])}")
        if rec: recs.append(rec)
    print(json.dumps({"imported": append(recs)})); return 0

def import_cron_status(file):
    try: d = json.loads(pathlib.Path(file).read_text(errors="replace"))
    except Exception: d = None
    if not isinstance(d, dict):
        print(json.dumps({"error": "unmappable cron status"})); return 2
    source = f"cron:{d.get('job_id', '')}"
    at = d.get("last_run_at_utc") or d.get("last_success_at_utc")
    running, queued = _valid_count(d.get("running_runs")), _valid_count(d.get("queued_runs"))
    if running is False or queued is False:
        print(json.dumps({"error": "unvalidated cron counts refused"})); return 2
    rec, err = validate_record(
        source, d.get("last_status") if d.get("last_status") in RESULTS else "unknown",
        at, None, f"running={running} queued={queued}")
    if err:
        print(json.dumps({"error": "unmappable cron status"})); return 2
    print(json.dumps({"imported": append([rec])})); return 0

def import_github_runs(file):
    try: d = json.loads(pathlib.Path(file).read_text(errors="replace"))
    except Exception: d = None
    if not isinstance(d, (dict, list)):
        print(json.dumps({"error": "unmappable github runs export"})); return 2
    runs = d.get("runs", d if isinstance(d, list) else [])
    if not isinstance(runs, list): runs = []
    recs = []
    for r in runs:
        if not isinstance(r, dict): continue
        at = parse_ts(r.get("createdAt") or r.get("created_at"))
        if not at: continue
        result = str(r.get("conclusion") or r.get("status") or "unknown").lower()
        name = r.get("name")
        rec, err = validate_record(
            "github:workflow-run", result if result in RESULTS else "unknown",
            at, r.get("durationMs"),
            name[:60] if isinstance(name, str) else "")
        if rec: recs.append(rec)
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
