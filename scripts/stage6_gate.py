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
    for name in ["Stage 6 security slice","Stage 6 defect slice"]:
        if name not in ci: fails.append(f"missing CI job {name}")
    owners=[s["owner"] for s in SLICES.values()]
    if len(set(owners))!=4: fails.append("slice owners not unique")
    out={"stage":6,"slices":SLICES,"selected":a.slice,"runner_lanes":["github-hosted-primary","claude-vm-playwright-cli","mini-pc-fallback"],"token_budget_stage6":30000,"token_measurement":"proxy-labelled-no-per-agent-metering","duplicate_fingerprint_example":fingerprint("item","page","control"),"live":"parked","dry_run":"on","fails":fails}
    print(json.dumps(out,indent=2)); return 1 if fails else 0
if __name__=="__main__": sys.exit(main())
