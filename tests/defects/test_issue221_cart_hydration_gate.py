#!/usr/bin/env python3
"""Issue #221: cart/checkout hydration gate.

Staging repro 2026-12-20 (390+1440 light+dark, Store API held):
Woo block cart renders skeleton items + Estimated total "Updating..."
while Proceed to Checkout is a plain enabled <a href=/checkout/>
(aria-disabled absent, opacity 1, pointer-events auto), and the
Updating label is clipped at the 390 right edge. Checkout shell had
no aria-busy/loading state.
Contract: CSS :has(skeleton) gates Proceed before JS runs; theme JS
sets aria-disabled + aria-busy and blocks clicks until totals hydrate
(with a bounded safety release); Updating label can shrink inside the
totals row instead of clipping. Live retest is validator-owned.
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

need("wp-content/themes/chilly-premium/assets/css/main.css", [
    ".wc-block-cart:has(.wc-block-components-skeleton__element) .wc-block-cart__submit-button",
    "pointer-events:none",
    ".wc-block-components-totals-footer-item",
    "min-width:0",
])
need("wp-content/themes/chilly-premium/assets/js/main.js", [
    "issue221",
    "wc-block-cart__submit-button",
    "aria-disabled",
    "aria-busy",
    "wc-block-components-skeleton__element",
    "preventDefault",
])
# Updating label must be able to shrink, not clip (ALP-99 rule in guards).
need("wp-content/plugins/chilly-premium-ui/includes/guards.php", [
    'content:"Updating',
    "min-width:0!important",
    "max-width:100%!important",
])
need("tests/run.py", ["test_issue221_cart_hydration_gate"])
print("FAIL", fails) if fails else print("issue221 cart hydration gate contracts pass")
sys.exit(1 if fails else 0)
