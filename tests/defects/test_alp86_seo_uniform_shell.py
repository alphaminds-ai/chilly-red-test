#!/usr/bin/env python3
"""ALP-86: legacy SEO pages must render the uniform shell.

Root cause (QV 2026-12-18 05:42, staging): /esim-deals/ /regional-esim/
 /cheap-unlimited-esim/ /local-ip-esim/ are standalone legacy documents
(header.top, no data-theme, legacy footer policy slugs, no/legacy bottom
nav, broken empty-src logo on local-ip-esim) emitted before
template_redirect, so the theme output buffer never sees them. The guard
must buffer from plugins_loaded (scoped to those slugs, locale prefix
allowed) and rewrite only the shell: uniform header/footer/bottom-nav,
data-theme bootstrap + working toggle, working logo, legacy selects
preserved (currency/language stay functional, never dummy controls).
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
guards = (ROOT / "wp-content/plugins/chilly-premium-ui/includes/guards.php").read_text()
run = (ROOT / "tests/run.py").read_text()

fails = []
for needle, label in [
    ("cpui_guard_seo_uniform_shell", "SEO shell guard missing"),
    ("'plugins_loaded', 'cpui_guard_seo_uniform_shell', 0",
     "must buffer from plugins_loaded:0 (legacy exits before template_redirect)"),
    ("esim-deals", "slug esim-deals missing"),
    ("regional-esim", "slug regional-esim missing"),
    ("cheap-unlimited-esim", "slug cheap-unlimited-esim missing"),
    ("local-ip-esim", "slug local-ip-esim missing"),
    ('<header class="top">', "must stand down unless legacy header.top present"),
    ("chilly-header", "uniform header class missing"),
    ("chilly-red-logo-light.svg", "working theme logo missing"),
    ("chilly-red-logo-dark.svg", "dark logo variant missing"),
    ("data-theme-toggle", "working theme toggle missing"),
    ("chilly-theme", "theme persistence key missing"),
    ("terms-and-conditions", "uniform Terms slug missing"),
    ("refund-and-returns-policy", "uniform Refund slug missing"),
    ("privacy-policy", "uniform Privacy slug missing"),
    ("acceptable-use-policy", "uniform Acceptable Use slug missing"),
    ("chilly-site-footer", "uniform footer class missing"),
    ('class="chilly-bottom-nav"', "uniform bottom nav missing"),
    ("chilly-more-drawer", "More must open a real drawer, not be dummy"),
    ("<select", "legacy currency/language selects must be preserved"),
    ("ln.remove()", "JS-injected legacy bottom nav must be removed"),
    ("MutationObserver", "legacy nav re-injection must be observed/removed"),
    (".chilly-logo__img{max-width:104px", "mobile header must shrink to fit 390"),
    ("main p{color:#cbd5e1}", "dark intro/body text contrast"),
]:
    if needle not in guards:
        fails.append(label)
# Legacy shell pieces must be removed, not duplicated.
section = guards.split("ALP-86", 1)[-1]
for needle, label in [
    ("chilly-bottom-nav[\"\\']", "legacy #chilly-bottom-nav strip missing"),
    ("header class=", "legacy header replacement missing"),
]:
    if needle not in section:
        fails.append(label)
for bad in ("/terms/'", "/refund-policy/'"):
    if bad in section:
        fails.append(f"legacy policy slug must not be emitted: {bad}")
if "test_alp86_seo_uniform_shell" not in run:
    fails.append("test not wired into tests/run.py")

if fails:
    print("FAIL ALP-86: " + "; ".join(fails))
    sys.exit(1)
print("PASS ALP-86 SEO pages uniform shell guard")
