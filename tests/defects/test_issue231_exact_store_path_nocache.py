#!/usr/bin/env python3
"""Issue #231 regression: exact /wp-json/wc/store must be no-cache.

Sibling-route scan 2026-12-19: every session route returned no-cache
except the exact path /wp-json/wc/store (no trailing slash), because
the guard prefix was '/wp-json/wc/store/' and strpos() prefix matching
misses the bare path (and rest_route=/wc/store). Contract: prefixes
carry no trailing slash and matching is exact-or-slash-boundary, so
/wp-json/wc/store, /wp-json/wc/store/, /wp-json/wc/store/v1/cart and
rest_route=/wc/store all match, while lookalikes such as
/wp-json/wc/storefront do not.
"""
import pathlib, re, sys
root = pathlib.Path(__file__).resolve().parents[2]
fails = []
guards = root / "wp-content/plugins/chilly-premium-ui/includes/guards.php"
t = guards.read_text() if guards.exists() else ""
if not t:
    fails.append("guards.php missing")
# Bare prefix, no trailing slash.
if "'/wp-json/wc/store'," not in t:
    fails.append("exact-path prefix '/wp-json/wc/store' (no trailing slash) missing")
if "'/wp-json/wc/store/'," in t:
    fails.append("trailing-slash-only prefix '/wp-json/wc/store/' still present")
# Exact-or-boundary matching, not raw strpos prefix.
for needle in ["cpui_guard_path_matches_prefix", "=== $prefix", "$prefix . '/'"]:
    if needle not in t:
        fails.append(f"boundary matcher missing: {needle}")
# Both pretty path and rest_route form go through the matcher.
if t.count("cpui_guard_path_matches_prefix(") < 3:
    fails.append("matcher must be defined once and used for path and rest_route")
# Simulate the contracted semantics against the extracted prefixes.
m = re.search(r"function cpui_guard_session_api_paths\(\)\s*\{\s*return array\((.*?)\);", t, re.S)
prefixes = re.findall(r"'([^']+)'", m.group(1)) if m else []
def matches(path):
    return any(path == p or path.startswith(p + "/") for p in prefixes)
for path, want in [
    ("/wp-json/wc/store", True),
    ("/wp-json/wc/store/", True),
    ("/wp-json/wc/store/v1/cart", True),
    ("/wp-json/chilly/v1/affiliate-share-context", True),
    ("/wp-json/wc/storefront", False),
    ("/wp-json/wc/stores", False),
    ("/destinations/", False),
]:
    if matches(path) is not want:
        fails.append(f"match({path}) != {want} with prefixes {prefixes}")
# Version bump so repair purge clears any cached exact-path entry.
# Accept 1.1.46 or any later version (later slices bump further, e.g.
# 1.1.47 for issue #111); header and constant must agree.
plugin = root / "wp-content/plugins/chilly-premium-ui/chilly-premium-ui.php"
pt = plugin.read_text() if plugin.exists() else ""
header = re.search(r"Version:\s+(\d+)\.(\d+)\.(\d+)", pt)
const = re.search(r"CPUI_VERSION', '(\d+)\.(\d+)\.(\d+)'", pt)
if not header or not const:
    fails.append("plugin version header/CPUI_VERSION missing")
elif header.groups() != const.groups():
    fails.append(f"plugin version header {header.groups()} != CPUI_VERSION {const.groups()}")
elif tuple(int(n) for n in header.groups()) < (1, 1, 46):
    fails.append("plugin version bump to >=1.1.46 missing")
print("FAIL", fails) if fails else print("issue231 exact store path nocache contracts pass")
sys.exit(1 if fails else 0)
