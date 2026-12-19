#!/usr/bin/env python3
import argparse, hashlib, json, pathlib, sys
ROOT=pathlib.Path(__file__).resolve().parent.parent
SLICES={
 "functional":{"owner":"qa-playwright","evidence":"journeys/controls/console/network","budget_tokens":9000},
 "security":{"owner":"pentest-security","evidence":"owasp/security-workflow/headers","budget_tokens":7000},
 "defect":{"owner":"defect-hunter","evidence":"reproduction/fingerprint/verdict","budget_tokens":7000},
 "frontend":{"owner":"ui-ux-design","evidence":"visual/responsive/light-dark","budget_tokens":7000},
}
def fingerprint(item,page,control):
    return hashlib.sha256(f"{item}|{page}|{control}".encode()).hexdigest()[:16]
def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--slice",choices=sorted(SLICES)); a=ap.parse_args()
    fails=[]
    for p in ["specs/047-stage6-parallel-quality.md","docs/STAGE6-PARALLEL-QUALITY.md",".github/workflows/ci.yml"]:
        if not (ROOT/p).exists(): fails.append(f"missing {p}")
    ci=(ROOT/".github/workflows/ci.yml").read_text() if (ROOT/".github/workflows/ci.yml").exists() else ""
    if "needs: quality" in ci: fails.append("QA job serialised behind quality")
    # Lane B: all four Stage 6 slices are named parallel CI jobs, the QA
    # gate is four-way sharded behind the preserved aggregator name, the
    # Playwright browser cache is wired, and the full tests/run.py suite
    # runs as its own parallel job.
    for name in ["Stage 6 functional slice","Stage 6 security slice","Stage 6 defect slice","Stage 6 frontend slice","QA gate (Playwright)","Stage 05 full TDD suite (tests/run.py)"]:
        if f"name: {name}" not in ci: fails.append(f"missing CI job {name}")
    for combo in [("light","mobile"),("light","desktop"),("dark","mobile"),("dark","desktop")]:
        if f"scheme: {combo[0]}" not in ci or f"form: {combo[1]}" not in ci:
            fails.append(f"missing QA shard {combo[0]}-{combo[1]}")
    if "QA shard (${{ matrix.scheme }}-${{ matrix.form }})" not in ci: fails.append("QA shard naming missing")
    if "~/.cache/ms-playwright" not in ci or "actions/cache@" not in ci: fails.append("Playwright browser cache missing")
    if "python3 tests/run.py" not in ci: fails.append("full tests/run.py not wired into CI")
    for slice_name in SLICES:
        if f"stage6_gate.py --slice {slice_name}" not in ci: fails.append(f"slice {slice_name} not run in CI")
    owners=[s["owner"] for s in SLICES.values()]
    if len(set(owners))!=4: fails.append("slice owners not unique")
    out={"stage":6,"slices":SLICES,"selected":a.slice,"runner_lanes":["github-hosted-primary","claude-vm-playwright-cli","mini-pc-fallback"],"token_budget_stage6":30000,"token_measurement":"proxy-labelled-no-per-agent-metering","duplicate_fingerprint_example":fingerprint("item","page","control"),"live":"parked","dry_run":"on","fails":fails}
    print(json.dumps(out,indent=2)); return 1 if fails else 0
if __name__=="__main__": sys.exit(main())
