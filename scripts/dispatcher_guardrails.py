#!/usr/bin/env python3
"""Dispatcher guardrails: countable HANDOFF/ACK/VERDICT + respawn planning.

Countable only when ALL hold (anything else is `uncountable` with a reason,
never silently counted):
- posted on the pull request itself, not the linked issue;
- author is trusted (agents post as the repo owner account; a fork/random
  author can never ACK or verdict a validation slice);
- first line is the exact template with the exact full 40-hex head:
    HANDOFF head=<40hex> next owners <csv> ...
    ACK <agent> <YYYY-MM-DD HH:MM Asia/Dubai> lease-30m head=<40hex>
    VERDICT PASS|FAIL <agent> head=<40hex>
  Abbreviated heads, `head <sha>` without `=`, or head on a later line are
  missing_exact_head_first_line. A VERDICT embedded in an ACK body is
  verdict_embedded_in_ack and counts as neither ACK nor verdict. A
  HANDOFF/ACK/VERDICT buried below the first line is wrong_format.
- head equals the PR's current head (else stale_head);
- agent is a named validator for this handover (else unknown_validator);
  empty validators counts nothing, HANDOFF owners must be known and
  non-retired (gemini and variants gemini2/google-gemini/x-gemini never
  count or generate), and an ACK declared time must be within ten
  minutes of the comment created_at.

Validators with an unacknowledged handover (or ACK without verdict) are
protected_from_reassignment: the dispatcher must not give that lane other
work or replace the validator; it may only respawn the same lane for the
same PR/head. Dropped/stale leases and unacked handovers respawn with
dedupe keys (pr+agent+head+level) and escalation at 15/30/60 minutes:
respawn -> escalate_coordinator -> escalate_coordinator_architect.
Validation cap is 3 parallel slices; excess respawns queue, never spawn.

Pure/deterministic: no network, no GitHub calls. The dispatcher cron feeds
it quota-gated CLI excerpts; fixtures prove it in tests.

Generators (Sohail 2026-12-19, keep triggers, no webhook): the finisher
never hand-types a HANDOFF/ACK/VERDICT. generate_handoff/generate_ack/
generate_verdict emit the exact first line classify() counts, and refuse
abbreviated/non-hex heads, empty/duplicate/retired owners, and non
PASS|FAIL verdicts -- an uncountable handover is prevented at creation,
not discovered 15 minutes later as a missed ACK.

Validation queue order (Sohail 2026-12-19): PR318, then PR336, then
PR332, then PR325 pull first when a validation slot frees; everything
else oldest handover first. order_validation_queue splits the ordered
queue into active (validation cap 3 minus already-active) and
queued_cap; excess never spawns a fourth validation lease.
"""
import argparse, datetime, json, math, re, sys

TRUSTED_AUTHORS = {"sohail-adnan"}
VALIDATION_CAP = 3
ACK_DUE_MIN, HEARTBEAT_DUE_MIN, VERDICT_DUE_MIN = 15, 30, 60
_HEAD = r"([0-9a-f]{40})"
HANDOFF_RE = re.compile(rf"^HANDOFF head={_HEAD} next owners ([a-z0-9-]+(?:,[a-z0-9-]+)*) in parallel\. ACK due \+15m verdict due \+60m$")
ACK_RE = re.compile(rf"^ACK ([a-z0-9-]+) (\d{{4}}-\d{{2}}-\d{{2}} \d{{2}}:\d{{2}}) Asia/Dubai lease-30m head={_HEAD}$")
VERDICT_RE = re.compile(rf"^VERDICT (PASS|FAIL) ([a-z0-9-]+) head={_HEAD}$")
_KIND_RE = re.compile(r"^(HANDOFF|ACK|VERDICT)\b")


def _first_line(body):
    # Actual first line only: leading blank lines bury the template.
    # Normalise leading/trailing spaces, tabs and CR, nothing else.
    return str(body or "").split("\n", 1)[0].strip(" \t\r")


RETIRED_OWNERS = {"gemini"}  # retired/removed; never a next owner
ACK_CLOCK_TOLERANCE_SEC = 600  # declared ACK time vs GitHub created_at


def _is_retired(agent):
    """True if the retired token appears anywhere in the slug.

    gemini, gemini2, google-gemini, x-gemini and suffix variants such as
    xgemini / gemini-x / x-gemini2 all fail closed.
    """
    if not isinstance(agent, str):
        return True
    return any(r in agent for r in RETIRED_OWNERS)


def _created_epoch(comment):
    """Comment created_at as epoch seconds (epoch number or ISO-8601), else None."""
    raw = comment.get("created_at")
    if isinstance(raw, bool) or raw is None:
        return None
    if isinstance(raw, (int, float)):
        value = float(raw)
        return value if math.isfinite(value) else None
    if isinstance(raw, str):
        try:
            dt = datetime.datetime.fromisoformat(raw.replace("Z", "+00:00"))
        except ValueError:
            return None
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=datetime.timezone.utc)
        return dt.timestamp()
    return None


def _epoch_value(raw):
    """Epoch seconds for a numeric or ISO-8601 value, else None (fail closed)."""
    return _created_epoch({"created_at": raw})


def classify(comment, current_head, validators, trusted_authors=None):
    """Return dict(kind, countable, reason, agent, head, verdict)."""
    trusted = TRUSTED_AUTHORS if trusted_authors is None else set(trusted_authors)
    body = str(comment.get("body") or "")
    first = _first_line(body)
    m = _KIND_RE.match(first)
    if not m:
        buried = re.search(r"(?m)^(HANDOFF|ACK|VERDICT)\b", body)
        if buried:
            return {"kind": buried.group(1).lower(), "countable": False,
                    "reason": "wrong_format", "id": comment.get("id")}
        return {"kind": None, "countable": False, "reason": "wrong_format"}
    kind = m.group(1).lower()
    out = {"kind": kind, "countable": False, "reason": None, "agent": None,
           "head": None, "verdict": None, "id": comment.get("id")}
    if comment.get("target_type", "pull_request") != "pull_request":
        out["reason"] = "on_issue_not_pr"; return out
    author = comment.get("author") or (comment.get("user") or {}).get("login")
    if author not in trusted:
        out["reason"] = "untrusted_author"; return out
    if kind == "ack" and re.search(r"(?m)^VERDICT (PASS|FAIL)\b", body):
        out["reason"] = "verdict_embedded_in_ack"; return out
    if kind == "handoff":
        mm = HANDOFF_RE.match(first)
        if not mm:
            out["reason"] = "missing_exact_head_first_line"; return out
        out["head"] = mm.group(1)
        out["next_owners"] = mm.group(2).split(",")
        if len(set(out["next_owners"])) != len(out["next_owners"]):
            out["reason"] = "wrong_format"; return out
    elif kind == "ack":
        mm = ACK_RE.match(first)
        if not mm:
            out["reason"] = ("missing_exact_head_first_line" if "head" in first
                             or "head=" in body else "wrong_format")
            return out
        try:
            declared = datetime.datetime.strptime(mm.group(2), "%Y-%m-%d %H:%M")
        except ValueError:
            out["reason"] = "wrong_format"; return out
        created = _created_epoch(comment)
        declared_epoch = declared.replace(
            tzinfo=datetime.timezone(datetime.timedelta(hours=4))).timestamp()
        if created is None or abs(declared_epoch - created) > ACK_CLOCK_TOLERANCE_SEC:
            out["reason"] = "wrong_format"; return out
        out["agent"], out["head"] = mm.group(1), mm.group(3)
    else:
        mm = VERDICT_RE.match(first)
        if not mm:
            out["reason"] = ("missing_exact_head_first_line" if "head" in first
                             or "head=" in body else "wrong_format")
            return out
        out["verdict"], out["agent"], out["head"] = mm.group(1), mm.group(2), mm.group(3)
    if out["head"] != current_head:
        out["reason"] = "stale_head"; return out
    known = set(validators or ())
    if not known:
        out["reason"] = "unknown_validator"; return out
    if kind == "handoff":
        if any(_is_retired(o) or o not in known for o in out["next_owners"]):
            out["reason"] = "unknown_validator"; return out
    elif _is_retired(out["agent"]) or out["agent"] not in known:
        out["reason"] = "unknown_validator"; return out
    out["countable"] = True
    return out


def _clamp_active(active_validation):
    """Fail closed: unknown/garbage active counts clamp to cap (0 slots).

    None, bool, NaN/inf and non-numeric input are unknown, never 0.
    Negative counts clamp to 0; they never widen cap 3.
    """
    if active_validation is None or isinstance(active_validation, bool):
        return VALIDATION_CAP
    try:
        value = int(active_validation)
    except (TypeError, ValueError, OverflowError):
        return VALIDATION_CAP
    return max(0, value)


def _escalation(age_min):
    if age_min >= 60: return "escalate_coordinator_architect"
    if age_min >= 30: return "escalate_coordinator"
    return "respawn"


def evaluate(pr, current_head, validators, comments, now, leases=None,
             heartbeats=None, active_validation=0, prior_respawn_keys=(),
             trusted_authors=None):
    """Handover state + respawn plan for one PR at its exact current head."""
    leases, heartbeats = leases or {}, heartbeats or {}
    comments = [c for c in (comments or []) if isinstance(c, dict)]
    prior = set(prior_respawn_keys or ())
    now = _epoch_value(now)
    if now is None:
        now = 0.0
    # Normalize every created_at (epoch or ISO-8601 from the org CLI)
    # through _created_epoch; unparseable timestamps fail closed and
    # never count toward handoff/ack/verdict/respawn ages.
    epochs = {id(c): _created_epoch(c) for c in comments}
    def _id_key(c):
        v = c.get("id")
        ok = isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)
        return (0, float(v), "") if ok else (1, 0.0, str(v))
    ordered = sorted(comments, key=lambda c: (epochs[id(c)] is None,
                                              epochs[id(c)] or 0.0, _id_key(c)))
    classified = []
    for c in ordered:
        k = classify(c, current_head, validators, trusted_authors)
        if k["countable"] and epochs[id(c)] is None:
            k = {**k, "countable": False, "reason": "wrong_format"}
        classified.append((c, k))
    uncountable = [{"id": k["id"], "kind": k["kind"], "reason": k["reason"]}
                   for _, k in classified if k["kind"] and not k["countable"]]
    handoffs = [(c, k) for c, k in classified if k["kind"] == "handoff" and k["countable"]]
    handoff_at = epochs[id(handoffs[-1][0])] if handoffs else None
    vals = {}
    for agent in validators:
        acks = [c for c, k in classified if k["countable"] and k["kind"] == "ack"
                and k["agent"] == agent and (handoff_at is None or epochs[id(c)] >= handoff_at)]
        verdicts = [(c, k) for c, k in classified if k["countable"] and k["kind"] == "verdict"
                    and k["agent"] == agent and (handoff_at is None or epochs[id(c)] >= handoff_at)]
        ack_at = epochs[id(acks[0])] if acks else None
        verdict_at = epochs[id(verdicts[-1][0])] if verdicts else None
        verdict = verdicts[-1][1]["verdict"] if verdicts else None
        state = ("verdict_pass" if verdict == "PASS" else
                 "verdict_fail" if verdict == "FAIL" else
                 "acked" if ack_at is not None else "unacknowledged")
        hb = _epoch_value(heartbeats.get(agent))
        vals[agent] = {
            "state": state, "ack_at": ack_at, "verdict_at": verdict_at,
            "ack_mins": None if ack_at is None or handoff_at is None else round((ack_at - handoff_at) / 60, 1),
            "verdict_mins": None if verdict_at is None or handoff_at is None else round((verdict_at - handoff_at) / 60, 1),
            "heartbeat_mins": None if hb is None or ack_at is None else round((hb - ack_at) / 60, 1),
        }
    protected = [a for a, v in vals.items() if v["state"] in ("unacknowledged", "acked")]
    candidates = []
    for agent, v in vals.items():
        if v["state"] == "unacknowledged" and handoff_at is not None and now - handoff_at >= ACK_DUE_MIN * 60:
            candidates.append((agent, "unacknowledged_handover", handoff_at))
        elif v["state"] == "acked":
            lease = leases.get(agent) or {}
            dropped_at = _epoch_value(lease.get("dropped_at"))
            lease_until = _epoch_value(lease.get("lease_until"))
            if lease.get("dropped_lease"):
                candidates.append((agent, "dropped_lease",
                                   dropped_at if dropped_at is not None else v["ack_at"]))
            elif lease_until is not None and lease_until <= now:
                candidates.append((agent, "stale_lease", lease_until))
    respawn, suppressed, queued = [], [], []
    slots = max(0, VALIDATION_CAP - _clamp_active(active_validation))
    for agent, reason, since in candidates:
        age_min = max(0.0, (now - since) / 60) if since is not None else 0.0
        esc = _escalation(age_min)
        key = f"pr{pr}:{agent}:{current_head}:{esc}"
        entry = {"agent": agent, "reason": reason, "age_mins": round(age_min, 1),
                 "escalation": esc, "dedupe_key": key}
        if key in prior:
            suppressed.append(entry)
        elif len(respawn) < slots:
            respawn.append(entry)
        else:
            queued.append(entry)
    return {
        "pr": pr, "head": current_head, "handoff_at": handoff_at,
        "validators": vals, "uncountable": uncountable,
        "protected_from_reassignment": protected,
        "all_verdict_pass": handoff_at is not None and bool(vals) and all(v["state"] == "verdict_pass" for v in vals.values()),
        "respawn": respawn, "respawn_suppressed_dedupe": suppressed,
        "respawn_queued_cap": queued,
        "active_validation": _clamp_active(active_validation), "validation_cap": VALIDATION_CAP,
    }


QUEUE_PRIORITY_PRS = (318, 336, 332, 325)  # Sohail 2026-12-19 pull order
_AGENT_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
_HEAD_FULL_RE = re.compile(r"^[0-9a-f]{40}$")
_ACK_TIME_RE = re.compile(r"^\d{4}-\d{2}-\d{2} \d{2}:\d{2} Asia/Dubai$")


def _check_head(head):
    if not isinstance(head, str) or not _HEAD_FULL_RE.match(head):
        raise ValueError(f"head must be exact full 40-hex sha, got {head!r}")
    return head


def _check_agent(agent):
    if not isinstance(agent, str) or not _AGENT_RE.match(agent):
        raise ValueError(f"agent slug invalid: {agent!r}")
    if _is_retired(agent):
        raise ValueError(f"agent {agent} is retired/removed; never assign")
    return agent


def _check_evidence(evidence):
    if evidence is None:
        return None
    text = str(evidence)
    if "\r" in text or "\n" in text:
        raise ValueError("evidence must be a single line (no CR/LF)")
    return text


def generate_handoff(head, next_owners, issue=None, evidence=None):
    """Countable HANDOFF body; first line is the exact classify() template."""
    _check_head(head)
    if isinstance(next_owners, (str, bytes)):
        raise ValueError("next_owners must be a sequence of agent slugs, not a string")
    owners = list(next_owners or [])
    if not owners:
        raise ValueError("next_owners must name at least one validator")
    if len(set(owners)) != len(owners):
        raise ValueError(f"next_owners duplicated: {owners}")
    for owner in owners:
        _check_agent(owner)
    lines = [f"HANDOFF head={head} next owners {','.join(owners)} in parallel. "
             f"ACK due +{ACK_DUE_MIN}m verdict due +{VERDICT_DUE_MIN}m"]
    if issue is not None:
        if not isinstance(issue, int) or isinstance(issue, bool):
            raise ValueError(f"issue must be an int, got {issue!r}")
        lines.append(f"Issue #{issue}.")
    evidence = _check_evidence(evidence)
    if evidence:
        lines.append(f"Evidence: {evidence}")
    lines.append("Merge only on countable VERDICT PASS from every next owner "
                 "at exact head + required checks green. Live parked, dry-run ON.")
    return "\n".join(lines)


def generate_ack(agent, head, at_dubai):
    """Countable ACK first line: ACK <agent> <time Asia/Dubai> lease-30m head=<40hex>."""
    _check_agent(agent); _check_head(head)
    if not isinstance(at_dubai, str) or not _ACK_TIME_RE.match(at_dubai):
        raise ValueError(f"at_dubai must be 'YYYY-MM-DD HH:MM Asia/Dubai', got {at_dubai!r}")
    try:
        datetime.datetime.strptime(at_dubai, "%Y-%m-%d %H:%M Asia/Dubai")
    except ValueError:
        raise ValueError(f"at_dubai is not a real calendar time: {at_dubai!r}")
    return f"ACK {agent} {at_dubai} lease-30m head={head}"


def generate_verdict(agent, head, verdict, evidence=None):
    """Countable VERDICT body; verdict is PASS or FAIL only, exact head."""
    _check_agent(agent); _check_head(head)
    if verdict not in ("PASS", "FAIL"):
        raise ValueError(f"verdict must be PASS or FAIL, got {verdict!r}")
    lines = [f"VERDICT {verdict} {agent} head={head}"]
    evidence = _check_evidence(evidence)
    if evidence:
        lines.append(f"Evidence: {evidence}")
    return "\n".join(lines)


def order_validation_queue(items, active_validation=0,
                           priority_prs=QUEUE_PRIORITY_PRS):
    """Deterministic validation pull order under cap 3.

    Explicit priority PRs first in the given order (318, 336, 332, 325),
    then oldest handover first, PR number as tie-break. Duplicate PR
    entries collapse to the earliest handover. Returns ordered/active/
    queued_cap; active never exceeds VALIDATION_CAP - active_validation.
    """
    def _handoff_key(item):  # malformed/NaN/inf handoff_at sorts last
        epoch = _epoch_value(item.get("handoff_at"))
        return (1, 0.0) if epoch is None else (0, epoch)
    rank = {int(pr): i for i, pr in enumerate(priority_prs or ())}
    by_pr = {}
    for item in items or []:
        pr = int(item["pr"])
        prev = by_pr.get(pr)
        if prev is None or _handoff_key(item) < _handoff_key(prev):
            by_pr[pr] = item
    ordered = sorted(by_pr.values(),
                     key=lambda x: (rank.get(int(x["pr"]), len(rank)),
                                    _handoff_key(x), int(x["pr"])))
    slots = max(0, VALIDATION_CAP - _clamp_active(active_validation))
    return {"ordered": ordered, "active": ordered[:slots],
            "queued_cap": ordered[slots:], "validation_cap": VALIDATION_CAP,
            "active_validation": _clamp_active(active_validation)}


def _mark(ok):
    return "PASS" if ok else "FAIL"


def proof_table(rows):
    """Smooth-handover proof: ack<=15m, heartbeat<=30m, verdict<=60m,
    validation cap<=3, respawn planned/escalated for dropped or unacked."""
    lines = ["| PR | ack<=15m | heartbeat<=30m | verdict<=60m | validation cap<=3 | respawn |",
             "|---|---|---|---|---|---|"]
    for r in rows:
        vals = list(r["validators"].values())
        ack = all(v["ack_mins"] is not None and v["ack_mins"] <= ACK_DUE_MIN for v in vals)
        hb = all(v["heartbeat_mins"] is not None and v["heartbeat_mins"] <= HEARTBEAT_DUE_MIN for v in vals)
        ver = all(v["verdict_mins"] is not None and v["verdict_mins"] <= VERDICT_DUE_MIN
                  and v["state"] == "verdict_pass" for v in vals)
        cap = int(r.get("active_validation") or 0) <= VALIDATION_CAP
        needs = [v for v in vals if v["state"] in ("unacknowledged", "acked")]
        resp = (not needs) or bool(r.get("respawn") or r.get("respawn_queued_cap")
                                   or r.get("respawn_suppressed_dedupe"))
        lines.append(f"| #{r['pr']} | {_mark(ack)} | {_mark(hb)} | {_mark(ver)} | "
                     f"{_mark(cap)} | {_mark(resp)} |")
    return "\n".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--fixture", help="JSON file: {pr,head,validators,comments,now,...}")
    ap.add_argument("--generate-handoff", action="store_true",
                    help="print countable HANDOFF body (needs --head --owners)")
    ap.add_argument("--head"); ap.add_argument("--owners", default="")
    ap.add_argument("--issue", type=int); ap.add_argument("--evidence")
    a = ap.parse_args(argv)
    if a.generate_handoff:
        print(generate_handoff(a.head, [o.strip() for o in a.owners.split(",") if o.strip()],
                               issue=a.issue, evidence=a.evidence))
        return 0
    data = json.load(open(a.fixture)) if a.fixture else json.load(sys.stdin)
    out = evaluate(data["pr"], data["head"], data["validators"], data["comments"],
                   data["now"], leases=data.get("leases"), heartbeats=data.get("heartbeats"),
                   active_validation=data.get("active_validation", 0),
                   prior_respawn_keys=data.get("prior_respawn_keys", ()))
    out["proof_table"] = proof_table([out])
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
