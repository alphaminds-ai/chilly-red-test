"""ALP-58 defect: honest-unlimited terms only on cpui card, absent on
destination block cards / product detail / checkout, and mislabelled
both ways (fixed<->unlimited, garbage->hard-stop, line speed->FUP cap).

Fix contract (helpers.php only, Lane A theme files untouched):
- cpui_plan_classify(): fixed only with a real non-daily amount;
  unlimited only for data-context "unlimited" (not validity/speed,
  not negated); everything else unknown -> "not stated", never invented.
- FUP speed only from FUP/throttle/fair-use context, never line speed.
- Daily allowance never consumed as the fixed data allowance.
- Terms render on every purchase surface via Woo hooks: plan card,
  shop/destination loop, single product, cart item name, checkout
  order review (classic) + Store API cart item data (block checkout).
- TEST draft seed: staging host test.blackbyte.net only, draft,
  no price, idempotent by SKU; never on live.
"""
import pathlib

root = pathlib.Path(__file__).resolve().parents[2]
helpers = (root / "wp-content/plugins/chilly-premium-ui/includes/helpers.php").read_text()
php_unit = (root / "tests/unit/test_helpers.php").read_text()

fails = []
def check(cond, msg):
    if not cond:
        fails.append(msg)

# Classification core.
check("function cpui_plan_classify(" in helpers, "cpui_plan_classify() missing")
check("function cpui_plan_terms_for_product(" in helpers, "cpui_plan_terms_for_product() missing")
for token in ("unlimited validity", "not unlimited", "/day", r"per\s+day"):
    check(token in helpers.lower(), f"classifier guard {token!r} missing")
# Garbage/unknown must not fall through to hard-stop: notice uses classify.
notice = helpers.split("function cpui_plan_terms_notice(")[-1].split("\nfunction ")[0]
check("cpui_plan_classify(" in notice, "terms notice does not use classifier")
for_class = helpers.split("function cpui_plan_terms_for_class(")[-1].split("\nfunction ")[0]
check("Data terms not stated" in for_class, "unknown copy missing from notice")

# FUP context: bare line-speed regex fallback must be gone.
check("'/((\\d+(?:\\.\\d+)?\\s*(?:kbps|mbps))\\b/i'" not in helpers.replace(" ", ""),
      "bare speed->FUP fallback still present")
for token in ("throttl", "fair-use", "reduced"):
    check(token in helpers.lower(), f"FUP context token {token!r} missing")

# Every purchase surface wired from the plugin (no theme edits).
for hook in ("woocommerce_after_shop_loop_item_title",
             "woocommerce_single_product_summary",
             "woocommerce_cart_item_name",
             "woocommerce_review_order_before_payment",
             "woocommerce_store_api_cart_item_data",
             "render_block"):
    check(hook in helpers, f"surface hook {hook} missing")
check("cpui-plan-terms" in helpers, "terms element class missing")

# Staging-only TEST draft seed, no price, idempotent.
check("test.blackbyte.net" in helpers, "staging host gate missing")
check("'draft'" in helpers or '"draft"' in helpers, "seed draft status missing")
check("TEST" in helpers and "cpui-test-unlimited" in helpers, "TEST seed SKU missing")
seed = helpers.split("cpui_seed_test_plan_drafts")[-1]
check("set_regular_price" not in seed.split("\nfunction ")[0],
      "seed must not set a price")
check("wc_get_product_id_by_sku" in helpers, "seed not idempotent by SKU")

# PHP unit cases for both mislabel directions + unknown + surfaces data.
for case in ("Unlimited validity 10 GB", "Not unlimited 10 GB",
             "High speed", "1 GB/day", "Unlimited 100 Mbps",
             "cpui_plan_classify"):
    check(case in php_unit, f"php unit case {case!r} missing")

if fails:
    print("FAIL ALP-58 honest unlimited surfaces:", fails)
    raise SystemExit(1)
print("ALP-58 honest unlimited surfaces pass")
