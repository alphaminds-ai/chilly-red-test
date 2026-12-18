#!/usr/bin/env python3
"""ALP-100: checkout Step 2/2 must not be a silent dead end.

Root cause (Playwright CLI staging 2026-12-18): legacy custom checkout
(#chilly-pay-wrap) replaces the WooCommerce checkout entirely -- no Woo
form, no payment-method selector, no place-order control in the DOM --
while the terms banner still says "By placing this order...". No
gateway is enabled (dry-run ON; enabling one needs Sohail's decision),
so the guard must render an honest gating message with working routes
back, and must stand down if a real payment control ever appears.
Never a dummy/no-effect control (SPEC-034/037), never submit an order.
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
guards = (ROOT / "wp-content/plugins/chilly-premium-ui/includes/guards.php").read_text()
run = (ROOT / "tests/run.py").read_text()

fails = []
for needle, label in [
    ("cpui_guard_checkout_payment_gate", "checkout payment gate guard missing"),
    ("cpui-checkout-gate", "gating notice element id missing"),
    ("Payments are not enabled yet", "honest gating heading missing"),
    ("no payment has been taken", "no-payment-taken reassurance missing"),
    ("Back to cart", "working route back to cart missing"),
    ("Continue shopping", "working route to continue shopping missing"),
    ("wc_get_cart_url", "cart link must use Woo cart URL, not a guess"),
    ("input[name=\"payment_method\"]", "must detect a real payment method and stand down"),
    ("place order", "must detect a real place-order control and stand down"),
    ("cpui-checkout-terms", "plan terms must stay visible while gated (ALP-58)"),
    ("chilly-checkout-legal", "fixed legal banner must be reconciled while gated"),
    ("setAttribute('role','status')", "gating notice must be announced (role=status)"),
]:
    if needle not in guards:
        fails.append(label)
# Gate is checkout-only and never fires on order-pay / order-received.
for needle in ("is_checkout", "order-pay", "order-received"):
    if needle not in guards:
        fails.append(f"checkout scoping missing: {needle}")
# No dummy order submission: the gate must not create/submit an order.
gate = guards.split("cpui_guard_checkout_payment_gate", 1)[-1]
for bad in ("checkout()->create_order", "wc_create_order", ".submit()",
            "place_order", "process_checkout"):
    if bad in gate:
        fails.append(f"gate must never submit/create an order: {bad}")
if "test_alp100_checkout_payment_gate" not in run:
    fails.append("test not wired into tests/run.py")

if fails:
    print("FAIL ALP-100: " + "; ".join(fails))
    sys.exit(1)
print("PASS ALP-100 checkout Step 2/2 gated honestly with working routes back")
