#!/usr/bin/env python3
import pathlib,sys
root=pathlib.Path(__file__).parents[2]
js=(root/'wp-content/themes/chilly-premium/assets/js/main.js').read_text()
css=(root/'wp-content/themes/chilly-premium/assets/css/main.css').read_text()
hdr=(root/'wp-content/themes/chilly-premium/patterns/header.php').read_text()
fails=[]
# legacy selects must NOT be removed (they carry currency rates/language handler)
import re
legacy=re.search(r"var legacy=\[(.*?)\];",js,re.S)
if legacy and ('chilly-currency-select' in legacy.group(1) or 'chilly-language-select' in legacy.group(1)): fails.append('guard removes legacy currency/language selects')
for token in ['chilly-picker-menu','data-chilly-picker','applyPickerChoice','chilly_currency','chilly_language','aria-haspopup','aria-expanded']:
    if token not in js: fails.append(f'missing picker token {token}')
if 'dispatchEvent(new Event(\'change\'' not in js and 'dispatchEvent(new Event("change"' not in js: fails.append('picker does not dispatch change to legacy select')
for token in ['.chilly-picker-menu','.chilly-bottom-nav__item.is-active']:
    if token not in css: fails.append(f'missing css {token}')
if 'aria-current' not in hdr and 'aria-current' not in js: fails.append('bottom nav no aria-current active state')
if 'is-active' not in js: fails.append('bottom nav active class not set')
print('FAIL',fails) if fails else print('currency/language/bottomnav PASS')
sys.exit(1 if fails else 0)
