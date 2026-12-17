#!/usr/bin/env python3
"""ALP-67 reopen: legacy currency select must be dropped server-side.

Staging evidence 2026-12-17 (Playwright CLI): one
select.chilly-currency-select (18 options, inline
display:inline-block!important) in .chilly-header, hidden only after
CSS/JS runs -> duplicate USD control flash/overlap (ALP-73 escape).
Conversion is server-side via ?chilly_currency=<code> (verified AED
prices), so the select is not needed in the DOM: theme output buffer
must strip it, picker fallback must navigate with chilly_currency
(not only chilly_cur_set), and pill sync must read cookie/manual
choice so pill matches converted prices. qa_gate must fail if the
legacy select reappears in the rendered DOM.
"""
import pathlib, sys
root = pathlib.Path(__file__).parents[2]
php = (root / 'wp-content/themes/chilly-premium/functions.php').read_text()
js = (root / 'wp-content/themes/chilly-premium/assets/js/main.js').read_text()
qa = (root / 'scripts/qa_gate.mjs').read_text()
fails = []
if 'chilly-currency-select' not in php or 'preg_replace' not in php.split('chilly-currency-select')[0][-400:]:
    fails.append('functions.php does not server-side strip legacy currency select')
if "searchParams.set('chilly_currency'" not in js:
    fails.append('picker fallback does not navigate ?chilly_currency= (server conversion param)')
if 'chilly_currency_manual' not in js:
    fails.append('picker sync ignores chilly_currency_manual/cookie choice (pill != prices)')
if 'legacy-currency-select' not in qa:
    fails.append('qa_gate does not fail on legacy currency select in DOM')
print('FAIL', fails) if fails else print('alp67 legacy currency server-drop PASS')
sys.exit(1 if fails else 0)
