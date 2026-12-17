#!/usr/bin/env python3
"""ALP-68: EN pill must open a language menu and lazy-load Google Translate
only on selector open. Root cause on staging: deployed main.js had no picker,
the legacy .chilly-language-select is hidden with no handler anywhere, and the
Translate guard early-returned when that select existed (picker
stopPropagation would also block the delegated handler). Choosing a language
must therefore drive Translate itself (googtrans cookie + .goog-te-combo),
persist the language *code*, and update the pill from the code, not label."""
import pathlib, re, sys
root = pathlib.Path(__file__).parents[2]
js = (root / 'wp-content/themes/chilly-premium/assets/js/main.js').read_text()
fails = []

# Lazy-load: loader exists, fixed https URL inside it, called from openPicker
# for language only -- never at page load.
if 'function loadGoogleTranslate' not in js:
    fails.append('no loadGoogleTranslate loader')
if "if (kind === 'language') loadGoogleTranslate();" not in js:
    fails.append('openPicker does not lazy-load Translate on language open')
# The translate script URL must appear exactly once (inside the loader), so
# nothing loads it eagerly on page load.
if js.count('translate.google.com/translate_a/element.js') != 1:
    fails.append('translate element.js URL must appear exactly once (lazy loader)')
# No early return just because the handler-less legacy select exists.
if "if(document.querySelector('.chilly-language-select'))return" in js:
    fails.append('translate guard still early-returns when legacy select exists')
# Guard clean() must not delete the lazily-loaded translate script; it may
# strip eager legacy Translate only before the selector ever opened.
if "if(!window.__chillyTranslateLoaded)document.querySelectorAll('script[src*=\"translate.google.com\"]')" not in js:
    fails.append('clean() does not guard translate-script removal on lazy-load flag')

# Applying a choice actually translates + persists code.
for token in ['googtrans', '.goog-te-combo', 'documentElement.lang']:
    if token not in js:
        fails.append(f'apply choice missing {token}')
# Pill label from code (EN/AR/HI), not first 2 chars of native label.
if 'label.slice(0, 2)' in js:
    fails.append('pill label still derived from native label slice')
if "value.split('-')[0].toUpperCase()" not in js:
    fails.append('pill label not derived from language code')
# Fallback options are code/label pairs (legacy select may be removed).
for pair in ["['en','English']", "['ar','العربية']", "['zh-CN','简体中文']"]:
    if pair not in js:
        fails.append(f'fallback missing code/label pair {pair}')
# Security: code validated before cookie/combo use; labels via textContent.
if not re.search(r'/\^\[a-z\]\{2,3\}\(-\[A-Z\]\{2\}\)\?\$/', js):
    fails.append('language code not allowlist-validated')
if 'item.innerHTML' in js:
    fails.append('picker item uses innerHTML (XSS surface)')

print('FAIL', fails) if fails else print('ALP-68 language selector PASS')
sys.exit(1 if fails else 0)
