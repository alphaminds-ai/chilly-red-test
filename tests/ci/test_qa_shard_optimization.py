#!/usr/bin/env python3
"""Lane B QA optimization regression (qa-playwright).

Four-way QA shards (light/dark x mobile/desktop) with Playwright browser
cache, preserved required check names and full width/page coverage,
deepened Stage 6 slices, and the full tests/run.py suite wired into CI.
Coverage must not shrink: the union of shard widths equals the original
seven widths, the search journey still runs exactly once per CI run
(scheduled on the light-desktop shard for load balance, 390px viewport),
and an unknown QA_FORM_FACTOR fails closed instead of skipping cells.
ALP-8 (#91/#323): QA_FULL_MATRIX=1 reruns the full 98 cells (7 pages x
7 widths x light/dark) and the logged-in checkout cell runs in parallel;
pentest fix: QA credentials/storage state only ever go to the
test.blackbyte.net allowlist host, and PII-bearing/authenticated pages
are never screenshotted into artifacts (other shots mask form fields).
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
# ALP-8 full-98 rerun mode + lean per-PR default (destination detail kept).
check("qa-default-pages",
      "const pages=fullMatrix?FULL_MATRIX_PAGES:['/','/destinations/','/destination/united-arab-emirates/','/checkout/','/my-account/','/support/']" in qa)
check("qa-full-matrix-pages",
      "const FULL_MATRIX_PAGES=['/','/destinations/','/cart/','/checkout/','/my-account/','/support/','/my-esims/']" in qa)
_m98 = re.search(r"FULL_MATRIX_PAGES=\[([^\]]+)\]", qa)
_pages98 = re.findall(r"'([^']+)'", _m98.group(1)) if _m98 else []
check("qa-full-matrix-98-cells", len(_pages98) * 7 * 2 == 98)
check("qa-full-matrix-env", "QA_FULL_MATRIX" in qa and "fullMatrix?pages:" in qa)
# Logged-in checkout cell: env/secret creds actually used, fail-closed
# switch, never an order (dry-run ON).
check("logged-in-cell", "async function runLoggedInCheckout()" in qa
      and "logged-in-checkout" in qa)
check("logged-in-creds-used", "fill(user)" in qa and "fill(pass)" in qa
      and "QA_STORAGE_STATE" in qa and "QA_REQUIRE_LOGGED_IN" in qa)
check("logged-in-no-order", "place-order" not in qa and "place_order" not in qa)
# Pentest: credential host allowlist is exactly test.blackbyte.net, checked
# on the base and again after redirects before any credential is filled.
_allow = re.search(r"CREDENTIAL_HOST_ALLOWLIST=\[([^\]]*)\]", qa)
check("credential-host-allowlist-only",
      _allow is not None and re.findall(r"'([^']+)'", _allow.group(1)) == ["test.blackbyte.net"])
check("credential-host-checked", "credentialHostAllowed(base)" in qa
      and "credentialHostAllowed(page.url())" in qa
      and "refusing to send QA credentials/storage state" in qa)
# Pentest: PII/authenticated screenshots dropped, remaining shots masked;
# the only page.screenshot call lives inside screenshotPiiSafe.
check("screenshot-pii-drop-pages",
      "PII_SCREENSHOT_DROP_PAGES=['/checkout/','/my-account/','/my-esims/','/cart/']" in qa
      and "SCREENSHOT-DROPPED-PII" in qa)
check("screenshot-pii-mask", "mask:[page.locator('input,textarea,select')]" in qa)
check("screenshot-logged-in-dropped", "logged-in-checkout-390.png" not in qa)
check("screenshot-single-call-site", qa.count("page.screenshot(") == 1
      and "screenshotPiiSafe(page," in qa)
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
check("search-parallel", "runSearchJourney" in qa and "Promise.all([runCells(),runSearchJourney(),runLoggedInCheckout()])" in qa.replace(" ",""))
check("logged-in-parallel", "runLoggedInCheckout()" in qa.replace(" ",""))
print("FAIL", fails) if fails else print("qa_shard_optimization pass")
sys.exit(1 if fails else 0)
