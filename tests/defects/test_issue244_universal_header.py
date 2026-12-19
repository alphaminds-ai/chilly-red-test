#!/usr/bin/env python3
"""#244 one universal header component on product/cart/checkout.

Regression: cart rebuilt a duplicate .cpui-cart-cluster (USD/theme/EN,
no flag, no Cart, Log in reordered) and checkout hid nav/actions/
bottom-nav; mobile cart hid Cart/Log in and shifted geometry.
"""
import pathlib, sys
root = pathlib.Path(__file__).parents[2]
css = (root/'wp-content/themes/chilly-premium/assets/css/main.css').read_text()
guards = (root/'wp-content/plugins/chilly-premium-ui/includes/guards.php').read_text()
js = (root/'wp-content/plugins/chilly-premium-ui/assets/js/cpui.js').read_text()
fails = []
if 'body.woocommerce-checkout .chilly-header__actions' in css and 'display:none' in css.split('body.woocommerce-checkout .chilly-header__actions')[1][:120]:
    fails.append('checkout hides universal header actions')
if 'cpui-cart-cluster' in js:
    fails.append('cpui.js rebuilds duplicate cart header cluster')
if 'cpui-cart-cluster' in guards:
    fails.append('guards style duplicate cart header cluster')
if 'a.chilly-login-btn,html body.woocommerce-cart header .chilly-header__actions a.chilly-cart-link{display:none' in guards:
    fails.append('mobile cart hides Cart/Log in header controls')
for token in ['body:is(.woocommerce-cart,.woocommerce-checkout) header .chilly-header__actions']:
    if token not in guards:
        fails.append(f'guards do not restore universal header on {token}')
# UI-UX FAIL 7841847589: mobile <=560 rule hid login/cart on cart/checkout
import re
for m in re.finditer(r'@media\(max-width:560px\)\{([^}]*)\}', guards):
    seg=m.group(0)
    if ('chilly-login-btn' in seg or 'chilly-cart-link' in seg) and 'display:none' in seg:
        fails.append('mobile max-width:560 hides login/cart on cart/checkout')
if 'innerHTML' in js:
    fails.append('cpui.js innerHTML assignment (SEC-02 SAST gate)')
# staging 390 cart screenshot: legacy select visible, lang pill empty, login clipped
if 'header select{display:none!important}' not in guards:
    fails.append('guards do not hide legacy header select on cart/checkout')
if 'body.chilly-premium header.chilly-header .chilly-logo__img' not in guards:
    fails.append('mobile logo shrink loses specificity to theme')
if '.chilly-lang-pill span{display:inline!important}' not in guards:
    fails.append('mobile lang pill EN span hidden')
if "querySelectorAll('select')" not in js:
    fails.append('cpui rebuild does not remove legacy header selects')
# cart/checkout hang regression (CWE-400): rebuild must be idempotent and
# the observer debounced/self-disconnecting, with no polling interval.
if 'setInterval(rebuild' in js:
    fails.append('cpui rebuild polling interval can freeze cart/checkout')
if 'obs.disconnect()' not in js:
    fails.append('cpui observer does not disconnect during rebuild')
if 'inOrder' not in js:
    fails.append('cpui rebuild is not idempotent (appendChild mutation loop)')

# Playwright gate hang 2026-12-18: #244 rebuild MutationObserver on body
# subtree + unconditional appendChild re-order = self-triggering infinite
# loop, cart/checkout main thread blocked, qa_gate evaluate hung to the
# 20m job timeout (PR242/243/259/264 CI cancelled, no output).
qa = (root/'scripts/qa_gate.mjs').read_text()
if 'obs.observe(document.body' in js:
    fails.append('cpui.js header observer watches whole body subtree (self-trigger loop)')
if 'alreadyOrdered' not in js:
    fails.append('cpui.js header rebuild is not idempotent (appendChild every mutation)')
if 'QA-COMBO' not in qa:
    fails.append('qa_gate.mjs has no per-combination progress logging')
if 'eval-timeout' not in qa:
    fails.append('qa_gate.mjs page.evaluate has no hard timeout (hangs to job cancel)')

# 2026-12-19 root cause: staging-only chilly-ui/modules/universal.php
# v1.7.0 legacy injection (chilly-universal-header-170, killCartLinks)
# removed/hid premium header Cart/Log in/currency/language on
# cart/checkout and offset mobile logo 8px. Removed at source on
# staging; it must never re-enter the repo as a second header source.
for _f in (root/'wp-content').rglob('*.php'):
    _t=_f.read_text(errors='ignore')
    if 'chilly-universal-header-170' in _t or 'killCartLinks' in _t:
        fails.append(f'legacy universal-header injection in {_f.relative_to(root)}')


# 2026-12-19 retry1 ui-ux FAIL 7861023472: mobile 390 logo 8px off.
# Root cause: staging chilly-ui/modules/premium.php chilly-premium-1859
# @media(max-width:480px){html body.single-product header{padding:8px}}
# beat universal header padding 16px (cart/home/checkout), inner 8px all
# pages, so product logo x16 vs cart/checkout x24. Theme must pin one
# universal mobile header padding with higher specificity, and no
# single-product header padding override may re-enter repo wp-content.
if '@media(max-width:480px){html body.chilly-premium header.chilly-header{padding-inline:16px!important}}' not in css:
    fails.append('main.css does not pin universal mobile header padding-inline 16px')
for _f in (root/'wp-content').rglob('*'):
    if _f.is_file() and _f.suffix in ('.php','.css'):
        _t=_f.read_text(errors='ignore')
        if 'single-product header{padding' in _t or 'single-product header {padding' in _t:
            fails.append(f'single-product header padding override in {_f.relative_to(root)}')


print('FAIL', fails) if fails else print('issue244 universal header PASS')
sys.exit(1 if fails else 0)
