"""US-002 / US-C02 (ALP-43): honest unlimited/FUP/hard-stop plan terms.

AC1 fixed-data: hard-stop copy, no unlimited/FUP/throttle wording.
AC2 daily/FUP: daily allowance + fair-use speed shown before checkout
    (plan card is pre-checkout). Bare "Unlimited" is never honest:
    without a stated FUP speed the card must say so, and unknown data
    terms must not be invented.
"""
import pathlib, re

root = pathlib.Path(__file__).resolve().parents[2]
helpers = (root / "wp-content/plugins/chilly-premium-ui/includes/helpers.php").read_text()
php_unit = (root / "tests/unit/test_helpers.php").read_text()

fails = []
def check(cond, msg):
    if not cond:
        fails.append(msg)

check("function cpui_plan_terms_notice(" in helpers, "cpui_plan_terms_notice() missing")

# Fixed-data branch: exact hard-stop copy, free of forbidden wording.
m = re.search(r"Hard stop when the data allowance or validity ends[^']*", helpers)
check(m is not None, "fixed-data hard-stop copy missing")
if m:
    for word in ("unlimited", "fup", "throttl", "fair-use", "fair use"):
        check(word not in m.group(0).lower(), f"fixed copy must not say {word!r}")

# Unlimited + FUP: fair-use speed (and daily allowance) interpolated, not bare.
check("fair-use speed cap" in helpers, "unlimited+FUP fair-use speed copy missing")
check("daily allowance" in helpers.lower(), "daily allowance copy missing")
# Unlimited without FUP speed: honest unknown, never bare "Unlimited".
check("fair-use speed not stated" in helpers, "unlimited-without-FUP honest-unknown copy missing")
# Unknown data terms: say so instead of inventing.
check("Data terms not stated" in helpers, "unknown-terms copy missing")

# Vertical slice wiring: plan card reads the FUP fact and renders the notice.
check("cpui_plan_terms_notice(" in helpers.split("function cpui_plan_card(")[-1],
      "cpui_plan_card does not render cpui_plan_terms_notice")
check("cpui-plan-terms" in helpers, "plan card terms element class missing")
check("'fup'" in helpers, "plan card does not look up an FUP attribute")

# PHP unit cases cover the four branches (run where PHP is available).
for case in ("10 GB", "Unlimited", "512 kbps", "Data terms not stated"):
    check(case in php_unit, f"php unit case {case!r} missing")

# Primary staging surfaces (ALP-58 QA): destination radio cards + Woo loop/single.
check("cpui_inject_plan_terms" in helpers, "destination-card terms injector missing")
check("add_filter( 'the_content'" in helpers, "the_content terms filter missing")
check("woocommerce_after_shop_loop_item_title" in helpers, "Woo loop terms hook missing")
check("woocommerce_single_product_summary" in helpers, "single-product terms hook missing")
check("data-plan-type" in helpers, "injector must read data-plan-type")

if fails:
    print("FAIL US-002 honest unlimited:", fails)
    raise SystemExit(1)
print("US-002 honest unlimited/FUP/hard-stop pass")
