#!/usr/bin/env python3
"""ALP-103: add-to-cart on single product gave zero visible feedback.

Root cause (watchdog 2026-12-18 07:21): single-product template had no
woocommerce/store-notices block, so the queued WooCommerce success notice
had nowhere to render, and nothing listened for added_to_cart, so the
header badge / button never changed and repeat clicks stacked silently.

Fix contract:
1. Native woocommerce/store-notices block in single-product template,
   before the purchase layout (server POST notice renders).
2. functions.php wires an accessible confirmation: submit guard on
   form.cart (button disabled + Adding label, no repeat stacking) and an
   added_to_cart listener that shows a polite live-region confirmation
   with a View cart link (AJAX path; badge via existing fragments).
3. Notice banner CSS uses theme vars (light+dark), no hardcoded colours.
"""
import pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
THEME = ROOT / "wp-content/themes/chilly-premium"
fails = []

tpl = (THEME / "templates/single-product.html").read_text()
if "wp:woocommerce/store-notices" not in tpl:
    fails.append("single-product.html missing woocommerce/store-notices block")
elif tpl.index("wp:woocommerce/store-notices") > tpl.index("wp:woocommerce/add-to-cart-form"):
    fails.append("store-notices must render before add-to-cart-form")

fn = (THEME / "functions.php").read_text()
for needle, label in [
    ("added_to_cart", "added_to_cart listener"),
    ("chilly-added-live", "polite live-region confirmation"),
    ("aria-live", "aria-live on confirmation"),
    ("single_add_to_cart_button", "submit guard targets add-to-cart button"),
    ("chilly_premium_cart_url", "View cart link uses cart URL helper"),
]:
    if needle not in fn:
        fails.append(f"functions.php missing {label} ({needle})")
# Existing badge fragment path must stay (AJAX badge refresh).
if "woocommerce_add_to_cart_fragments" not in fn or ".chilly-cart-count" not in fn:
    fails.append("cart badge fragment filter removed")
# No checkout/order submission introduced by the feedback script.
if "chilly-added-live" in fn and re.search(r"place_order|wc-ajax=checkout", fn.split("chilly-added-live")[-1][:2000]):
    fails.append("feedback script must not submit checkout/order")

css = (THEME / "assets/css/main.css").read_text()
if ".wc-block-store-notices" not in css and ".chilly-added-live" not in css:
    fails.append("main.css missing store-notices / live-region styling")
if ".chilly-added-live" in css and "var(--surface)" not in css.split(".chilly-added-live")[-1][:400]:
    fails.append("live-region CSS must use theme vars (dark-safe)")

if ".wc-block-store-notices .wc-block-components-notice-banner.is-success" not in css:
    fails.append("notice banner needs store-notices-scoped specificity (dark contrast)")

if ".wc-block-components-notice-banner__content a.button" not in css:
    fails.append("View cart link needs content-scoped button colour (dark contrast)")

run = (ROOT / "tests/run.py").read_text()
if "test_alp103_add_to_cart_feedback" not in run:
    fails.append("test not wired in tests/run.py")

print("FAIL", fails) if fails else print("PASS alp103 add-to-cart feedback")
sys.exit(1 if fails else 0)
