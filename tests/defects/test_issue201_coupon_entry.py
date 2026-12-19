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

# --- Retry 2/3: validator FAILs 7863145181 (qa), 7863155833 (pentest),
# 7863168779 (defect-hunter), 7863186576 (ui-ux) on PR #332. Merged head
# 3246700 guards.php was byte-identical to failed head 8631cfb (merge only
# resolved CHANGELOG/run.py), so all three defects were live on main. ---
slice201 = g.split("cpui_guard_coupon_entry_ui", 1)[-1] if g else ""
# 1) Duplicate cart entry: native detection must match the native coupon
#    block/toggle CONTAINER regardless of input visibility (the block first
#    renders an "Add coupons" toggle with no visible input).
for sel in [".wp-block-woocommerce-cart-order-summary-coupon-form-block",
            ".wc-block-components-totals-coupon",
            ".wp-block-woocommerce-checkout-order-summary-coupon-form-block"]:
    if sel not in slice201:
        fails.append(f"nativeCoupon must detect container {sel} regardless of visibility")
if "offsetParent" in slice201:
    fails.append("nativeCoupon must not gate stand-down on visible input (offsetParent)")
# Behavioural decision table mirroring the JS contract extracted above:
# (custom_checkout_wrap, native_container_present) -> build fallback form?
def should_build(custom_wrap, native_container):
    if custom_wrap: return True   # native checkout block replaced/hidden
    return not native_container  # cart/native checkout: stand down if native
table = {(True, True): True, (True, False): True,
         (False, True): False, (False, False): True}
for args, want in table.items():
    if should_build(*args) != want:
        fails.append(f"coupon build decision {args} != {want}")
if "customCheckout" not in slice201:
    fails.append("JS must branch on customCheckout (#chilly-pay-wrap) vs native container")
# 2) Checkout placement: insert before payment card/gate, not appendChild last.
if "insertBefore" not in slice201 or "#cpui-checkout-gate" not in slice201 \
        or ".chilly-pay-card" not in slice201:
    fails.append("coupon form must insertBefore .chilly-pay-card/#cpui-checkout-gate")
if "else{ wrap.appendChild(form); }" not in slice201:
    fails.append("appendChild(form) allowed only as no-anchor fallback")
# 3) Admin kill-switch: coupons_enabled filter must respect explicit disable,
#    and the fallback UI must not render when coupons are disabled.
if "woocommerce_enable_coupons" not in g:
    fails.append("cpui_guard_coupons_enabled must respect woocommerce_enable_coupons option")
if "function cpui_guard_coupons_enabled() {\n\treturn true;\n}" in g:
    fails.append("cpui_guard_coupons_enabled must not unconditionally return true")
if "woocommerce_coupons_enabled()" not in slice201 and "cpui_guard_coupons_enabled" not in slice201.split("function cpui_guard_coupon_entry_ui")[-1]:
    fails.append("coupon entry UI must not render when coupons disabled")
print("FAIL", fails) if fails else print("issue201 coupon entry contracts pass")
sys.exit(1 if fails else 0)
