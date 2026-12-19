#!/usr/bin/env python3
"""Classify a GitHub native event into a factory route (dry-run).

The GitHub-hosted runner only classifies and summarises. It never spawns
agents: spawning is Muse VM only (5m polling dispatcher + 60s idle hook),
because runners are ephemeral and hold no Muse session or lease state.
Output carries ids/numbers/label names only -- never comment bodies,
secrets or PII. Config: config/github-events.json. Live parked, dry-run ON.
"""
import argparse, hashlib, json, os, pathlib, re, sys

SLA = {"ack_minutes": 15, "heartbeat_minutes": 30, "verdict_minutes": 60}
VERDICT = re.compile(r"\bverdict\b\s*:?\s*(pass|fail)\b", re.I)
HANDOFF = re.compile(r"(?m)^\s*HANDOFF\b")
ACK = re.compile(r"(?m)^\s*ACK\b")

def _labels(obj):
    return [str(x.get("name", ""))[:60] for x in (obj or {}).get("labels", []) if isinstance(x, dict)]

def classify(event_name, payload):
    payload = payload or {}
    action = str(payload.get("action", ""))
    route, reason, subject = "ignore", "unmatched event", {}
    if event_name == "issues" and action in ("opened", "reopened", "labeled"):
        issue = payload.get("issue", {})
        route, reason = "triage", f"issue {action}"
        subject = {"number": issue.get("number"), "labels": _labels(issue)}
    elif event_name == "issue_comment" and action == "created":
        issue, comment = payload.get("issue", {}), payload.get("comment", {})
        body = str(comment.get("body", ""))
        subject = {"number": issue.get("number"), "comment_id": comment.get("id")}
        m = VERDICT.search(body)
        if m:
            route, reason = f"verdict-{m.group(1).lower()}", "validator verdict marker"
        elif HANDOFF.search(body):
            route, reason = "handoff", "HANDOFF marker; next owners owe ACK 15m"
        elif ACK.search(body):
            route, reason = "ack", "ACK marker; heartbeat 30m, verdict 60m"
        else:
            reason = "unmarked comment ignored (no HANDOFF/ACK/verdict)"
    elif event_name == "pull_request":
        pr = payload.get("pull_request", {})
        subject = {"number": pr.get("number"), "labels": _labels(pr)}
        if action == "closed" and pr.get("merged"):
            route, reason = "merged", "pull request merged; staging/operations handoff"
        elif action in ("opened", "synchronize", "reopened", "labeled", "ready_for_review"):
            route, reason = "validation", f"pull request {action}"
        elif action == "closed":
            route, reason = "closed-unmerged", "pull request closed without merge"
    elif event_name == "workflow_run" and action == "completed":
        run = payload.get("workflow_run", {})
        subject = {"run_id": run.get("id"), "workflow": str(run.get("name", ""))[:60],
                   "head_branch": str(run.get("head_branch", ""))[:80]}
        if run.get("conclusion") == "failure":
            route, reason = "workflow-failure", "logs-first, retry once, then deduped alert"
        elif run.get("conclusion") == "success":
            route, reason = "workflow-success", "handoff to next stage/validators"
        else:
            reason = f"workflow conclusion {run.get('conclusion')} ignored"
    elif event_name == "push":
        ref = str(payload.get("ref", ""))
        subject = {"ref": ref[:120], "after": str(payload.get("after", ""))[:40]}
        if ref == "refs/heads/main":
            route, reason = "push-main", "main advanced; reconcile dashboard/staging state"
        else:
            reason = "non-main push ignored (quota-safe)"
    elif event_name == "schedule":
        route, reason = "schedule-fallback", "15m reconciliation sweep for missed events/breaches"
    elif event_name in ("repository_dispatch", "workflow_dispatch"):
        route, reason = "manual-dry-run", f"{event_name} invoke (dry-run)"
    key_src = json.dumps([event_name, action, subject], sort_keys=True)
    return {
        "event": event_name, "action": action, "route": route, "reason": reason,
        "subject": subject, "sla": dict(SLA), "dry_run": True, "live": "parked",
        "dedupe_key": hashlib.sha256(key_src.encode()).hexdigest()[:16],
        "spawn": {"target": "vm-dispatcher", "location": "muse-vm-only",
                  "runner_may_spawn": False,
                  "requested": route != "ignore"},
    }

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--event", default=os.environ.get("GITHUB_EVENT_NAME", ""))
    ap.add_argument("--payload", default=os.environ.get("GITHUB_EVENT_PATH", ""))
    ap.add_argument("--validate-config", action="store_true")
    args = ap.parse_args(argv)
    if args.validate_config:
        cfg = json.loads(pathlib.Path("config/github-events.json").read_text())
        assert cfg["dry_run"] is True and cfg["spawner"]["runner_may_spawn"] is False
        print("github-events config ok"); return 0
    payload = {}
    if args.payload and pathlib.Path(args.payload).exists():
        payload = json.loads(pathlib.Path(args.payload).read_text())
    decision = classify(args.event, payload)
    print(json.dumps(decision, sort_keys=True))
    summary = os.environ.get("GITHUB_STEP_SUMMARY")
    if summary:
        with open(summary, "a", encoding="utf-8") as fh:
            fh.write(f"### GitHub event router (dry-run)\n"
                     f"- event: `{decision['event']}` route: `{decision['route']}`\n"
                     f"- spawn target: Muse VM dispatcher only; runner never spawns\n"
                     f"- dedupe: `{decision['dedupe_key']}` SLA ack15/heartbeat30/verdict60\n")
    return 0

if __name__ == "__main__":
    sys.exit(main())
