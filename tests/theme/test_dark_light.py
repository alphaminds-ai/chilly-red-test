#!/usr/bin/env python3
"""SPEC-012 dark/light: single source of truth html[data-theme], default light."""
import pathlib, sys
root = pathlib.Path(__file__).resolve().parents[2]
fails = []
cpui = (root/"wp-content/plugins/chilly-premium-ui/assets/css/cpui.css").read_text()
main = (root/"wp-content/themes/chilly-premium/assets/css/main.css").read_text()
gate = (root/"scripts/qa_gate.mjs").read_text()
# T-THEME-1: plugin must not follow OS scheme (mixed dark fragments on light default)
if "@media (prefers-color-scheme" in cpui: fails.append("cpui.css uses prefers-color-scheme (OS-dark fragments on light theme)")
if 'html[data-theme="dark"] .cpui' not in cpui: fails.append("cpui dark tokens missing")
if 'html[data-theme="light"] .cpui a' not in cpui: fails.append("cpui light link colour missing (pink-on-white risk)")
# T-THEME-2: theme dark tokens + logo swap
for needle in ('html[data-theme="dark"]{', '--bg:#071426', 'html[data-theme="dark"] .chilly-logo__img--dark'):
    if needle not in main: fails.append(f"main.css missing {needle}")
# T-THEME-3: QA gate must set stored pref + assert, not colorScheme alone
for needle in ("addInitScript", "chilly-theme", "data-theme"):
    if needle not in gate: fails.append(f"qa_gate.mjs missing {needle} (dark run is really light)")
# T-THEME-4: Playwright MCP access recorded
for slug in ("qa-playwright", "ui-ux-design"):
    charter = (root/f"agents/{slug}.md").read_text()
    if "custom.playwright-mcp" not in charter: fails.append(f"{slug} charter missing Playwright MCP access")
reg = (root/"docs/AGENTS-REGISTRY.md").read_text()
if reg.count("custom.playwright-mcp") < 2: fails.append("registry missing Playwright MCP for qa+uiux")
for rel in ("wp-content/themes/chilly-premium/functions.php","wp-content/themes/chilly-premium/assets/js/main.js","wp-content/plugins/chilly-premium-ui/assets/js/cpui.js"):
    if "data-chilly-theme" not in (root/rel).read_text(): fails.append(f"{rel} does not sync legacy data-chilly-theme (mixed dark/light on staging)")
for rel in ("wp-content/themes/chilly-premium/functions.php","wp-content/themes/chilly-premium/assets/js/main.js"):
    if "chilly_theme_manual" not in (root/rel).read_text(): fails.append(f"{rel} does not sync legacy chilly_theme_manual key")
print("FAIL", fails) if fails else print("dark/light pass: SPEC-012 T-THEME-1..4")
sys.exit(1 if fails else 0)
