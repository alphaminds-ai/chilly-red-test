#!/usr/bin/env python3
"""Issues #219/#223 regression: session-personalised responses must never
enter the shared LiteSpeed page cache (staging test.blackbyte.net).

2026-12-18 repro, two fresh no-cookie sessions, identical bodies:
- GET /wp-json/wc/store/v1/cart: no-store yet x-litespeed-cache hit,
  another session's item (total 350) served to fresh clients (#219).
- GET /wp-json/chilly/v1/affiliate-share-context: no-store,private hit.
- GET /product/ae_1_7/: cached "added to your cart" notices served to
  fresh anonymous visitors (#223).
Contract: guard marks session API routes AND any frontend request carrying
a WooCommerce/logged-in session cookie or add-to-cart action
DONOTCACHEPAGE + LiteSpeed nocache before the response can be stored, and
a version bump purges already-poisoned entries once on deploy.
Live acceptance (fresh cart empty, two-session isolation,
x-litespeed-cache != hit, no notice for fresh visitor) is validator-owned.
"""
import pathlib, sys
root = pathlib.Path(__file__).resolve().parents[2]
fails = []
def need(path, needles):
    p = root / path
    if not p.exists():
        fails.append(f"{path} missing"); return
    t = p.read_text()
    for n in needles:
        if n not in t: fails.append(f"{path} missing: {n}")

need("wp-content/plugins/chilly-premium-ui/includes/guards.php", [
    "cpui_guard_session_api_nocache",
    "/wp-json/wc/store/",
    "/wp-json/chilly/v1/affiliate-share-context",
    "rest_route",
    "DONOTCACHEPAGE",
    "litespeed_control_set_nocache",
    "plugins_loaded",
    "rest_pre_dispatch",
    # #223: personalised HTML (cart notices) must not be stored either.
    "wp_woocommerce_session_",
    "woocommerce_items_in_cart",
    "wordpress_logged_in_",
    "add-to-cart",
    "template_redirect",
])
# Version bump so cpui_guard_repair_once purges poisoned LiteSpeed entries.
need("wp-content/plugins/chilly-premium-ui/chilly-premium-ui.php",
     ["Version:           1.1.36", "CPUI_VERSION', '1.1.36'"])
print("FAIL", fails) if fails else print("issue219/223 session nocache contracts pass")
sys.exit(1 if fails else 0)
