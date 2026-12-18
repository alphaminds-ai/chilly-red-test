#!/usr/bin/env python3
"""Issue #219 regression: session API GETs must never be page-cached.

Staging repro 2026-12-18: fresh no-cookie clients got x-litespeed-cache: hit
on /wp-json/wc/store/v1/cart (another session's item) and
/wp-json/chilly/v1/affiliate-share-context despite no-store/private.
Contract: repo guard marks those routes DONOTCACHEPAGE + LiteSpeed nocache
before dispatch, and a version bump purges already-poisoned entries once.
Live staging acceptance (fresh cart empty, two-session isolation,
x-litespeed-cache != hit) is validator-owned, not asserted here.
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
])
# Version bump so cpui_guard_repair_once purges poisoned LiteSpeed entries.
need("wp-content/plugins/chilly-premium-ui/chilly-premium-ui.php",
     ["Version:           1.1.10", "CPUI_VERSION', '1.1.10'"])
print("FAIL", fails) if fails else print("issue219 session-api nocache contracts pass")
sys.exit(1 if fails else 0)
