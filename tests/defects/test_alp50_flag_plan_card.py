"""ALP-50 defect: ae.svg 404 + plan-card click/checkout (SPEC-027 gate).

Staging evidence 2026-12-17 (Playwright, light/dark x 390/1440):
destination page legacy JS builds the flag URL at runtime as
BASE+"/flags/"+cc+".svg" with BASE=".../wp-content/plugins/chilly-ui"
(escaped slashes), so ae.svg 404s (theme bundles assets/flags/ae.svg,
200) and the existing HTML rewrite for literal chilly-ui/flags/<cc>.svg
never matches. Legacy FLAGS also lists sg, which the theme did not bundle.
Plan-card label click selects the radio and #chilly-checkout reaches
/checkout/, but only via legacy inline JS; the theme must own an
idempotent select + checkout fallback so the journey survives legacy
handler absence without double-submitting when legacy does run.
"""
import pathlib
import re

root = pathlib.Path(__file__).resolve().parents[2]
theme = root / "wp-content/themes/chilly-premium"
functions = (theme / "functions.php").read_text()
main_js = (theme / "assets/js/main.js").read_text()
main_css = (theme / "assets/css/main.css").read_text()

fails = []

# Flag source: server-side rewrite of the runtime BASE construction to
# the theme assets dir (prevents the 404 request, not a post-hoc fix).
if "chilly-ui" not in functions or "get_template_directory_uri" not in functions:
    fails.append("functions.php has no legacy chilly-ui flag rewrite")
if not re.search(r"var BASE", functions):
    fails.append("functions.php does not rewrite legacy var BASE flag base")
if "/assets" not in functions.split("var BASE")[-1][:600]:
    fails.append("legacy BASE rewrite does not point at theme /assets")
# Literal legacy flag URLs in HTML must also be rewritten.
if "chilly-ui/flags/" not in functions:
    fails.append("functions.php does not rewrite literal chilly-ui/flags/ URLs")

# Every flag the legacy FLAGS map can request must be bundled in theme.
legacy_flags = "sg ae bd cn de es fr gb id in jp kh kr la mm my ph pk pt ru th tw us vn".split()
for code in legacy_flags:
    if not (theme / f"assets/flags/{code}.svg").exists():
        fails.append(f"theme missing bundled flag assets/flags/{code}.svg")

# Plan-card select: theme delegation checks the radio + syncs state,
# ignoring inner links/inputs (plan details, days). The share button
# must NOT be excluded: its expanded panel inflates the card to ~594px
# at 390px, so a centre tap hits share and was the ALP-50 no-op.
if "closest('a,button" in main_js or 'closest("a,button' in main_js:
    fails.append("main.js excludes share-button clicks from plan select")
for needle in ("chilly-plan-card", "checked = true", "data-selected"):
    if needle not in main_js:
        fails.append(f"main.js plan-card select missing: {needle}")

# Checkout fallback: fills the hidden form from the checked radio only
# when the legacy handler did not (product field still empty), so no
# double submit; never invents a selection.
for needle in ("chilly-checkout", "chilly-checkout-product", "chilly-plan"):
    if needle not in main_js:
        fails.append(f"main.js checkout fallback missing: {needle}")
if "submit()" not in main_js:
    fails.append("main.js checkout fallback never submits the form")

# Share panel must be hidden until .open: visible panel inflates card to
# ~669px at 390px, geometric centre hits "Plan details" link and
# navigates instead of selecting (staging QA CLI 2026-12-17).
if not re.search(r"\.cas-plan-panel\s*\{[^}]*display\s*:\s*none", main_css):
    fails.append("main.css does not hide .cas-plan-panel by default")
if not re.search(r"\.cas-plan-panel\.open\s*\{[^}]*display\s*:\s*block", main_css):
    fails.append("main.css does not show .cas-plan-panel.open")

if fails:
    print("FAIL ALP-50 flag/plan-card:", fails)
    raise SystemExit(1)
print("ALP-50 flag/plan-card pass")
