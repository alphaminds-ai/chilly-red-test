"""ALP-97: 'Plan details' link must navigate to the product page.

QV 2026-12-18 04:05 FAIL 4/4 (390/1440 x light/dark): clicking
'Plan details' (/product/ae_3_15/) on the UAE destination page only
flipped plan selection; no navigation, no modal. Root cause: the
ALP-59 capture-phase plan-card handler preventDefault()+stopPropagation()s
every anchor inside .chilly-plan-card. Fix must exempt the plan-details
anchor (product href / 'Plan details' text) so it navigates, while card
taps still select the radio (ALP-50/59) and checkout fallback remains.
Validators: qa-playwright + pentest-security + defect-hunter.
"""
import pathlib
import re

root = pathlib.Path(__file__).resolve().parents[2]
main_js = (root / "wp-content/themes/chilly-premium/assets/js/main.js").read_text()
run_py = (root / "tests/run.py").read_text()
fails = []

# Defect: unconditional anchor interception in the capture handler.
if re.search(r"if\s*\(\s*event\.target\.closest\('a'\)\s*\)\s*\{\s*event\.preventDefault\(\)", main_js):
    fails.append("main.js still preventDefaults every card anchor (ALP-97)")

# Fix: plan-details anchor identified and exempted from interception.
if "ALP-97" not in main_js:
    fails.append("main.js has no ALP-97 plan-details exemption")
if not re.search(r"plan details", main_js, re.I):
    fails.append("main.js does not identify the Plan details link by text")
if "/product/" not in main_js:
    fails.append("main.js does not identify plan-details by /product/ href")
if not re.search(r"if\s*\(\s*link\s*&&\s*!isPlanDetails\s*\)\s*\{\s*event\.preventDefault\(\)", main_js):
    fails.append("preventDefault is not guarded by !isPlanDetails")

# No regression: selection + checkout fallback stay (ALP-50/59).
for needle in ("chilly-plan-card", "checked = true", "data-selected",
               "chilly-checkout", "chilly-checkout-product"):
    if needle not in main_js:
        fails.append(f"main.js lost plan select/checkout guard: {needle}")

if "test_alp97_plan_details_link" not in run_py:
    fails.append("test_alp97_plan_details_link not wired in tests/run.py")

if fails:
    print("FAIL ALP-97 plan-details:", fails)
    raise SystemExit(1)
print("ALP-97 plan-details link pass")
