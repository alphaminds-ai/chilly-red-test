#!/usr/bin/env python3
"""Issue #201 coupon entry cart+checkout (defect-hunter, QA FAIL 7861722844).

Retry 1/3: PR #321 cart coupon-form block + coupons_enabled was not
enough -- staging checkout is the legacy custom #chilly-pay-wrap, the
WooCommerce checkout block is absent, so no coupon form can render
there. Contract: cart keeps native coupon-form block in totals;
guards.php forces woocommerce_coupons_enabled AND renders a coupon
entry form in the custom checkout that applies via the native Store
API cart/apply-coupon route (server-side WooCommerce validation:
valid applies, invalid returns its clear error, shown via textContent
never innerHTML), with the Store API nonce from the cart response.
Stands down when a native coupon input already exists (no duplicate),
never places an order, dry-run ON. Live staging valid/invalid apply
post-merge is validator-owned (qa/pentest/defect-hunter).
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
g = need("wp-content/plugins/chilly-premium-ui/includes/guards.php", [
    "cpui_guard_coupons_enabled",
    "woocommerce_coupons_enabled",
    "cpui_guard_coupon_entry_ui",
    "cpui-coupon-form",
    "cpui-coupon-code",
    "wc/store/v1/cart/apply-coupon",
    "wc/store/v1/cart",
    "X-WC-Store-API-Nonce",
    "chilly-pay-wrap",
    "#201",
])
if "status.textContent" not in g:
    fails.append("coupon status/error must use textContent")
if "cpui_guard_coupon_entry_ui" in g and "innerHTML" in g.split("cpui_guard_coupon_entry_ui",1)[-1]:
    fails.append("coupon UI must not use innerHTML")
need("tests/run.py", ["test_issue201_coupon_entry"])
print("FAIL", fails) if fails else print("issue201 coupon entry contracts pass")
sys.exit(1 if fails else 0)
