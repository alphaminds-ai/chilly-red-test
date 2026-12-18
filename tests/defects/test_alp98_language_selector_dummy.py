"""ALP-98: language pill must not claim a language the page is not in.

Defect-hunter 2026-12-18 02:00: Espanol -> pill ES, html lang=en-US,
content English (65 languages, none translates). Repro 2026-12-18 05:23:
choosing Espanol now navigates to /es/ with Spanish content (also tl/ar/
zh-CN/qu/hi, and English switch-back works), BUT a stored chilly_language=es
on a fresh English page still renders pill ES with lang=en-US and English
content -- syncPickerInitial trusted localStorage over the actual page
language, a dummy control state (SPEC-037). Fix: language pill/select sync
from document.documentElement.lang (actual), never stored preference alone.
Google Translate stays lazy-load on language tap only (ALP-68).
Validators: qa-playwright + pentest-security + defect-hunter.
"""
import pathlib
import re

root = pathlib.Path(__file__).resolve().parents[2]
main_js = (root / "wp-content/themes/chilly-premium/assets/js/main.js").read_text()
run_py = (root / "tests/run.py").read_text()
fails = []

if "ALP-98" not in main_js:
    fails.append("main.js has no ALP-98 actual-language pill sync")
# Actual page language is the source of truth for the language pill.
if not re.search(r"document\.documentElement\.lang", main_js.split("syncPickerInitial")[1].split("syncPickerInitial();")[0] if "syncPickerInitial" in main_js else ""):
    fails.append("syncPickerInitial does not derive language from documentElement.lang")
# Stored preference alone must not set the language pill (dummy ES state).
if re.search(r"var current = stored \|\| \(kind === 'currency' \? 'USD' : 'en'\);", main_js):
    fails.append("syncPickerInitial still trusts stored language for pill (ALP-98)")
# Case-insensitive option match (zh-CN) + fil->tl route alias.
for needle in ("toLowerCase()", "'fil'", "'tl'"):
    if needle not in main_js:
        fails.append(f"ALP-98 language normalisation missing {needle}")
# No regression ALP-68: lazy Translate on tap only, googtrans, allowlist.
if main_js.count("translate.google.com/translate_a/element.js") != 1:
    fails.append("translate element.js must appear exactly once (lazy loader)")
for needle in ("googtrans", ".goog-te-combo", "loadGoogleTranslate"):
    if needle not in main_js:
        fails.append(f"ALP-68 translate path lost: {needle}")
if "item.innerHTML" in main_js:
    fails.append("picker item uses innerHTML (XSS surface)")
if "test_alp98_language_selector_dummy" not in run_py:
    fails.append("test_alp98_language_selector_dummy not wired in tests/run.py")

if fails:
    print("FAIL ALP-98 language selector dummy:", fails)
    raise SystemExit(1)
print("ALP-98 language selector dummy pass")
