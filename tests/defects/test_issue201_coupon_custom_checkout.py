#!/usr/bin/env python3
"""Issue #201 custom-checkout coupon contract (Gate B, comment 7874422987).

The staging checkout is the custom #chilly-pay-wrap (no native WooCommerce
checkout coupon block), so guards.php renders the fallback coupon entry
there and applies codes through the native Store API apply-coupon route.
Contract: exactly one coupon entry (idempotent build + native stand-down
outside custom checkout), the coupon field is OPTIONAL (latent defect
7868629544: #cpui-coupon-code carried required although a coupon is
optional, so an empty optional field could block checkout), empty submit
shows a clear message without a request, valid codes apply server-side,
invalid codes surface the server error via textContent, and no order is
placed (provisioning dry-run ON). Live staging valid/invalid proof on the
deployed head remains validator-owned.
"""
import pathlib, re, sys
root = pathlib.Path(__file__).resolve().parents[2]
fails = []
def read(path):
    p = root / path
    if not p.exists():
        fails.append(f"{path} missing"); return ""
    return p.read_text()

g = read("wp-content/plugins/chilly-premium-ui/includes/guards.php")
slice201 = g.split("cpui_guard_coupon_entry_ui", 1)[-1] if g else ""
if not slice201:
    fails.append("cpui_guard_coupon_entry_ui missing from guards.php")

# Optional field: never required, explicitly not required.
if "input.required=true" in slice201 or 'input.setAttribute(\'required\'' in slice201 \
        or 'input.setAttribute("required"' in slice201:
    fails.append("#cpui-coupon-code must not be required (coupon is optional, 7868629544)")
if "input.required=false" not in slice201:
    fails.append("#cpui-coupon-code must explicitly set input.required=false")
if re.search(r"<[^>]*cpui-coupon-code[^>]*\brequired\b", slice201):
    fails.append("#cpui-coupon-code markup must not carry a required attribute")

# Single entry: idempotent build, native stand-down outside custom checkout.
if "if(document.getElementById('cpui-coupon-form')) return true;" not in slice201:
    fails.append("build() must be idempotent (single #cpui-coupon-form entry)")
if "if(!customCheckout&&nativeCoupon()) return true;" not in slice201:
    fails.append("fallback must stand down when a native coupon entry exists (no duplicate)")
if slice201.count("form.id='cpui-coupon-form'") != 1:
    fails.append("exactly one fallback coupon form may be constructed")

# Custom checkout placement + valid/invalid behaviour via Store API.
for needle in ["chilly-pay-wrap", "wc/store/v1/cart/apply-coupon",
               "X-WC-Store-API-Nonce", "Enter a coupon code first.",
               "Coupon applied: ", "could not be applied"]:
    if needle not in slice201:
        fails.append(f"custom-checkout coupon slice missing: {needle}")
if "status.textContent" not in slice201:
    fails.append("valid/invalid coupon status must use textContent")
if "innerHTML" in slice201:
    fails.append("coupon UI must not use innerHTML")

run = read("tests/run.py")
if "test_issue201_coupon_custom_checkout" not in run:
    fails.append("tests/run.py must wire test_issue201_coupon_custom_checkout")
print("FAIL", fails) if fails else print("issue201 custom-checkout coupon contracts pass")
sys.exit(1 if fails else 0)
