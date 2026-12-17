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
# Reopen 2026-12-17 home screenshot: nav + duplicate USD select overlapped pills,
# logo/hero cropped. Header must be correct in CSS alone (pre-JS / legacy injection):
for token in ['html,body{overflow-x:clip!important}',
              'body.chilly-premium .chilly-header{max-width:100vw!important;overflow:clip!important}',
              'body.chilly-premium .chilly-header select{display:none!important}',
              'body.chilly-premium .chilly-header__inner{box-sizing:border-box!important;max-width:100%!important}',
              '@media(max-width:1024px){body.chilly-premium .chilly-nav{display:none!important}}']:
    if token not in css: fails.append(f'missing reopen guard {token}')
# currency pill must stay reachable at 320 (was display:none)
if '.chilly-currency-pill{display:none!important}' in css: fails.append('currency pill hidden at 320')
print('FAIL',fails) if fails else print('alp73 header uniform PASS')
sys.exit(1 if fails else 0)
