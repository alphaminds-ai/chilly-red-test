#!/usr/bin/env python3
"""Lane B QA optimization regression (qa-playwright).

Four-way QA shards (light/dark x mobile/desktop) with Playwright browser
cache, preserved required check names and full width/page coverage,
deepened Stage 6 slices, and the full tests/run.py suite wired into CI.
Coverage must not shrink: the union of shard widths equals the original
seven widths, the search journey still runs exactly once per CI run
(scheduled on the light-desktop shard for load balance, 390px viewport),
and an unknown QA_FORM_FACTOR fails closed instead of skipping cells.
"""
import pathlib, re, sys

root = pathlib.Path(__file__).resolve().parents[2]
ci = (root / ".github/workflows/ci.yml").read_text()
qa = (root / "scripts/qa_gate.mjs").read_text()
stage6 = (root / "scripts/stage6_gate.py").read_text()
fails = []

def check(name, ok):
    if not ok:
        fails.append(name)

# Four-way matrix: every scheme x form-factor combination exactly once.
for scheme in ("light", "dark"):
    for form in ("mobile", "desktop"):
        check(f"matrix-{scheme}-{form}",
              re.search(rf"scheme:\s*{scheme}\s*\n\s*form:\s*{form}", ci) is not None)
check("matrix-include", "include:" in ci.split("qa-shard:")[1].split("qa:")[0])
check("form-factor-env", "QA_FORM_FACTOR: ${{ matrix.form }}" in ci)
check("shard-name", "name: QA shard (${{ matrix.scheme }}-${{ matrix.form }})" in ci)
check("shard-artifact-per-combo", "qa-artifacts-${{ matrix.scheme }}-${{ matrix.form }}" in ci)
check("shards-parallel", "fail-fast: false" in ci)

# Required/aggregator check names preserved verbatim.
for name in ("PHP lint, secret scan, TDD, OWASP and asset build",
             "QA gate (Playwright)",
             "Stage 6 security slice",
             "Stage 6 defect slice",
             "Stage 01-03 requirements design planning gate"):
    check(f"required-name:{name}", f"name: {name}" in ci)
check("aggregator-needs-shards",
      re.search(r"\n  qa:\n(?:.*\n)*?\s+needs: qa-shard", ci) is not None)
check("qa-not-serialised", "needs: quality" not in ci)

# Playwright cache: pinned version, browser cache keyed by that version,
# download+apt deps only on cache miss (launch probe guards cache hits).
m = re.search(r"playwright@(\d+\.\d+\.\d+)", ci)
check("playwright-pinned", m is not None)
if m:
    check("cache-key-has-version", f"playwright-${{{{ runner.os }}}}-{m.group(1)}" in ci)
check("browser-cache-path", "~/.cache/ms-playwright" in ci and "actions/cache@" in ci)
check("install-on-cache-miss", "steps.playwright-cache.outputs.cache-hit != 'true'" in ci)
check("no-unpinned-install", "npm install --no-save playwright\n" not in ci)

# qa_gate form-factor split: union of widths unchanged, fail-closed.
check("qa-mobile-widths", "mobile:[320,360,390,412]" in qa.replace(" ", ""))
check("qa-desktop-widths", "desktop:[768,1024,1440]" in qa.replace(" ", ""))
check("qa-form-factor-env", "QA_FORM_FACTOR" in qa)
check("qa-form-factor-fail-closed", "QA_FORM_FACTOR invalid" in qa)
check("qa-pages-unchanged",
      "const pages=['/','/destinations/','/destination/united-arab-emirates/','/checkout/','/my-account/','/support/']" in qa)
# Search journey exactly once: light scheme and not the mobile shard
# (light-desktop carries it; viewport stays 390px inside the journey).
check("search-journey-once", "formFactor!=='mobile'" in qa.replace(" ", ""))
check("search-viewport-390", "viewport:{width:390,height:844}" in qa.replace(" ", ""))

# Stage 6 deepening: all four slices are real parallel CI jobs with
# distinct names/owners, and stage6_gate validates the wiring.
for slice_name in ("functional", "security", "defect", "frontend"):
    check(f"stage6-job-{slice_name}", f"name: Stage 6 {slice_name} slice" in ci)
    check(f"stage6-run-{slice_name}", f"stage6_gate.py --slice {slice_name}" in ci)
check("stage6-gate-validates-shards", "QA shard" in stage6 and "tests/run.py" in stage6)

# Full test suite wired as its own parallel job (not serialised).
check("full-suite-job", "name: Stage 05 full TDD suite (tests/run.py)" in ci)
check("full-suite-runs", "python3 tests/run.py" in ci and "full-suite-report" in ci)
check("optimization-test-wired", "tests/ci/test_qa_shard_optimization.py" in ci)


# Cell-level parallelism inside each shard (same cells/assertions, pool of 2):
# sequential cells made warm CI wall 106-114s despite cache hits (gate step
# 40-68s); two isolated contexts per shard cut wall without dropping coverage.
check("cell-pool-2", "QA_CELL_CONCURRENCY" in qa and "Math.min(2" in qa)
check("cell-pool-runner", "async function runCell(scheme,w,p)" in qa)
check("cell-list-built", "const cells=[]" in qa and "cells.push([scheme,w,p])" in qa)
check("cell-pool-awaited", "await Promise.all" in qa and "runCell(...cells" in qa)

check("cell-heavy-first", "cells.sort" in qa)
check("search-parallel", "runSearchJourney" in qa and "Promise.all([runCells(),runSearchJourney()])" in qa.replace(" ",""))
print("FAIL", fails) if fails else print("qa_shard_optimization pass")
sys.exit(1 if fails else 0)
