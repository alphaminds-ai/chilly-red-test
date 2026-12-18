#!/usr/bin/env python3
"""Issue 203: staging CSP connect-src must allow translate-pa.googleapis.com only."""
import pathlib, sys
root = pathlib.Path(__file__).resolve().parents[2]
php = (root / 'wp-content/plugins/chilly-premium-ui/includes/cart-checkout-budget.php').read_text()
fails = []
if 'translate-pa.googleapis.com' not in php:
    fails.append('translate-pa.googleapis.com missing from plugin CSP fix')
if 'cpui_csp_translate_pa' not in php:
    fails.append('cpui_csp_translate_pa header filter missing')
if 'send_headers' not in php:
    fails.append('send_headers hook missing')
# Least privilege: no wildcard googleapis allowance.
if '*.googleapis.com' in php:
    fails.append('wildcard googleapis.com is too broad')
if fails:
    print('FAIL', '; '.join(fails)); sys.exit(1)
print('PASS csp translate-pa least-privilege')
