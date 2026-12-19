#!/usr/bin/env python3
"""SPEC-062 PR merge gate: auto-merge blocked until QA/Security/Defect/Stage05
green AND trusted HANDOFF/ACK(heartbeat)/VERDICT PASS per validator for the
exact head sha. Fail closed on missing/failed/stale/untrusted. PR #309 merged
with Stage 05 failing because it was not a required check."""
import copy, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
import pr_merge_gate as g

HEAD = "a" * 40
def comment(body, at, login="sohail-adnan", assoc="OWNER"):
    return {"body": body, "created_at": at,
            "user": {"login": login}, "author_association": assoc}
def good():
    comments = [comment(f"HANDOFF head={HEAD} next owners qa-playwright, "
                        "pentest-security, defect-hunter. ACK due +15m, verdict +60m.",
                        "2026-12-19T05:00:00Z")]
    for i, v in enumerate(g.VALIDATORS):
        comments.append(comment(f"ACK {v} 2026-12-19 lease-30m head={HEAD}",
                                f"2026-12-19T05:0{i+1}:00Z"))
        comments.append(comment(f"VERDICT PASS {v} head={HEAD} evidence run 1",
                                f"2026-12-19T05:1{i}:00Z"))
    checks = [{"name": n, "status": "completed", "conclusion": "success",
               "head_sha": HEAD, "completed_at": "2026-12-19T05:20:00Z", "id": 100 + i}
              for i, n in enumerate(g.REQUIRED_CHECKS)]
    pr = {"number": 999, "state": "open", "draft": False, "mergeable": True,
          "head": {"sha": HEAD, "ref": "agent/coordinator/cycle-x",
                   "repo": {"full_name": "alphaminds-ai/chilly-red-test"}},
          "base": {"ref": "main"}, "labels": []}
    return pr, comments, checks

def reasons(pr, c, k):
    r = g.evaluate(pr, c, k)
    return r["ok"], " | ".join(r["blocked"])

pr, c, k = good()
ok, why = reasons(pr, c, k)
assert ok, f"complete evidence must pass: {why}"

# Missing Stage 05 (the PR #309 escape) blocks even if everything else green.
pr, c, k = good(); k = [x for x in k if "Stage 05" not in x["name"]]
ok, why = reasons(pr, c, k); assert not ok and "Stage 05" in why, why
# Failed / pending / skipped required checks block.
for concl, status in [("failure", "completed"), (None, "in_progress"),
                      ("skipped", "completed"), ("cancelled", "completed")]:
    pr, c, k = good(); k[0].update(conclusion=concl, status=status)
    ok, why = reasons(pr, c, k); assert not ok, (concl, status)
# Latest check-run wins: old failure superseded by newer success passes,
# and a newer failure after a success blocks (no stale green).
pr, c, k = good()
old = dict(k[0], conclusion="failure", completed_at="2026-12-19T04:00:00Z", id=90)
ok, why = reasons(pr, c, k + [old]); assert ok, why
new = dict(k[0], conclusion="failure", completed_at="2026-12-19T06:00:00Z", id=901)
ok, why = reasons(pr, c, k + [new]); assert not ok, why
# Check for a different head sha is stale and does not count.
pr, c, k = good(); k[0]["head_sha"] = "b" * 40
ok, why = reasons(pr, c, k); assert not ok, why

# Missing HANDOFF / ACK / verdict each block; one validator never masks others.
pr, c, k = good(); ok, why = reasons(pr, c[1:], k); assert not ok and "HANDOFF" in why, why
pr, c, k = good()
c = [x for x in c if not x["body"].startswith("ACK defect-hunter")]
ok, why = reasons(pr, c, k); assert not ok and "defect-hunter" in why, why
pr, c, k = good()
c = [x for x in c if not x["body"].startswith("VERDICT PASS pentest-security")]
ok, why = reasons(pr, c, k); assert not ok and "pentest-security" in why, why
# ACK without heartbeat lease does not count.
pr, c, k = good()
for x in c:
    if x["body"].startswith("ACK qa-playwright"):
        x["body"] = x["body"].replace("lease-30m", "no-lease")
ok, why = reasons(pr, c, k); assert not ok and "qa-playwright" in why, why
# Latest verdict FAIL blocks; verdict before HANDOFF / for stale head blocks.
pr, c, k = good()
c.append(comment(f"VERDICT FAIL defect-hunter head={HEAD} defect found",
                 "2026-12-19T05:30:00Z"))
ok, why = reasons(pr, c, k); assert not ok and "FAIL" in why, why
pr, c, k = good()
for x in c:
    if x["body"].startswith("VERDICT PASS qa-playwright"):
        x["body"] = x["body"].replace(HEAD, "b" * 40)
ok, why = reasons(pr, c, k); assert not ok, why
pr, c, k = good()
for x in c:
    if x["body"].startswith("HANDOFF"):
        x["body"] = x["body"].replace(HEAD, "b" * 40)
ok, why = reasons(pr, c, k); assert not ok, why
# Untrusted author cannot forge HANDOFF/ACK/VERDICT (public repo).
pr, c, k = good()
for x in c:
    x["user"] = {"login": "outsider"}; x["author_association"] = "NONE"
ok, why = reasons(pr, c, k); assert not ok, why
# Missing author data fails closed.
pr, c, k = good()
for x in c:
    x.pop("user"); x.pop("author_association")
ok, why = reasons(pr, c, k); assert not ok, why
# Short head prefix (>=7) in markers is accepted, wrong prefix is not.
pr, c, k = good()
for x in c:
    x["body"] = x["body"].replace(HEAD, HEAD[:12])
ok, why = reasons(pr, c, k); assert ok, why
# Labelled extra validator (ui-ux-design) must also ACK + PASS.
pr, c, k = good(); pr["labels"] = [{"name": "next-owner:ui-ux-design"}]
ok, why = reasons(pr, c, k); assert not ok and "ui-ux-design" in why, why
# Draft / conflicted / closed PRs never pass.
for mutate in [lambda p: p.update(draft=True),
               lambda p: p.update(mergeable=False),
               lambda p: p.update(state="closed")]:
    pr, c, k = good(); mutate(pr)
    ok, why = reasons(pr, c, k); assert not ok, why

# Marker head/lease binding is first-line only (defect-hunter FAIL PR #316):
# a stale-head marker line plus a quoted current head in the body must NOT
# count, for VERDICT, ACK (incl. lease-30m) and HANDOFF alike.
STALE = "b" * 40
pr, c, k = good()
for x in c:
    if x["body"].startswith("VERDICT PASS defect-hunter"):
        x["body"] = (f"VERDICT PASS defect-hunter head={STALE}\n"
                     f"quoting HANDOFF head={HEAD}")
ok, why = reasons(pr, c, k)
assert not ok and "defect-hunter" in why, f"stale verdict + quoted head counted: {why}"
pr, c, k = good()
for x in c:
    if x["body"].startswith("ACK pentest-security"):
        x["body"] = (f"ACK pentest-security 2026-12-19 head={STALE}\n"
                     f"lease-30m head={HEAD}")
ok, why = reasons(pr, c, k)
assert not ok and "pentest-security" in why, f"stale ACK + body lease/head counted: {why}"
pr, c, k = good()
for x in c:
    if x["body"].startswith("HANDOFF"):
        x["body"] = f"HANDOFF head={STALE} next owners\nquoted head={HEAD}"
ok, why = reasons(pr, c, k)
assert not ok and "HANDOFF" in why, f"stale HANDOFF + quoted head counted: {why}"
# Queued rerun (newest id, null timestamps) blocks the older green run;
# newest check-run id wins over completed_at ordering.
pr, c, k = good()
queued = dict(k[0], status="queued", conclusion=None, started_at=None,
              completed_at=None, id=902)
ok, why = reasons(pr, c, k + [queued])
assert not ok and "QA gate" in why, f"queued rerun masked by old green: {why}"
pr, c, k = good()
rerun_green = dict(k[0], completed_at="2026-12-19T04:30:00Z", id=903)
old_fail = dict(k[0], conclusion="failure",
                completed_at="2026-12-19T06:30:00Z", id=95)
ok, why = reasons(pr, c, k + [old_fail, rerun_green])
assert ok, f"newest check-run id must win over timestamps: {why}"
# Evaluated head is exposed for pinning auto-merge to the exact sha.
pr, c, k = good()
assert g.evaluate(pr, c, k).get("head_sha") == HEAD, "evaluate must return head_sha"

# Wiring: gate script, spec, doc, auto-merge workflow, CI aggregator, run.py.
auto = (ROOT / ".github/workflows/auto-merge.yml").read_text()
assert "pr_merge_gate.py" in auto and "Stage 05 merge gate" in auto
assert "issue_comment" in auto and "workflow_run" in auto, \
    "gate must re-evaluate when verdicts/checks land, not only at PR open"
assert "agent/coordinator/cycle-" not in auto.split("if:")[1].split("\n")[0] \
    or "agent/" in auto, "gate must not be cycle-branch-only (PR #309 class)"
# No PR-head code with write token: checkout of main/default ref only.
assert "pull_request.head.sha" not in auto and "head.ref" not in auto.split("checkout")[1].split("pr_merge_gate")[0]
# Revocation (defect-hunter FAIL on PR #316): enabling is not enough. If the
# gate later BLOCKs a resolved same-repo agent/* PR (later VERDICT FAIL, new
# push/stale head, added next-owner label, draft, conflict), any auto-merge
# enabled by an earlier PASS must be disabled, or GitHub can still merge on
# required checks alone (the PR #309 class). The resolved_agent output may be
# set only after the agent/* and same-repo checks, so fork/non-agent PRs are
# never touched, and the disable step must run on every BLOCKED outcome.
assert "converted_to_draft" in auto, \
    "converting to draft must re-evaluate the gate and revoke auto-merge"
assert 'echo "resolved_agent=false" >> "$GITHUB_OUTPUT"' in auto
agent_case = auto.index("case \"$HEAD_REF\" in agent/*)")
same_repo = auto.index('if [ "$HEAD_REPO" != "$GH_REPO" ]')
resolved = auto.index('echo "resolved_agent=true" >> "$GITHUB_OUTPUT"')
assert agent_case < same_repo < resolved, \
    "resolved_agent=true only after agent/* + same-repo resolution"
disable = auto.split("- name: Disable auto-merge (gate BLOCKED, revoke)")[1] \
    if "- name: Disable auto-merge (gate BLOCKED, revoke)" in auto else ""
assert disable, "blocked branch must have a disable-auto-merge revocation step"
disable = disable.split("- name:")[0]
assert "steps.gate.outputs.resolved_agent == 'true'" in disable
assert "steps.gate.outputs.pass != 'true'" in disable
assert "--disable-auto" in disable, \
    "BLOCKED must disable already-enabled auto-merge, not only echo BLOCKED"
assert ".auto_merge" in disable, \
    "revocation checks whether auto-merge is enabled before disabling (idempotent)"
assert 'gh pr merge "$PR_NUMBER" --disable-auto --repo "$GH_REPO"' in disable
# Enable step stays PASS-only; revocation never enables anything.
enable = auto.split("- name: Enable auto-merge (gate passed)")[1]
assert "steps.gate.outputs.pass == 'true'" in enable.split("run:")[0]
assert "--disable-auto" not in enable
ci = (ROOT / ".github/workflows/ci.yml").read_text()
assert "name: Stage 05 merge gate" in ci
for need in ("qa", "full-suite", "stage6-defect", "stage6-security"):
    assert need in ci.split("stage05-merge-gate:")[1].split("steps:")[0], need
assert "test_pr_merge_gate.py" in (ROOT / "tests/run.py").read_text()
assert (ROOT / "specs/062-pr-merge-gate.md").exists()
doc = (ROOT / "docs/PR-MERGE-GATE.md").read_text()
for token in ("HANDOFF", "ACK", "lease-30m", "VERDICT PASS", "head=",
              "Stage 05 merge gate", "ruleset"):
    assert token in doc, token
# Edited/deleted verdicts revoke (AC7): issue_comment must fire on
# edited/deleted too, and the job condition must not depend on the comment
# body for those actions (a PASS edited to prose, or deleted, has no
# countable marker left to match).
assert "types: [created, edited, deleted]" in auto, \
    "issue_comment edited/deleted must re-evaluate and revoke auto-merge"
job_if = auto.split("jobs:")[1].split("runs-on:")[0]
assert "github.event.action != 'created'" in job_if, \
    "edited/deleted issue_comment must run regardless of comment body"
# Single per-PR concurrency across events (no head_branch key splitting
# workflow_run enable from issue_comment revoke), evaluated-head output,
# recheck immediately before enabling, and --match-head-commit pinning
# fail-closed (pentest-security + defect-hunter FAILs on PR #316).
conc = auto.split("concurrency:")[1].split("jobs:")[0]
assert "github.event.workflow_run.pull_requests[0].number" in conc, conc
assert "head_branch" not in conc, f"concurrency must be per-PR only: {conc}"
assert "cancel-in-progress: false" in conc
assert "evaluated_head" in auto, "gate step must output the evaluated head sha"
enable = auto.split("- name: Enable auto-merge (gate passed)")[1]
assert "--match-head-commit" in enable, \
    "enable must pin auto-merge to the evaluated head sha"
assert "pr_merge_gate.py" in enable, \
    "enable step must re-run the gate immediately before enabling"
assert "EVALUATED_HEAD" in enable and "exit 1" in enable, \
    "head mismatch / pin rejection must fail closed, never enable unpinned"
assert 'gh pr merge "$PR_NUMBER" --auto --merge --repo "$GH_REPO" \\' not in enable
print("pr_merge_gate tests pass")
