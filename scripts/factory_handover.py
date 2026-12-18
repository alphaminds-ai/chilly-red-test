#!/usr/bin/env python3
"""Deterministic Chilly factory handover state machine + GitHub event dispatcher.

SPEC-055/057: finisher -> status:in-review + next-owner labels + HANDOFF;
receiver ACK <=15m (ceiling 30m), heartbeat lease, verdict <=60m; breach
alerts at 15/30/60m; retry max 3 then coordinator escalation; dropped-lease
detection; derived WIP/CONWIP caps; Gemini dormant (SPEC-056) never woken.
No secret values are read, printed, or posted. Live parked, dry-run ON.
"""
import json, os, re, sys, urllib.request, urllib.error
from datetime import datetime, timezone

VALIDATORS = ["qa-playwright", "pentest-security", "defect-hunter"]
DORMANT = {"gemini"}
ACK_DUE_MIN, ACK_CEILING_MIN, VERDICT_DUE_MIN = 15, 30, 60
MAX_RETRIES, CONWIP_CAP, BUILD_CAP, VALIDATION_CAP = 3, 9, 3, 3
MARKER = "factory-dispatch"

def parse_ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))

def owners_from_labels(labels):
    return [l[6:] for l in labels if l.startswith("agent:") and l[6:] not in DORMANT]

def _first_line(body):
    for line in (body or "").splitlines():
        s = line.strip()
        if s and not s.startswith("<!--"):
            return s
    return ""

def classify_comment(body):
    # Anchored (#255): quoting HANDOFF/ACK/PASS never resets clocks/fakes Done.
    first = _first_line(body)
    if re.match(r"HANDOFF\b", first): return "handoff"
    if re.match(r"ACK\s+[a-z0-9-]+\b", first): return "ack"
    if re.match(r"VERDICT\s+(PASS|FAIL)\b", first): return "verdict"
    if f"<!-- {MARKER}:" in (body or ""): return "dispatch"
    return "other"

def _named_agent(body, allowed):
    first = _first_line(body)
    return next((a for a in allowed
                 if re.search(r"\b"+re.escape(a)+r"\b", first)), None)

def evaluate(issue, comments, now):
    """Return state + required actions for one issue. Pure/deterministic."""
    labels = [l["name"] if isinstance(l, dict) else l for l in issue.get("labels", [])]
    owners = owners_from_labels(labels)
    handoffs = [c for c in comments if classify_comment(c.get("body", "")) == "handoff"]
    acks = [c for c in comments if classify_comment(c.get("body", "")) == "ack"]
    verdicts = [c for c in comments if classify_comment(c.get("body", "")) == "verdict"]
    retries = sum(1 for c in comments if "RETRY" in (c.get("body") or ""))
    state = {"issue": issue.get("number"), "owners": owners,
             "nextOwner": owners, "ack": None, "verdict": None,
             "deadline": None, "breaches": [], "actions": []}
    if "type:decision" in labels:
        state["actions"].append("exclude-from-conwip")
        return state
    if not handoffs:
        if "status:in-review" in labels:
            state["breaches"].append("missing-handoff")
            state["actions"].append("alert:coordinator:missing-handoff")
        return state
    handoff_at = parse_ts(handoffs[-1]["created_at"])
    state["handoff_id"] = handoffs[-1].get("id") or handoffs[-1]["created_at"]
    state["deadline"] = {"ack": ACK_DUE_MIN, "verdict": VERDICT_DUE_MIN}
    age_min = (now - handoff_at).total_seconds() / 60
    allowed = owners or VALIDATORS
    ack_after = [c for c in acks if parse_ts(c["created_at"]) >= handoff_at
                 and _named_agent(c.get("body",""), allowed)]
    verdict_after = [c for c in verdicts if parse_ts(c["created_at"]) >= handoff_at
                     and _named_agent(c.get("body",""), allowed+VALIDATORS)]
    if ack_after:
        state["ack"] = ack_after[0]["created_at"]
    elif age_min > ACK_CEILING_MIN:
        state["breaches"].append("ack-ceiling-30m")
        state["actions"].append("alert:coordinator:ack-ceiling")
    elif age_min > ACK_DUE_MIN:
        state["breaches"].append("ack-due-15m")
        state["actions"].append("alert:owners:ack-due")
    if verdict_after:
        state["verdict"] = verdict_after[-1]["created_at"]
        body = verdict_after[-1].get("body", "")
        state["actions"].append("close-or-merge" if re.match(r"VERDICT\s+PASS\b", _first_line(body))
                                 else "reopen-to-builder")
    elif age_min > VERDICT_DUE_MIN:
        state["breaches"].append("verdict-60m")
        state["actions"].append("alert:coordinator:verdict-overdue")
    if retries >= MAX_RETRIES:
        state["actions"].append("escalate:coordinator+architect:retry-limit")
    return state

def caps(active_issues, build_leases, validation_leases):
    active = [i for i in active_issues
              if "type:decision" not in [l["name"] if isinstance(l, dict) else l
                                         for l in i.get("labels", [])]]
    return {"conwip": len(active), "conwip_ok": len(active) <= CONWIP_CAP,
            "wip_build": len(build_leases), "build_ok": len(build_leases) <= BUILD_CAP,
            "validation": len(validation_leases),
            "validation_ok": len(validation_leases) <= VALIDATION_CAP}

def alert_key(kind, ref):
    return f"{MARKER}:{kind}:{ref}"

# ---- GitHub event handling (Actions runtime; token from env, never printed) ----
def api(method, path, payload=None):
    req = urllib.request.Request(
        "https://api.github.com" + path, method=method,
        data=json.dumps(payload).encode() if payload is not None else None,
        headers={"Authorization": "Bearer " + os.environ["GH_TOKEN"],
                 "Accept": "application/vnd.github+json",
                 "Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        print(f"api {method} {path} -> {e.code}")
        return {}

def api_all(path):
    out, page = [], 1
    sep = "&" if "?" in path else "?"
    while True:
        batch = api("GET", f"{path}{sep}per_page=100&page={page}")
        if not isinstance(batch, list) or not batch: return out
        out += batch
        if len(batch) < 100: return out
        page += 1

def comment_once(repo, number, key, body):
    existing = api_all(f"/repos/{repo}/issues/{number}/comments")
    if isinstance(existing, list) and any(key in (c.get("body") or "") for c in existing):
        print(f"dedupe skip {key}")
        return None
    out = api("POST", f"/repos/{repo}/issues/{number}/comments",
              {"body": f"<!-- {key} -->\n{body}"})
    print(f"comment {out.get('id')} on #{number} key={key}")
    return out.get("id")

def add_labels(repo, number, labels):
    api("POST", f"/repos/{repo}/issues/{number}/labels", {"labels": labels})

def handle_event(event_name, event, repo):
    sender = (event.get("sender") or {}).get("type", "")
    if sender == "Bot" and event_name == "issue_comment":
        print("ignore bot comment (loop guard)"); return
    if event_name in ("repository_dispatch", "workflow_dispatch"):
        payload = event.get("client_payload") or event.get("inputs") or {}
        try: number = int(payload.get("issue") or 0)
        except (TypeError, ValueError): number = 0
        kind = event.get("action") or payload.get("event") or "factory-handoff"
        if number:
            add_labels(repo, number, ["status:in-review"] +
                       [f"agent:{v}" for v in VALIDATORS])
            comment_once(repo, number, alert_key(kind, number),
                f"HANDOFF (GitHub trigger `{kind}`): next owners "
                f"{', '.join(VALIDATORS)} in parallel. ACK due +15m, "
                f"verdict due +60m with evidence. Muse pull dispatcher "
                f"(5m) + idle hook (60s) spawn owners; Gemini dormant.")
        return
    if event_name == "workflow_run":
        run = event["workflow_run"]
        name, concl = run["name"], run.get("conclusion")
        prs = run.get("pull_requests") or []
        ref = prs[0]["number"] if prs else None
        if concl == "failure":
            body = (f"ALERT: workflow **{name}** failed (run {run['id']}, "
                    f"branch `{run['head_branch']}`). Owner: cicd-devsecops. "
                    f"Next: inspect redacted logs, fix, rerun. No secret "
                    f"values in this alert. Live parked, dry-run ON.")
            if ref:
                comment_once(repo, ref, alert_key(f"wf-fail-{name}", run["id"]), body)
                add_labels(repo, ref, ["agent:cicd-devsecops"])
            else:
                title = f"[factory-alert] {name} failed on {run['head_branch']}"
                open_alerts = api_all(f"/repos/{repo}/issues?state=open&labels=factory-alert")
                match = [i for i in open_alerts if isinstance(open_alerts, list)
                         and i.get("title") == title] if isinstance(open_alerts, list) else []
                if match:
                    comment_once(repo, match[0]["number"],
                                 alert_key(f"wf-fail-{name}", run["id"]), body)
                else:
                    out = api("POST", f"/repos/{repo}/issues",
                              {"title": title, "body": body,
                               "labels": ["agent:cicd-devsecops", "priority:high", "status:todo"]})
                    print(f"alert issue {out.get('number')}")
                    if out.get("number"):
                        add_labels(repo, out["number"], ["factory-alert"])
        elif concl == "success" and name == "Deploy staging":
            body = ("HANDOFF: staging deploy succeeded (run %s). Next owners "
                    "qa-playwright + defect-hunter: smoke + Playwright "
                    "390/1440 light/dark on test.blackbyte.net, verdict "
                    "+60m. Failure = defect reopen + rollback path." % run["id"])
            if ref:
                comment_once(repo, ref, alert_key("deploy-ok", run["id"]), body)
        elif concl == "success" and name in ("CI", "Security") and ref:
            comment_once(repo, ref, alert_key(f"wf-ok-{name}", run["id"]),
                f"{name} green (run {run['id']}). Validators "
                f"{', '.join(VALIDATORS)}: ACK +15m, verdict +60m. "
                f"Auto-merge only when CI+Security green AND validator "
                f"PASS evidence present (test repo only, never live).")
        return
    if event_name == "check_run":
        cr = event.get("check_run") or {}
        if cr.get("conclusion") == "failure":
            print(f"check_run failed: {cr.get('name')} (workflow_run alert owns dedupe)")
        return
    if event_name == "schedule":
        issues = api_all(f"/repos/{repo}/issues?state=open&labels=status:in-review")
        now = datetime.now(timezone.utc)
        for issue in issues if isinstance(issues, list) else []:
            if "pull_request" in issue:
                continue
            comments = api_all(f"/repos/{repo}/issues/{issue['number']}/comments")
            st = evaluate(issue, comments if isinstance(comments, list) else [], now)
            for breach in st["breaches"]:
                comment_once(repo, issue["number"],
                             alert_key(f"breach-{breach}", f"{issue['number']}:{st.get('handoff_id','none')}"),
                             f"ALERT breach `{breach}` on handover. Owners: "
                             f"{', '.join(st['owners']) or 'unassigned'}. "
                             f"ACK +15m / ceiling 30m / verdict +60m. "
                             f"Escalate coordinator if unresolved.")
        return
    # issues / issue_comment / pull_request: record trigger, state machine runs in dispatcher
    obj = event.get("issue") or event.get("pull_request") or {}
    if obj.get("number"):
        print(f"trigger {event_name} #{obj['number']} action={event.get('action')}")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "evaluate":
        data = json.load(sys.stdin)
        print(json.dumps(evaluate(data["issue"], data["comments"],
                                  parse_ts(data["now"])), indent=2))
    else:
        with open(os.environ["GITHUB_EVENT_PATH"]) as f:
            handle_event(os.environ["GITHUB_EVENT_NAME"], json.load(f),
                         os.environ["GITHUB_REPOSITORY"])
