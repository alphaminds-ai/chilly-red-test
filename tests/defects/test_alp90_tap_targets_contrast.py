#!/usr/bin/env python3
"""ALP-90 slice: tap targets >=24px + bottom-nav contrast >=4.5:1 (staging).

Probe 2026-12-18: home .cpui-link-list a height 20px@390 / 22px@1440 (<24);
bottom-nav More <button> painted legacy red #e11d2e (looks active), active
white on #E30613. Fix pins in cpui.css: link-list links min-height 44px,
bottom-nav items transparent/ink (legacy bare-button red overridden),
active white on #B90510. Contrast math asserted here, not eyeballed.
"""
import pathlib, re, sys

root = pathlib.Path(__file__).resolve().parents[2]
css = (root / "wp-content/plugins/chilly-premium-ui/assets/css/cpui.css").read_text()
fails = []

m = re.search(r"\.cpui \.cpui-link-list a\{([^}]*)\}", css)
if not m:
    fails.append("cpui-link-list a rule missing")
else:
    h = re.search(r"min-height:(\d+)px", m.group(1))
    if not h or int(h.group(1)) < 24:
        fails.append(f"link-list tap height <24px: {m.group(1)}")

if not re.search(r"\.chilly-bottom-nav button\.chilly-bottom-nav__item\{[^}]*background:transparent!important", css):
    fails.append("bottom-nav More button legacy-red override missing")

m = re.search(r"\.chilly-bottom-nav__item\.is-active\{[^}]*background:(#[0-9A-Fa-f]{6})!important[^}]*color:#fff!important", css)
if not m:
    fails.append("bottom-nav active pinned bg/color missing")
else:
    def lum(hexs):
        rgb = [int(hexs[i:i+2], 16) / 255 for i in (1, 3, 5)]
        f = lambda c: c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4
        return 0.2126 * f(rgb[0]) + 0.7152 * f(rgb[1]) + 0.0722 * f(rgb[2])
    ratio = (1.05) / (lum(m.group(1)) + 0.05)  # white text
    if ratio < 4.5:
        fails.append(f"active contrast {ratio:.2f}:1 < 4.5:1")
    else:
        print(f"active contrast white on {m.group(1)} = {ratio:.2f}:1")

print("FAIL", fails) if fails else print("ALP-90 tap-target/contrast PASS")
sys.exit(1 if fails else 0)
