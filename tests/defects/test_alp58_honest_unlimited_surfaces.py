"""ALP-58 / US-002 honest unlimited/FUP disclosure (restored + extended).

Restored: this file was wired in tests/run.py but missing on main.
Extended slice 2026-12-18: (1) a fixed allowance with a stated reduced
speed must disclose the throttle, not claim a plain hard stop;
(2) TEST fixture cards must not render the terms notice twice
(shortcode + the_content injector); (3) classifier/FUP-context guards
and every purchase-surface hook stay wired. Terms derive from product
data (attributes/name/data-* facts), never hardcoded per product.
"""
import pathlib

root = pathlib.Path(__file__).resolve().parents[2]
helpers = (root / "wp-content/plugins/chilly-premium-ui/includes/helpers.php").read_text()
php_unit = (root / "tests/unit/test_helpers.php").read_text()
run_py = (root / "tests/run.py").read_text()

fails = []
def check(cond, msg):
    if not cond:
        fails.append(msg)

check("test_alp58_honest_unlimited_surfaces.py" in run_py, "test not wired in tests/run.py")

# Classification core + honest unknown.
for fn in ("cpui_plan_classify", "cpui_plan_terms_for_product", "cpui_plan_terms_notice"):
    check(f"function {fn}(" in helpers, f"{fn}() missing")
for token in ("unlimited validity", "not unlimited", "/day"):
    check(token in helpers.lower(), f"classifier guard {token!r} missing")
check("Data terms not stated" in helpers, "unknown copy missing")
check("fair-use speed not stated" in helpers, "unlimited-without-FUP honest unknown missing")
check("daily allowance not stated" in helpers, "no-invented-daily copy missing")
for token in ("throttl", "fair-use", "reduced"):
    check(token in helpers.lower(), f"FUP context token {token!r} missing")

# Fixed + stated reduced speed: disclose throttle, not plain hard stop.
for_class = helpers.split("function cpui_plan_terms_for_class(")[-1].split("\nfunction ")[0]
check("then reduced speed" in for_class, "fixed+throttle disclosure missing")
fixed_branch = for_class.split("'fixed' === $class")[-1].split("Unlimited with")[0]
check("$fup_speed_label" in fixed_branch, "fixed branch ignores stated FUP speed")

# No duplicate terms: shortcode cards pre-marked so injector skips them.
shortcode = helpers.split("function cpui_test_plan_terms_shortcode(")[-1].split("\nfunction ")[0]
check('data-cpui-terms="1"' in shortcode, "TEST cards not marked data-cpui-terms (duplicate render)")
check("TEST Fixed then throttled" in shortcode, "fixed+throttle TEST card missing")

# Every purchase surface wired from the plugin.
for hook in ("woocommerce_after_shop_loop_item_title",
             "woocommerce_single_product_summary",
             "woocommerce_cart_item_name",
             "woocommerce_review_order_before_payment",
             "woocommerce_store_api_cart_item_data",
             "render_block"):
    check(hook in helpers, f"surface hook {hook} missing")
check("cpui-plan-terms" in helpers, "terms element class missing")

# Staging-only TEST seed, draft, no price, idempotent.
check("test.blackbyte.net" in helpers, "staging host gate missing")
check("cpui-test-unlimited" in helpers and "cpui-test-unknown" in helpers, "TEST seed SKUs missing")
seed = helpers.split("function cpui_seed_test_plan_drafts(")[-1].split("\nfunction ")[0]
check("set_regular_price" not in seed, "seed must not set a price")
check("wc_get_product_id_by_sku" in seed, "seed not idempotent by SKU")

# PHP unit cases: mislabels both ways + fixed-throttle + unknown.
for case in ("Unlimited validity 10 GB", "Not unlimited 10 GB", "High speed",
             "1 GB/day", "Unlimited 100 Mbps", "then reduced speed"):
    check(case in php_unit, f"php unit case {case!r} missing")

if fails:
    print("FAIL ALP-58 honest unlimited surfaces:", fails)
    raise SystemExit(1)
print("ALP-58 honest unlimited surfaces pass")
