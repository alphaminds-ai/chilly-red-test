#!/usr/bin/env python3
"""ALP-102: cart header must reuse universal currency/language/theme controls.
Legacy staging JS removes the server-rendered universal buttons on /cart/;
the cpui fallback recreated dead red pills dispatching unlistened
chilly:currency-open / chilly:language-open events, with a static theme
aria-label, and its guard disconnected after 20s (controls then vanished).
Fix contract: fallback emits universal markup, theme binds pickers/theme by
delegation (late-added controls work), guard stays alive on cart."""
import pathlib, sys
root = pathlib.Path(__file__).parents[2]
cpui = (root/'wp-content/plugins/chilly-premium-ui/assets/js/cpui.js').read_text()
main = (root/'wp-content/themes/chilly-premium/assets/js/main.js').read_text()
guards = (root/'wp-content/plugins/chilly-premium-ui/includes/guards.php').read_text()
plugin = (root/'wp-content/plugins/chilly-premium-ui/chilly-premium-ui.php').read_text()
fails = []
for token in ["chilly-pill chilly-currency-pill", "data-chilly-currency",
              "chilly-icon-btn chilly-theme-toggle", "data-theme-toggle",
              "chilly-pill chilly-lang-pill", "data-chilly-language",
              "chilly-currency-code", "Switch to light mode", "aria-pressed"]:
    if token not in cpui: fails.append(f'cpui fallback missing universal token {token}')
for dead in ['chilly:currency-open', 'chilly:language-open', 'cpui-cart-btn']:
    if dead in cpui: fails.append(f'cpui still emits dead cart control {dead}')
cart = cpui[cpui.index('cart header cluster must stay visible'):]
if 'obs.disconnect' in cart or ', 20000)' in cart:
    fails.append('cart header guard still disconnects after 20s')
# Delegated binding in theme so late-added universal controls work anywhere.
for token in ["closest('[data-chilly-currency]')", "closest('[data-chilly-language]')",
              "closest('[data-theme-toggle]')"]:
    if token not in main: fails.append(f'main.js missing delegated binding {token}')
if '.cpui-cart-cluster .chilly-pill' not in guards:
    fails.append('guards.php missing neutral cart-cluster pill CSS')
if 'cpui-cart-cluster dedupe' not in cpui: fails.append('cart fallback not stabilised (dedupe, never clear complete fallback)')
if 'cpui-cart-cluster sync-rebuild' not in cpui: fails.append('cart fallback not synchronously rebuilt on mutation')
if 'Choose currency' not in cpui or 'Choose language' not in cpui: fails.append('rebuild does not preserve aria-expanded for open picker')
if '.cpui-cart-cluster .chilly-pill span{display:inline!important}' not in guards: fails.append('mobile cart lang pill label hidden (span display none, no flag in fallback)')
if '1.1.25' not in plugin: fails.append('plugin version not bumped to 1.1.25')
print('FAIL', fails) if fails else print('alp102 cart universal header PASS')
sys.exit(1 if fails else 0)
