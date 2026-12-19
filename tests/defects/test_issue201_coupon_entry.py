#!/usr/bin/env python3
"""Issue #201: no coupon entry on cart/checkout (staging, defect-hunter).

Root cause in repo: page-cart template customised the WooCommerce cart
inner blocks and omitted the native coupon-form block; nothing ensured
WooCommerce coupons were enabled, so the checkout order-summary coupon
form (native default inner block) also stayed hidden and affiliate
coupons could not be redeemed. Contract: native WooCommerce only --
cart template carries cart-order-summary-coupon-form-block inside the
totals block, checkout template keeps the native checkout block (whose
default order summary includes the coupon form), and a backend guard
forces woocommerce_coupons_enabled so Store API/classic apply-coupon
validation (valid applies, invalid clear error) is server-side native.
No custom coupon logic, no order placed, dry-run ON. Live staging
valid/invalid apply is validator-owned (qa/pentest/defect-hunter).
"""
import pathlib, sys
root = pathlib.Path(__file__).resolve().parents[2]
fails = []
def need(path, needles):
    p = root / path
    if not p.exists():
        fails.append(f"{path} missing"); return ""
    t = p.read_text()
    for n in needles:
        if n not in t: fails.append(f"{path} missing: {n}")
    return t

cart = need("wp-content/themes/chilly-premium/templates/page-cart.html", [
    "woocommerce/cart-order-summary-coupon-form-block",
    "woocommerce/cart-totals-block",
])
if cart and cart.find("cart-order-summary-coupon-form-block") < cart.find("cart-totals-block"):
    fails.append("coupon form must sit inside cart totals block")
need("wp-content/themes/chilly-premium/templates/page-checkout.html", [
    "woocommerce/checkout",
])
need("wp-content/plugins/chilly-premium-ui/includes/guards.php", [
    "cpui_guard_coupons_enabled",
    "woocommerce_coupons_enabled",
    "#201",
])
need("tests/run.py", ["test_issue201_coupon_entry"])
print("FAIL", fails) if fails else print("issue201 coupon entry contracts pass")
sys.exit(1 if fails else 0)
