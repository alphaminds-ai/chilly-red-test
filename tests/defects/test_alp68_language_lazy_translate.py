#!/usr/bin/env python3
"""ALP-68 growth-localization: language selector must actually translate.

Staging repro 2026-12-17 (390/1440 x light/dark): EN pill click opened an
empty .chilly-translate-box, no picker menu, Google widget never rendered;
legacy select change set chilly_language/googtrans/dir=rtl but page text
stayed English because the widget was stripped eagerly and never
lazy-loaded on selector open. Pre-click: translate=0 gravatar=0 failed=0.
"""
import pathlib, re, sys
root = pathlib.Path(__file__).parents[2]
js = (root/'wp-content/themes/chilly-premium/assets/js/main.js').read_text()
php = (root/'wp-content/themes/chilly-premium/functions.php').read_text()
fails = []

# 1. No eager Translate / Gravatar / aborted hero preload in initial HTML.
if 'translate\\.google\\.com' not in php: fails.append('functions.php does not strip eager translate script')
if 'gravatar\\.com' not in php: fails.append('functions.php does not strip gravatar')
if 'preload' not in php or 'chilly-hero' not in php: fails.append('functions.php does not strip hero preload')

# 2. Lazy-load ONLY on selector open: opening language picker loads widget
#    once, even when legacy select exists (legacy handler only sets cookie).
if 'loadChillyTranslate' not in js: fails.append('no loadChillyTranslate lazy loader')
open_picker = re.search(r'function openPicker.*?\n\t\}', js, re.S)
if not open_picker or 'loadChillyTranslate' not in open_picker.group(0):
    fails.append('openPicker(language) does not lazy-load Translate on selector open')
if "if(document.querySelector('.chilly-language-select'))return" in js:
    fails.append('lazy loader blocked when legacy select present (cookie-only, no translation)')

# 3. No empty visible translate box: hidden until widget renders, removed on error.
if 'chilly-translate-box' in js and 'hidden' not in js.split('chilly-translate-box')[0][-400:]:
    fails.append('translate box shown empty before widget renders')
if 'onerror' not in js: fails.append('translate script load failure not handled (empty box / failed request)')

# 4. Selection applies + persists + restores: googtrans cookie set by theme
#    (not only legacy), choice restored into pill/legacy select on load.
if 'googtrans' not in js: fails.append('theme never sets googtrans cookie')
if not re.search(r'restorePicker|chilly_language.*getItem|getItem\(.*chilly_language', js):
    fails.append('persisted language not restored on page load')

# 5. Fallback options carry language codes (ar/hi/zh-CN...), not display names,
#    so googtrans/legacy values are valid without the legacy select.
fb = re.search(r"language:\s*\{.*", js)
if fb and "['ar'" not in fb.group(0) and '["ar"' not in fb.group(0):
    fails.append('language fallback uses names not codes')

print('FAIL', fails) if fails else print('ALP-68 language lazy-translate PASS')
sys.exit(1 if fails else 0)
