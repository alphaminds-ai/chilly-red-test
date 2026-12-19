#!/usr/bin/env python3
"""Deterministic Chilly factory handover state machine + GitHub event dispatcher.

SPEC-055/057: finisher -> status:in-review + next-owner labels + HANDOFF;
receiver ACK <=15m (ceiling 30m), heartbeat lease, verdict <=60m; breach
alerts at 15/30/60m; retry max 3 then coordinator escalation; dropped-lease
detection; derived WIP/CONWIP caps; Gemini retired/removed (2026-12-18) never woken/assigned.
Public repo: HANDOFF/ACK/VERDICT/RETRY count only from trusted authors
(factory account, github-actions[bot], OWNER/MEMBER/COLLABORATOR);
missing author data fails closed (#255 forged-marker fix, restored Lane A).
No secret values are read, printed, or posted. Live parked, dry-run ON.
"""
import hashlib, json, os, re, sys, urllib.request, urllib.error
from datetime import datetime, timezone

VALIDATORS = ["qa-playwright", "pentest-security", "defect-hunter"]
RETIRED = {"gemini"}  # retired/removed 2026-12-18, never assigned
ACK_DUE_MIN, ACK_CEILING_MIN, VERDICT_DUE_MIN = 15, 30, 60
MAX_RETRIES, CONWIP_CAP, BUILD_CAP, VALIDATION_CAP = 3, 9, 3, 3
MARKER = "factory-dispatch"
# Author allowlist (#255; restored after post-PR292 whole-file overwrite
# dropped it from main while tests stayed): public repo, body text alone
# never proves HANDOFF/ACK/VERDICT/RETRY. Missing author data fails closed.
TRUSTED_LOGINS = {"sohail-adnan", "github-actions[bot]"}
TRUSTED_ASSOCIATIONS = {"OWNER", "MEMBER", "COLLABORATOR"}

def _author_fields(comment):
    user = comment.get("user") if isinstance(comment, dict) else None
    author = comment.get("author") if isinstance(comment, dict) else None
    login = None
    if isinstance(user, dict):
        login = user.get("login")
    if not login and isinstance(author, dict):
        login = author.get("login")
    if not login and isinstance(author, str):
        login = author
    if not login:
        login = comment.get("author_login") or comment.get("login")
    association = (comment.get("author_association")
                   or comment.get("authorAssociation"))
    return login, association

def trusted_comment(comment):
    """True only for allowlisted factory/bot/member comment authors."""
    if not isinstance(comment, dict):
        return False
    login, association = _author_fields(comment)
    if not login:
        return False  # fail closed: no author data, no trust
    if login in TRUSTED_LOGINS:
        return True
    return association in TRUSTED_ASSOCIATIONS

def parse_ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))

def owners_from_labels(labels):
    return [l[6:] for l in labels if l.startswith("agent:") and l[6:] not in RETIRED]

def next_owners_from_labels(labels):
    # next-owner: = who must act next (#255 retry2); agent: may be the
    # builder/finder and never implies ACK/verdict rights. Gemini excluded.
    out = []
    for l in labels:
        if l.startswith("next-owner:"):
            a = l[len("next-owner:"):]
            if a and a not in RETIRED and a not in out:
                out.append(a)
    return out

def _first_line(body):
    for line in (body or "").splitlines():
        s = re.sub(r"<!--.*?-->", "", line).strip().strip("#* ").strip()
        if s:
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
    # Exact position only (#255): "ACK <agent>" / "VERDICT PASS|FAIL <agent>".
    # A name mentioned later in the line never counts (spoof/quote guard).
    first = _first_line(body)
    m = re.match(r"ACK\s+([a-z0-9-]+)\b", first) or \
        re.match(r"VERDICT\s+(?:PASS|FAIL)\s+([a-z0-9-]+)\b", first)
    return m.group(1) if m and m.group(1) in allowed else None

def evaluate(issue, comments, now):
    """Return state + required actions for one issue. Pure/deterministic."""
    labels = [l["name"] if isinstance(l, dict) else l for l in issue.get("labels", [])]
    agent_owners = owners_from_labels(labels)
    next_owners = next_owners_from_labels(labels)
    owners = next_owners or agent_owners
    # Forged-marker guard (#255): untrusted authors never start clocks,
    # ACK, verdict, FAIL-reopen or RETRY-escalate.
    comments = [c for c in comments if trusted_comment(c)]
    handoffs = [c for c in comments if classify_comment(c.get("body", "")) == "handoff"]
    acks = [c for c in comments if classify_comment(c.get("body", "")) == "ack"]
    verdicts = [c for c in comments if classify_comment(c.get("body", "")) == "verdict"]
    state = {"issue": issue.get("number"), "owners": owners,
             "nextOwner": owners, "ack": None, "acks": {}, "ack_missing": [],
             "verdict": None,
             "deadline": None, "breaches": [], "actions": []}
    if "type:decision" in labels:
        state["actions"].append("exclude-from-conwip")
        return state
    if not handoffs:
        if "status:in-review" in labels:
            state["breaches"].append("missing-handoff")
            state["actions"].append("alert:coordinator:missing-handoff")
        return state
    # Cycle = earliest HANDOFF; a re-HANDOFF/quote never resets ACK/verdict
    # clocks or discards verdicts (#255 case 3, retry1). A new cycle starts
    # only after a FAIL disposition or a COMPLETE verdict set on the
    # previous cycle; a single incomplete PASS keeps the original cycle.
    # Required verdict set: validators always (SPEC-055), plus every named
    # next-owner slice (e.g. ui-ux-design) and legacy agent:ui-ux-design.
    # A pending next-owner therefore blocks close-or-merge (#255 retry2).
    required = list(VALIDATORS)
    for a in (["ui-ux-design"] if "ui-ux-design" in agent_owners else []) + next_owners:
        if a not in required:
            required.append(a)
    def _verdicts_since(ts, until=None):
        out = {}
        for c in sorted(verdicts, key=lambda c: c["created_at"]):  # latest wins by time
            a = _named_agent(c.get("body", ""), required)
            at = parse_ts(c["created_at"])
            if a and at >= ts and (until is None or at < until):
                out[a] = c  # latest per validator wins
        return out
    cycle = sorted(handoffs, key=lambda c: c["created_at"])[0]
    for h in sorted(handoffs, key=lambda c: c["created_at"])[1:]:
        got = _verdicts_since(parse_ts(cycle["created_at"]),
                              parse_ts(h["created_at"]))
        disposed = len(got) == len(required) or any(
            re.match(r"VERDICT\s+FAIL\b", _first_line(c.get("body", "")))
            for c in got.values())
        if disposed:
            cycle = h
    handoff_at = parse_ts(cycle["created_at"])
    state["handoff_id"] = cycle.get("id") or cycle["created_at"]
    state["deadline"] = {"ack": ACK_DUE_MIN, "verdict": VERDICT_DUE_MIN}
    age_min = (now - handoff_at).total_seconds() / 60
    # ACK is per required slice (#262): every required validator (plus a
    # labelled ui-ux-design / next-owner slice) must ACK by name. One
    # validator ACK never masks the others, and a builder agent: label
    # alone never ACKs a validator handoff (#255 retry2). state["ack"]
    # stays the earliest required ACK for compatibility.
    ack_by = {}
    for c in sorted(acks, key=lambda c: c["created_at"]):
        a = _named_agent(c.get("body", ""), required)
        if a and parse_ts(c["created_at"]) >= handoff_at and a not in ack_by:
            ack_by[a] = c["created_at"]
    state["acks"] = ack_by
    state["ack_missing"] = [a for a in required if a not in ack_by]
    if ack_by:
        state["ack"] = min(ack_by.values())
    # Verdict set first: a complete all-PASS set supersedes ACK noise
    # (QA/defect residual on #262: ack breach + alert + close-or-merge
    # together was contradictory; ack_missing stays truthful).
    got = _verdicts_since(handoff_at)
    fails = [a for a, c in got.items()
             if re.match(r"VERDICT\s+FAIL\b", _first_line(c.get("body", "")))]
    complete_pass = len(got) == len(required) and not fails
    if state["ack_missing"] and not complete_pass:
        state["actions"].append("awaiting-acks:" + ",".join(state["ack_missing"]))
        if age_min > ACK_CEILING_MIN:
            state["breaches"].append("ack-ceiling-30m")
            state["actions"].append("alert:coordinator:ack-ceiling")
        elif age_min > ACK_DUE_MIN:
            state["breaches"].append("ack-due-15m")
            state["actions"].append("alert:owners:ack-due")
    # Verdict: validators only; close-or-merge only when EVERY required
    # validator PASSes (one PASS word/agent is never false Done, #255).
    if fails:
        state["verdict"] = max(c["created_at"] for c in got.values())
        state["actions"].append("reopen-to-builder")
    elif len(got) == len(required):
        state["verdict"] = max(c["created_at"] for c in got.values())
        state["actions"].append("close-or-merge")
    else:
        if got:
            state["actions"].append(
                "awaiting-validators:" + ",".join(a for a in required if a not in got))
        if age_min > VERDICT_DUE_MIN:
            state["breaches"].append("verdict-60m")
            state["actions"].append("alert:coordinator:verdict-overdue")
    # RETRY per handoff cycle, trusted authors only (#255 residual).
    retries = sum(1 for c in comments
                  if re.match(r"RETRY\b", _first_line(c.get("body", "")))
                  and c.get("created_at", "") >= cycle["created_at"])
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

_SAFE_ID = re.compile(r"[A-Za-z0-9._-]{1,64}\Z")

def sanitize_id(value):
    """Allowlist one identifier segment (#262 marker-breakout fix).

    kind / cycle / handoff identifiers come from dispatch payloads and are
    interpolated into the HTML-comment dedupe marker, HANDOFF body and
    logs. Anything outside ^[A-Za-z0-9._-]{1,64}$ (marker terminators,
    newlines, forged ACK/VERDICT lines, overlong values) is replaced by a
    stable hash, so dedupe distinctness is kept but the value can never
    break out of the marker or forge a validator slice.
    """
    s = "" if value is None else str(value)
    if _SAFE_ID.match(s):
        return s
    return "h-" + hashlib.sha256(s.encode()).hexdigest()[:16]

def alert_key(kind, ref):
    # Defense in depth: every colon-separated segment is sanitized, so a
    # malicious kind/ref can never terminate the HTML marker. Well-formed
    # keys are unchanged (factory-dispatch:<kind>:<ref>).
    parts = [MARKER, sanitize_id(kind)]
    parts += [sanitize_id(p) for p in str(ref).split(":")]
    return ":".join(parts)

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
    except (urllib.error.HTTPError, urllib.error.URLError) as e:
        print(f"api {method} {path} -> {getattr(e, 'code', 'error')}")
        return None  # unknown != empty: callers fail closed (#255 case 4)

def api_all(path):
    out, page = [], 1
    sep = "&" if "?" in path else "?"
    while True:
        batch = api("GET", f"{path}{sep}per_page=100&page={page}")
        if not isinstance(batch, list): return None
        if not batch: return out
        out += batch
        if len(batch) < 100: return out
        page += 1

def comment_once_status(repo, number, key, body):
    """comment_once with outcome: (status, id), status in
    posted|duplicate|unknown. Callers gating a destructive follow-up
    (e.g. auto-close PATCH, #300 retry1) must require posted|duplicate:
    unknown means the evidence comment may not exist (fail closed)."""
    # Defense in depth (#262): sanitize the dedupe key segment-wise before
    # marker/body/log use, whatever the caller passed.
    key = ":".join(sanitize_id(p) for p in str(key).split(":"))
    existing = api_all(f"/repos/{repo}/issues/{number}/comments")
    if existing is None:
        print(f"dedupe unknown, not posting {key} (fail closed)")
        return "unknown", None
    # Only a trusted author's marker dedupes (#255): an outsider copying
    # a predictable marker must not suppress the real HANDOFF/alert.
    if any(trusted_comment(c) and f"<!-- {key} -->" in (c.get("body") or "")
           for c in existing):
        print(f"dedupe skip {key}")
        return "duplicate", None
    out = api("POST", f"/repos/{repo}/issues/{number}/comments",
              {"body": f"<!-- {key} -->\n{body}"}) or {}
    print(f"comment {out.get('id')} on #{number} key={key}")
    return ("posted", out.get("id")) if out.get("id") else ("unknown", None)

def comment_once(repo, number, key, body):
    return comment_once_status(repo, number, key, body)[1]

def raise_failure_alert(repo, name, run_id, branch, ref=None, reason=""):
    """Raise/comment the deduped [factory-alert] for a failed run.
    Returns True only when an alert issue/comment is confirmed present;
    dedupe-unknown or POST failure returns False (fail closed, caller
    must surface it, never swallow). Shared by attempt>=2 failure and
    the attempt-1 rerun-refused path (#300 retry1)."""
    body = (f"ALERT: workflow **{name}** failed (run {run_id}, "
            f"branch `{branch}`).{reason} Owner: cicd-devsecops. "
            f"Next: inspect redacted logs, fix, rerun. No secret "
            f"values in this alert. Live parked, dry-run ON.")
    if ref:
        status, _ = comment_once_status(
            repo, ref, alert_key(f"wf-fail-{name}", run_id), body)
        if status == "unknown":
            return False
        add_labels(repo, ref, ["agent:cicd-devsecops"])
        return True
    title = f"[factory-alert] {name} failed on {branch}"
    open_alerts = api_all(
        f"/repos/{repo}/issues?state=open&labels=factory-alert")
    if open_alerts is None:
        # Dedupe unknown != no alert: fail closed, never POST a
        # possible duplicate alert issue (#255 case 4 retry1).
        print("alert dedupe unknown, not posting issue (fail closed)")
        return False
    match = [i for i in open_alerts
             if i.get("title") == title and "pull_request" not in i]
    if match:
        status, _ = comment_once_status(
            repo, match[0]["number"],
            alert_key(f"wf-fail-{name}", run_id), body)
        return status != "unknown"
    out = api("POST", f"/repos/{repo}/issues",
              {"title": title, "body": body,
               "labels": ["agent:cicd-devsecops", "priority:high",
                          "status:todo"]}) or {}
    print(f"alert issue {out.get('number')}")
    if not out.get("number"):
        return False
    add_labels(repo, out["number"], ["factory-alert"])
    return True

def handle_rerun_refused(repo, name, run_id, branch):
    """#300 retry1: attempt-1 alert is deferred only because
    factory-dispatch auto-retries once. If `gh run rerun` is refused
    there is no attempt 2, so the refusal itself must raise the
    deduped factory-alert; returning False makes the workflow step
    fail visibly instead of hiding the failure."""
    print(f"rerun refused for {name} run {run_id}: raising factory-alert")
    return raise_failure_alert(
        repo, name, run_id, branch,
        reason=" Auto-retry rerun was refused (already rerun or not "
               "rerunnable), so no attempt 2 will run; this alert "
               "owns the failure (#300).")

def add_labels(repo, number, labels):
    api("POST", f"/repos/{repo}/issues/{number}/labels", {"labels": labels})


def dispatch_workflow(repo, workflow):
    """workflow_dispatch via API (token dispatch triggers workflows, unlike
    token push). Returns True only on a confirmed dispatch response."""
    out = api("POST", f"/repos/{repo}/actions/workflows/{workflow}/dispatches",
              {"ref": "main"})
    print(f"dispatch {workflow} -> {out}")
    return out is not None

def _run_active_or_recent(runs, workflow, now=None):
    """Storm guard: True if a run of workflow on main is queued/running
    or was created <5m ago (parallel chain invocations dedupe to one
    dispatch; schedule catch-up retries after the window)."""
    now = now or datetime.now(timezone.utc)
    for r in runs:
        if not (r.get("path") or "").endswith("/" + workflow):
            continue
        if r.get("head_branch") not in (None, "main"):
            continue
        if r.get("status") in ("queued", "in_progress", "waiting",
                                "pending", "requested"):
            return True
        try:
            age = (now - parse_ts(r["created_at"])).total_seconds()
        except Exception:
            continue
        if 0 <= age < 300:
            return True
    return False

def chain_cycle_stage06(repo):
    """Idempotent Stage06 chain (#250 token-push gap): GITHUB_TOKEN
    auto-merge fires no push workflows, so on schedule/workflow_run
    success scan recent main commits; for each cycle merge ensure its
    v0.1.NN tag AND GitHub release exist (tag-exists/release-missing
    recovers a failed release dispatch), dispatching Release/Deploy/
    CI/Security at most once per active-or-recent window. Fail closed
    on unknown commits/runs state (never storm on unknown)."""
    commits = api("GET", f"/repos/{repo}/commits?sha=main&per_page=30")
    if not isinstance(commits, list):
        print("stage06 chain: commits unknown, fail closed"); return
    runs_d = api("GET", f"/repos/{repo}/actions/runs?per_page=50")
    runs = runs_d.get("workflow_runs") if isinstance(runs_d, dict) else None
    if not isinstance(runs, list):
        print("stage06 chain: runs unknown, fail closed"); return
    acted = False
    for c in commits:
        msg = ((c.get("commit") or {}).get("message") or "").splitlines()[0]
        m = re.search(r"cycle-(\d\d)", msg)
        if not m or not msg.startswith("Merge pull request"):
            continue
        tag = f"v0.1.{int(m.group(1))}"
        existing = api("GET", f"/repos/{repo}/git/ref/tags/{tag}")
        if not (isinstance(existing, dict) and existing.get("ref")):
            print(f"stage06 chain: creating {tag} at {c.get('sha')}")
            api("POST", f"/repos/{repo}/git/refs",
                {"ref": f"refs/tags/{tag}", "sha": c.get("sha")})
            acted = True
        release = api("GET", f"/repos/{repo}/releases/tags/{tag}")
        if isinstance(release, dict) and release.get("tag_name"):
            continue
        if _run_active_or_recent(runs, "release.yml"):
            print(f"stage06 chain: release run active/recent, skip {tag}")
            continue
        print(f"stage06 chain: dispatching release {tag}")
        api("POST", f"/repos/{repo}/actions/workflows/release.yml/dispatches",
            {"ref": "main", "inputs": {"tag": tag}})
        acted = True
        runs = runs + [{"path": ".github/workflows/release.yml",
                        "head_branch": "main", "status": "queued",
                        "created_at": datetime.now(timezone.utc).isoformat()}]
    if not acted:
        print("stage06 chain: nothing to chain (deduped/complete)"); return
    for wf in ("deploy.yml", "ci.yml", "security.yml"):
        if _run_active_or_recent(runs, wf):
            print(f"stage06 chain: {wf} active/recent, skip dispatch")
            continue
        dispatch_workflow(repo, wf)

def handle_event(event_name, event, repo):
    sender = (event.get("sender") or {}).get("type", "")
    if sender == "Bot" and event_name == "issue_comment":
        print("ignore bot comment (loop guard)"); return
    if event_name in ("repository_dispatch", "workflow_dispatch"):
        payload = event.get("client_payload") or event.get("inputs") or {}
        try: number = int(payload.get("issue") or 0)
        except (TypeError, ValueError): number = 0
        # kind is payload-controlled: allowlist-sanitize before marker,
        # body or log use (#262 marker-breakout forged ACK/VERDICT).
        kind = sanitize_id(event.get("action") or payload.get("event")
                           or "factory-handoff")
        if number:
            add_labels(repo, number, ["status:in-review"] +
                       [f"agent:{v}" for v in VALIDATORS] +
                       [f"next-owner:{v}" for v in VALIDATORS])
            # Dedupe per handoff cycle, never per issue forever (#262): a
            # second cycle (new handoff_id/run_id, or a later minute when
            # the caller supplies none) must post a fresh HANDOFF, while a
            # retry of the same cycle still dedupes.
            cycle = sanitize_id(
                payload.get("handoff_id") or payload.get("cycle")
                or payload.get("run_id") or payload.get("id")
                or datetime.now(timezone.utc).strftime("%Y%m%d%H%M"))
            comment_once(repo, number, alert_key(kind, f"{number}:{cycle}"),
                f"HANDOFF (GitHub trigger `{kind}`): next owners "
                f"{', '.join(VALIDATORS)} in parallel. ACK due +15m, "
                f"verdict due +60m with evidence. Muse pull dispatcher "
                f"(5m) + idle hook (60s) spawn owners; Gemini retired, not assigned.")
        return
    if event_name == "workflow_run":
        run = event["workflow_run"]
        name, concl = run["name"], run.get("conclusion")
        prs = run.get("pull_requests") or []
        ref = prs[0]["number"] if prs else None
        if concl == "failure" and run.get("run_attempt") == 1:
            # #300: factory-dispatch auto-retries attempt 1 once and
            # "alert path owns second failure"; alerting here created
            # false alert #299 for run 50430479819, whose retry
            # succeeded. Defer: attempt>=2 failure alerts below.
            print(f"attempt-1 failure {name} run {run['id']}: "
                  "auto-retry owns it, alert deferred to attempt 2")
            return
        if concl == "success":
            # #300: a green run resolves any stale factory-alert for
            # the same workflow/branch (e.g. manual rerun success);
            # never leave a false alert open. Fail closed on unknown.
            title = f"[factory-alert] {name} failed on {run['head_branch']}"
            open_alerts = api_all(
                f"/repos/{repo}/issues?state=open&labels=factory-alert")
            if open_alerts is None:
                print("stale-alert scan unknown, not closing (fail closed)")
            else:
                for i in open_alerts:
                    if i.get("title") != title or "pull_request" in i:
                        continue
                    # Recency (#300 retry1): a delayed success from an
                    # older run must not close an alert opened/updated
                    # by a newer failure. Unparseable/missing stamps
                    # fail closed (leave open for a human).
                    try:
                        alert_at = parse_ts(i.get("updated_at")
                                            or i["created_at"])
                        success_at = parse_ts(run.get("updated_at")
                                              or run["created_at"])
                    except Exception:
                        print(f"alert #{i['number']} recency unknown, "
                              "not closing (fail closed)")
                        continue
                    if alert_at > success_at:
                        print(f"alert #{i['number']} newer than success "
                              f"run {run['id']}, not closing")
                        continue
                    status, _ = comment_once_status(
                        repo, i["number"],
                        alert_key(f"wf-ok-close-{name}", run["id"]),
                        f"Resolved: workflow **{name}** succeeded "
                        f"(run {run['id']}, branch "
                        f"`{run['head_branch']}`). Auto-closing "
                        "stale factory-alert (#300).")
                    if status == "unknown":
                        # Gate PATCH on evidence comment (#300 retry1):
                        # never close without the resolution record.
                        print(f"evidence comment unknown for "
                              f"#{i['number']}, not closing (fail closed)")
                        continue
                    api("PATCH", f"/repos/{repo}/issues/{i['number']}",
                        {"state": "closed", "state_reason": "completed"})
                    print(f"closed stale alert #{i['number']}")
        if concl == "failure":
            raise_failure_alert(repo, name, run["id"],
                                run["head_branch"], ref=ref)
        elif concl == "success" and name == "Deploy staging":
            body = ("HANDOFF: staging deploy succeeded (run %s). Next owners "
                    "qa-playwright + defect-hunter: smoke + Playwright "
                    "390/1440 light/dark on test.blackbyte.net, verdict "
                    "+60m. Failure = defect reopen + rollback path." % run["id"])
            if ref:
                comment_once(repo, ref, alert_key("deploy-ok", run["id"]), body)
        if concl == "success" and name in ("CI", "Security", "Deploy staging"):
            chain_cycle_stage06(repo)
        if concl == "success" and name == "Deploy staging":
            pass
        elif concl == "success" and name in ("CI", "Security") and ref:
            add_labels(repo, ref, [f"next-owner:{v}" for v in VALIDATORS])
            comment_once(repo, ref, alert_key(f"wf-ok-{name}", run["id"]),
                f"HANDOFF: {name} green (run {run['id']}). Validators "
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
            st = evaluate(issue, comments, now) if isinstance(comments, list) else {"breaches": [], "owners": []}
            for breach in st["breaches"]:
                comment_once(repo, issue["number"],
                             alert_key(f"breach-{breach}", f"{issue['number']}:{st.get('handoff_id','none')}"),
                             f"ALERT breach `{breach}` on handover. Owners: "
                             f"{', '.join(st['owners']) or 'unassigned'}. "
                             f"ACK +15m / ceiling 30m / verdict +60m. "
                             f"Escalate coordinator if unresolved.")
        chain_cycle_stage06(repo)
        return
    # issues / issue_comment / pull_request: record trigger, state machine runs in dispatcher
    obj = event.get("issue") or event.get("pull_request") or {}
    if obj.get("number"):
        print(f"trigger {event_name} #{obj['number']} action={event.get('action')}")

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "rerun-refused":
        # Invoked by factory-dispatch retry step only when
        # `gh run rerun` was refused (#300 retry1). Exit non-zero if
        # the alert could not be confirmed, so the step fails visibly.
        ok = handle_rerun_refused(os.environ["GITHUB_REPOSITORY"],
                                  os.environ["WORKFLOW_NAME"],
                                  os.environ["RUN_ID"],
                                  os.environ["HEAD_BRANCH"])
        sys.exit(0 if ok else 1)
    elif len(sys.argv) > 1 and sys.argv[1] == "evaluate":
        data = json.load(sys.stdin)
        print(json.dumps(evaluate(data["issue"], data["comments"],
                                  parse_ts(data["now"])), indent=2))
    else:
        with open(os.environ["GITHUB_EVENT_PATH"]) as f:
            handle_event(os.environ["GITHUB_EVENT_NAME"], json.load(f),
                         os.environ["GITHUB_REPOSITORY"])
