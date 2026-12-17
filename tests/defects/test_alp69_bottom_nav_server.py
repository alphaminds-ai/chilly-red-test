#!/usr/bin/env python3
"""ALP-69 floating bottom menu: server-rendered active state + More drawer.

Reproduced on staging (Playwright CLI, 390px): bottom items had no
is-active/aria-current, and the drawer rendered server-side was removed
client-side by legacy JS targeting #chilly-mobile-menu, so More flipped
aria-expanded with nothing to open. Fix is header.php-only (no
currency/language files): server-side active route, drawer id renamed
to chilly-more-drawer, configured mobile/primary menu preserved.
"""
import pathlib, sys
root = pathlib.Path(__file__).parents[2]
hdr = (root / 'wp-content/themes/chilly-premium/patterns/header.php').read_text()
fails = []
# Real links, not dummy
for token in ["home_url( '/' )", "home_url( '/destinations/' )", "$chilly_acct_url"]:
    if token not in hdr: fails.append(f'bottom link missing {token}')
if 'href="#"' in hdr or 'javascript:' in hdr: fails.append('dummy href in header')
# Server-side active state (works before/without JS)
for token in ['chilly_is_active', 'is-active', 'aria-current="page"']:
    if token not in hdr: fails.append(f'missing server active token {token}')
# Drawer must survive legacy #chilly-mobile-menu removal
if 'id="chilly-mobile-menu"' in hdr: fails.append('drawer id still chilly-mobile-menu (legacy JS removes it)')
for token in ['id="chilly-more-drawer"', 'aria-controls="chilly-more-drawer"', 'data-chilly-mobile-menu', 'aria-expanded="false"']:
    if token not in hdr: fails.append(f'missing drawer token {token}')
# Configured More drawer: mobile menu location, primary fallback, real fallback routes
for token in ["has_nav_menu( 'mobile' )", "'mobile' : 'primary'", "home_url( '/guides/' )", "home_url( '/support/' )", "$chilly_cart_url"]:
    if token not in hdr: fails.append(f'missing configured drawer token {token}')
print('FAIL', fails) if fails else print('alp69 bottom-nav server PASS')
sys.exit(1 if fails else 0)
