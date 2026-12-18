#!/usr/bin/env python3
"""ALP-99: cart Estimated total must not blank after quantity change.

Root cause (Playwright CLI staging 2026-12-18): WooCommerce block cart
replaces the totals footer value with a textless skeleton element
(.wc-block-components-skeleton__element, aria-label "Loading price...")
while the Store API update-item request is in flight (~1.7-2.5s on
staging), so the Estimated total shows an empty grey box. The guard
CSS must render a visible "Updating..." label on that skeleton, scoped
to the cart totals footer only, without showing a stale price.
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
guards = (ROOT / "wp-content/plugins/chilly-premium-ui/includes/guards.php").read_text()

fails = []
sel = ("html body.woocommerce-cart .wc-block-components-totals-footer-item "
       ".wc-block-components-skeleton__element")
if sel not in guards:
    fails.append("scoped cart totals skeleton selector missing in guards.php")
if 'content:"Updating' not in guards and "content:'Updating" not in guards:
    fails.append('visible "Updating" label (::after content) missing')
if sel + "::after" not in guards:
    fails.append("::after rule not scoped to cart totals skeleton")
# Skeleton box must not stay a fixed-width grey blank.
for needle in ("width:auto!important", "background:transparent!important",
               "min-height:1.2em!important", "overflow:visible!important"):
    if needle not in guards:
        fails.append(f"skeleton override missing: {needle}")
if r"Updating\u2026" in guards:
    fails.append("literal \\u2026 escape renders as Updatingu2026; use literal ellipsis")
for needle in ("position:static!important", "transform:none!important", "animation:none!important"):
    if needle not in guards:
        fails.append(f"::after shimmer reset missing: {needle}")
# No stale-price hack: never write a hardcoded/previous total into footer.
if any("totals-footer-item" in ln and "textContent" in ln for ln in guards.splitlines()):
    fails.append("guards.php must not JS-write totals footer text (stale price risk)")

if fails:
    print("FAIL ALP-99: " + "; ".join(fails))
    sys.exit(1)
print("PASS ALP-99 cart Estimated total shows Updating label, not blank")
