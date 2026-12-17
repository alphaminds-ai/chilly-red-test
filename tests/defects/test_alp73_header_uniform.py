#!/usr/bin/env python3
import pathlib,sys
root=pathlib.Path(__file__).parents[2]
css=(root/'wp-content/themes/chilly-premium/assets/css/main.css').read_text()
js=(root/'wp-content/themes/chilly-premium/assets/js/main.js').read_text()
fails=[]
# Woo .woocommerce-page img{height:auto} must not balloon logo on Woo pages
for token in ['body.chilly-premium .chilly-header .chilly-logo__img','height:40px!important','max-height:40px!important','width:auto!important']:
    if token not in css: fails.append(f'missing logo guard {token}')
# header is block, inner full width: legacy select sibling must not shrink inner
if '.chilly-header{display:block' not in css: fails.append('header not display:block')
# legacy selects hidden despite inline display:inline-block!important from legacy JS
if "setProperty('display','none','important')" not in js: fails.append('guard does not force-hide legacy selects inline-important')
if 'chilly-currency-select' not in js or 'chilly-language-select' not in js: fails.append('guard missing legacy select selectors')
if 'MutationObserver' not in js: fails.append('guard does not observe late legacy injection')
print('FAIL',fails) if fails else print('alp73 header uniform PASS')
sys.exit(1 if fails else 0)
