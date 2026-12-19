#!/usr/bin/env python3
"""SPEC-062 deterministic PR merge gate (fail closed).

Auto-merge may be enabled only when, for the exact current head sha:
  * every required check's latest run is completed/success
    (QA gate, Security checks, Stage 6 defect slice, Stage 05 full suite);
  * a trusted HANDOFF naming head=<sha> exists;
  * every required validator (qa-playwright, pentest-security,
    defect-hunter, plus any next-owner:/agent:ui-ux-design slice) has a
    trusted ACK with heartbeat lease-30m after that HANDOFF; and
  * every required validator's latest trusted VERDICT for head=<sha>,
    after its ACK, is PASS (a later FAIL blocks).
Missing, failed, pending, skipped, stale-head or untrusted evidence blocks.
Public repo: markers count only from trusted authors (same allowlist as
scripts/factory_handover.py); missing author data fails closed.
PR #309 merged while Stage 05 was failing because that check was not
required and auto-merge relied on required checks alone.
No secret values are read or printed. Live parked, dry-run ON.

Usage:
  pr_merge_gate.py --repo owner/name --pr N   # fetch via GitHub API (GH_TOKEN)
  pr_merge_gate.py --input-json FILE          # {"pr":..,"comments":[..],"checks":[..]}
Exit 0 = gate passes, 1 = blocked (reasons printed), 2 = fetch/parse error.
"""
import argparse, json, os, re, sys, urllib.request, urllib.error

VALIDATORS = ["qa-playwright", "pentest-security", "defect-hunter"]
RETIRED = {"gemini"}
REQUIRED_CHECKS = [
    "QA gate (Playwright)",
    "Stage 05 full TDD suite (tests/run.py)",
    "Stage 6 defect slice",
    "Stage 6 security slice",
    # Security workflow (ZAP is schedule/manual-only and skipped on PRs).
    "Gitleaks secret scan",
    "Semgrep SAST",
    "Trivy filesystem and config scan",
    "zizmor workflow audit",
    "Syft SBOM",
]
TRUSTED_LOGINS = {"sohail-adnan", "github-actions[bot]"}
TRUSTED_ASSOCIATIONS = {"OWNER", "MEMBER", "COLLABORATOR"}


def trusted_comment(comment):
    if not isinstance(comment, dict):
        return False
    user = comment.get("user") if isinstance(comment.get("user"), dict) else {}
    author = comment.get("author")
    login = user.get("login")
    if not login and isinstance(author, dict):
        login = author.get("login")
    if not login and isinstance(author, str):
        login = author
    if not login:
        login = comment.get("author_login") or comment.get("login")
    if not login:
        return False  # fail closed: no author data, no trust
    if login in TRUSTED_LOGINS:
        return True
    association = (comment.get("author_association")
                   or comment.get("authorAssociation"))
    return association in TRUSTED_ASSOCIATIONS


def _first_line(body):
    for line in (body or "").splitlines():
        s = re.sub(r"<!--.*?-->", "", line).strip().strip("#* ").strip()
        if s:
            return s
    return ""


def _head_matches(first_line, head_sha):
    """head=<7-40 hex> on the marker FIRST LINE whose value is a prefix of
    the current head. Body-wide matching let a stale-head marker plus a
    quoted current head in the body count (defect-hunter FAIL, PR #316);
    callers pass _first_line(body) only, never the whole body."""
    for m in re.finditer(r"head=([0-9a-fA-F]{7,40})\b", first_line or ""):
        if head_sha.lower().startswith(m.group(1).lower()):
            return True
    return False


def required_validators(pr):
    required = list(VALIDATORS)
    labels = [l["name"] if isinstance(l, dict) else str(l)
              for l in pr.get("labels", [])]
    for label in labels:
        agent = None
        if label.startswith("next-owner:"):
            agent = label[len("next-owner:"):]
        elif label == "agent:ui-ux-design":
            agent = "ui-ux-design"
        if agent and agent not in RETIRED and agent not in required:
            required.append(agent)
    return required


def evaluate(pr, comments, checks):
    """Pure/deterministic. Returns {"ok": bool, "blocked": [reasons]}."""
    blocked = []
    head = pr.get("head") or {}
    head_sha = head.get("sha") or ""
    if pr.get("state") != "open":
        blocked.append(f"PR state is {pr.get('state')!r}, not open")
    if pr.get("draft"):
        blocked.append("PR is a draft")
    if pr.get("mergeable") is False:
        blocked.append("PR is not mergeable (conflicts)")
    if not head_sha:
        blocked.append("PR head sha missing")
        return {"ok": False, "blocked": blocked, "head_sha": head_sha}

    # Required checks: latest run per name for this exact head sha only.
    latest = {}
    for check in checks or []:
        if not isinstance(check, dict) or check.get("name") not in REQUIRED_CHECKS:
            continue
        if check.get("head_sha") and check["head_sha"] != head_sha:
            continue  # stale-head check never counts
        # Newest check-run id wins: a queued rerun has null timestamps and
        # must block the older green run, not lose to it on completed_at.
        key = (check.get("id") or 0,
               check.get("completed_at") or check.get("started_at") or "")
        name = check["name"]
        if name not in latest or key > latest[name][0]:
            latest[name] = (key, check)
    for name in REQUIRED_CHECKS:
        if name not in latest:
            blocked.append(f"required check missing for head {head_sha[:12]}: {name}")
            continue
        check = latest[name][1]
        if check.get("status") != "completed" or check.get("conclusion") != "success":
            blocked.append(
                f"required check not green: {name} "
                f"status={check.get('status')} conclusion={check.get('conclusion')}")

    # Trusted HANDOFF/ACK/VERDICT chain for this exact head.
    trusted = [c for c in (comments or []) if trusted_comment(c)]
    trusted.sort(key=lambda c: c.get("created_at") or "")
    handoffs = [c for c in trusted
                if re.match(r"HANDOFF\b", _first_line(c.get("body")))
                and _head_matches(_first_line(c.get("body")), head_sha)]
    if not handoffs:
        blocked.append(
            f"missing trusted HANDOFF with head={head_sha[:12]} "
            "(dispatcher must spawn validators; stale-head handoff does not count)")
        return {"ok": False, "blocked": blocked, "head_sha": head_sha}
    handoff_at = handoffs[-1].get("created_at") or ""

    for agent in required_validators(pr):
        acks = [c for c in trusted
                if re.match(rf"ACK\s+{re.escape(agent)}\b", _first_line(c.get("body")))
                and "lease-30m" in _first_line(c.get("body"))
                and _head_matches(_first_line(c.get("body")), head_sha)
                and (c.get("created_at") or "") >= handoff_at]
        if not acks:
            blocked.append(
                f"missing trusted ACK {agent} with heartbeat lease-30m "
                f"and head={head_sha[:12]} after HANDOFF")
            continue
        ack_at = acks[0].get("created_at") or ""
        verdicts = []
        for c in trusted:
            m = re.match(rf"VERDICT\s+(PASS|FAIL)\s+{re.escape(agent)}\b",
                         _first_line(c.get("body")))
            if (m and _head_matches(_first_line(c.get("body")), head_sha)
                    and (c.get("created_at") or "") >= ack_at):
                verdicts.append((c.get("created_at") or "", m.group(1)))
        if not verdicts:
            blocked.append(
                f"missing trusted VERDICT PASS {agent} with head={head_sha[:12]} after ACK")
        elif verdicts[-1][1] != "PASS":
            blocked.append(f"latest VERDICT for {agent} is FAIL for head {head_sha[:12]}")
    return {"ok": not blocked, "blocked": blocked, "head_sha": head_sha}


def _api(path, token):
    req = urllib.request.Request(
        "https://api.github.com" + path,
        headers={"Accept": "application/vnd.github+json",
                 "Authorization": f"Bearer {token}",
                 "X-GitHub-Api-Version": "2022-11-28"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read().decode())


def _api_paged(path, token):
    out, page = [], 1
    sep = "&" if "?" in path else "?"
    while True:
        batch = _api(f"{path}{sep}per_page=100&page={page}", token)
        if not isinstance(batch, list) or not batch:
            return out
        out.extend(batch)
        if len(batch) < 100:
            return out
        page += 1


def fetch(repo, pr_number, token):
    pr = _api(f"/repos/{repo}/pulls/{pr_number}", token)
    comments = _api_paged(f"/repos/{repo}/issues/{pr_number}/comments", token)
    head_sha = (pr.get("head") or {}).get("sha")
    checks = []
    page = 1
    while True:  # check-runs endpoint wraps results, paginate explicitly
        data = _api(f"/repos/{repo}/commits/{head_sha}/check-runs"
                    f"?per_page=100&page={page}", token)
        batch = data.get("check_runs", []) if isinstance(data, dict) else []
        checks.extend(batch)
        if len(batch) < 100:
            break
        page += 1
    return pr, comments, checks


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--repo", default=os.environ.get("GH_REPO", ""))
    ap.add_argument("--pr", type=int, default=0)
    ap.add_argument("--input-json", default="")
    args = ap.parse_args(argv)
    try:
        if args.input_json:
            data = json.loads(open(args.input_json).read())
            pr, comments, checks = data["pr"], data["comments"], data["checks"]
        else:
            token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
            if not (args.repo and args.pr and token):
                print("blocked: --repo, --pr and GH_TOKEN are required",
                      file=sys.stderr)
                return 2
            pr, comments, checks = fetch(args.repo, args.pr, token)
    except (OSError, ValueError, KeyError, urllib.error.URLError) as exc:
        # Logs-first, fail closed: a fetch/parse error never enables merge.
        print(f"blocked: gate evidence fetch failed: {type(exc).__name__}: {exc}",
              file=sys.stderr)
        return 2
    result = evaluate(pr, comments, checks)
    # Machine-readable evaluated head: the workflow pins auto-merge to
    # exactly this sha (--match-head-commit) and fails closed on mismatch.
    print(f"evaluated_head={result.get('head_sha') or ''}")
    head_sha = ((pr.get("head") or {}).get("sha") or "")[:12]
    if result["ok"]:
        print(f"Stage 05 merge gate PASS for PR #{pr.get('number')} head={head_sha}: "
              "QA/Security/Defect/Stage05 green and every validator "
              "HANDOFF/ACK/VERDICT PASS present.")
        return 0
    print(f"Stage 05 merge gate BLOCKED for PR #{pr.get('number')} head={head_sha}:")
    for reason in result["blocked"]:
        print(f"  - {reason}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
