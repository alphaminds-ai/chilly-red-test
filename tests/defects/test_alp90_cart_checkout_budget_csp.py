#!/usr/bin/env python3
"""ALP-90 remainder: cart/checkout script budget + CSP tightening (staging).

Static CI checks. Live budget/CSP verified by Playwright smoke in evidence.
Baseline 2026-12-18: /cart/ 63 script files, CSP connect/frame/font/img/form
https: wildcards, script/style unsafe-inline (41 inline Woo/WP blocks).
"""
import pathlib, re, sys
root = pathlib.Path(__file__).resolve().parents[2]
fails = []
def chk(cond, msg):
    if not cond: fails.append(msg)

inc = root/'wp-content/plugins/chilly-premium-ui/includes/cart-checkout-budget.php'
chk(inc.exists(), 'cart-checkout-budget.php missing')
php = inc.read_text() if inc.exists() else ''
main = (root/'wp-content/plugins/chilly-premium-ui/chilly-premium-ui.php').read_text()
css = (root/'wp-content/plugins/chilly-premium-ui/assets/css/cpui.css').read_text()

chk('cart-checkout-budget.php' in main, 'budget include not required by plugin main')
# Script budget: non-essential classic/attribution scripts dequeued on cart/checkout only.
for handle in ['jquery-migrate', 'wc-add-to-cart', 'sourcebuster-js', 'wc-order-attribution']:
    chk(f"'{handle}'" in php, f'{handle} not in dequeue list')
chk('wp_dequeue_script' in php, 'wp_dequeue_script not used')
chk('is_cart()' in php and 'is_checkout()' in php, 'dequeue not scoped to cart/checkout')
chk('wp_enqueue_scripts' in php, 'dequeue not hooked to wp_enqueue_scripts')
# Never dequeue checkout-critical handles.
for handle in ['wc-cart-block-frontend', 'wc-blocks-checkout', 'woocommerce', 'jquery-core', 'chilly-premium-ui']:
    chk(f"'{handle}'" not in php.split('dequeue')[0].split('= array')[-1] if 'dequeue' in php else True,
        f'critical handle {handle} must not be dequeued')
# CSP: second stricter header, wildcards removed where safe, blockers documented.
chk('send_headers' in php and 'Content-Security-Policy' in php, 'CSP header not sent')
chk('is_admin()' in php, 'CSP must skip wp-admin')
m = re.search(r"connect-src ([^;\"]+)", php); chk(m and 'https:' not in m.group(1).split(), 'connect-src still https: wildcard')
m = re.search(r"frame-src ([^;\"]+)", php); chk(m and 'https:' not in m.group(1).split(), 'frame-src still https: wildcard')
m = re.search(r"font-src ([^;\"]+)", php); chk(m and 'https:' not in m.group(1).split(), 'font-src still https: wildcard')
for host in ['static.cloudflareinsights.com', 'challenges.cloudflare.com', 'hcaptcha.com', 'translate.googleapis.com']:
    chk(host in php, f'CSP missing known host {host}')
chk('unsafe-inline' in php and '41 inline' in php, 'unsafe-inline blocker not documented with inline count')
# Latent desktop bottom-nav ink override (QV 10:12 recommendation).
chk(re.search(r'\.chilly-bottom-nav a\.chilly-bottom-nav__item:not\(\.is-active\)\{[^}]*color:inherit', css) is not None,
    'bottom-nav non-active link ink override missing')

chk('send_headers' in php and '9999' in php, 'CSP must send at late priority 9999 (legacy merger unions wildcards back at default priority, observed staging 2026-12-18)')
chk('jquery' in php and 'deps' in php and 'array_diff' in php, 'jquery-migrate must be removed from jquery deps or WP reprints it as a dependency (63->60 observed, not 59)')
# Issue 173: tightened CSP must reach cart/my-account/esim-install, where
# output starts before send_headers; send early at init too, idempotently.
chk("add_action( 'init', 'cpui_frontend_csp_tightening', 9999 )" in php, 'CSP not sent at init 9999 (cart/account miss it at send_headers)')
chk("add_action( 'send_headers', 'cpui_frontend_csp_tightening', 9999 )" in php, 'CSP not re-checked at send_headers 9999')
chk('headers_sent()' in php, 'CSP must guard headers_sent')
chk('header_remove' in php, 'host CSP rewrite must header_remove + re-send all policies')
chk('static $tightened_sent' in php, 'tightened CSP append must be idempotent across init+send_headers')
chk('is_account_page()' in php, 'script budget not extended to my-account/esim-install')
chk("wp_deregister_script( 'jquery-migrate' )" in php, 'jquery-migrate must be deregistered, not only dequeued')
# No https: wildcard token in tightened connect/frame/font directives.
for directive in ['connect-src','frame-src','font-src']:
    m=re.search(directive+r" ([^;\"]+)", php)
    chk(m and 'https:' not in m.group(1).split(), f'{directive} tightened policy still https: wildcard')
print('FAIL', fails) if fails else print('ALP-90 cart/checkout budget + CSP PASS')
sys.exit(1 if fails else 0)
