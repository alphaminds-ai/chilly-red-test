#!/usr/bin/env python3
"""SPEC-009 contract tests: guard code must exist with the agreed behaviour."""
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
def forbid(path, needles):
    p = root / path
    if not p.exists(): return
    t = p.read_text()
    for n in needles:
        if n in t: fails.append(f"{path} must not contain: {n}")

need("wp-content/plugins/chilly-premium-ui/includes/guards.php", [
    "rewrite_rules_array", "my-esims", "reseller", "affiliate",
    "flush_rewrite_rules", "cpui_guard_version",
    "is_search", "cpui_q", "/destinations/",
    "chilly-ui/flags", "woocommerce-cart", "chilly-header__actions",
])
need("wp-content/plugins/chilly-premium-ui/chilly-premium-ui.php", ["includes/guards.php"])
need("wp-content/plugins/chilly-premium-ui/assets/js/cpui.js", [
    "chilly-pay-items", "chilly_checkout_summary", "serverSummary",
])
forbid("wp-content/themes/chilly-premium/templates/page-my-account.html",
       ["chilly_premium_my_esims"])
need("specs/009-checkout-routing-guards.md", ["AC1", "AC2", "dry-run"])
# ALP-5 regression: a non-empty AJAX reply must never snapshot a wiped
# (empty) box over the server summary; version must bump for guard repair.
need("wp-content/plugins/chilly-premium-ui/assets/js/cpui.js",
     ["if (box.children.length) serverSummary"])
need("wp-content/plugins/chilly-premium-ui/chilly-premium-ui.php",
     ["Version:           1.1.10", "CPUI_VERSION', '1.1.10'"])
print("FAIL", fails) if fails else print("SPEC-009 guard contracts pass")
sys.exit(1 if fails else 0)
