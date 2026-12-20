#!/usr/bin/env python3
"""Issue #181 (ALP-98 residual): chosen language must persist on
cart/checkout. Middleware hunt 2026-12-18: Espanol home docLang=es,
then /cart/ and /checkout/ revert docLang=en-US EN pill English body;
cart choice itself had no effect after 9s. Root cause: those pages are
server-English (no /es/ route target), and syncPickerInitial's English
self-heal cleared the intentional chilly_language/googtrans cookies
and forced en before Translate could restore the chosen language.

Contract: intentional intent = stored non-en code AND matching
chilly_language/googtrans cookie AND no chilly_language=en cookie
(English switch-back sets en + clears, ALP-98 round 2, preserved).
Intent on an English-actual page restores via applyLanguage(intent)
and pill syncs to it; stale cookies with stored en/absent still clear.
Fresh English page (no intent) never loads Translate (ALP-68 lazy).
Validators: qa-playwright + defect-hunter.
"""
import json
import pathlib
import re
import subprocess

root = pathlib.Path(__file__).resolve().parents[2]
main_js = (root / "wp-content/themes/chilly-premium/assets/js/main.js").read_text()
run_py = (root / "tests/run.py").read_text()
fails = []

if "test_issue181_language_persistence" not in run_py:
    fails.append("test_issue181_language_persistence not wired in tests/run.py")

m = re.search(r"\tfunction chillyStoredLanguageIntent\(stored, cookie\) \{.*?\n\t\}\n", main_js, re.S)
if not m:
    fails.append("chillyStoredLanguageIntent helper missing (issue #181)")
else:
    cases = [
        # [stored, cookie, expected]
        ["es", "chilly_language=es; googtrans=/en/es", "es"],
        ["es", "chilly_language=es; chilly_language=es", "es"],
        ["zh-CN", "chilly_language=zh-CN", "zh-CN"],
        ["es", "googtrans=/en/es", "es"],
        # English switch-back: en cookie wins, stale es must not revive.
        ["es", "chilly_language=en; chilly_language=es; googtrans=/en/es", None],
        ["en", "chilly_language=es; googtrans=/en/es", None],
        [None, "chilly_language=es; googtrans=/en/es", None],
        ["es", "", None],
        ["es", "chilly_language=fr", None],
        ["x;evil", "chilly_language=x;evil", None],
        ["ES", "chilly_language=ES", None],
        # Malformed percent-encoding must not throw URIError (defect
        # hunt PR325): raw value never matches, other cookies still read.
        ["es", "chilly_language=%", None],
        ["es", "chilly_language=%zz; googtrans=/en/es", "es"],
        ["es", "chilly_language=%E0%A4%A; chilly_language=es", "es"],
        ["es", "chilly_language=%65%73", "es"],
        ["es", "chilly_language=%65n; googtrans=/en/es", None],
        # googtrans exact boundary: prefix/name/value lookalikes no intent.
        ["es", "googtrans=/en/est", None],
        ["es", "googtrans=/en/es-ES", None],
        ["zh", "googtrans=/en/zh-CN", None],
        ["es", "xgoogtrans=/en/es", None],
        ["es", "foo=googtrans=/en/es", None],
        ["es", "a=1; googtrans=/en/es; b=2", "es"],
        ["es", "googtrans=/en/es;", "es"],
        ["zh-CN", "googtrans=/en/zh-CN", "zh-CN"],
        ["es", "a=1;googtrans=/en/es", "es"],
    ]
    harness = m.group(0) + f"""
const cases={json.dumps(cases)};
console.log(JSON.stringify(cases.map(c=>chillyStoredLanguageIntent(c[0],c[1]))));
"""
    r = subprocess.run(["node", "-e", harness], capture_output=True, text=True)
    if r.returncode:
        fails.append("node harness failed: " + (r.stderr or r.stdout)[-400:])
    else:
        got = json.loads(r.stdout)
        want = [c[2] for c in cases]
        if got != want:
            fails.append(f"intent cases got {got} want {want}")

sync = main_js.split("function syncPickerInitial")[1].split("syncPickerInitial();")[0] \
    if "function syncPickerInitial" in main_js else ""
if "chillyStoredLanguageIntent(stored, document.cookie)" not in sync:
    fails.append("syncPickerInitial does not check stored language intent")
if "applyLanguage(intent)" not in sync:
    fails.append("syncPickerInitial does not restore intent via applyLanguage")
# Round-2 self-heal preserved for non-intent English pages.
if "clearChillyLanguageCookies()" not in sync:
    fails.append("English stale-cookie self-heal removed (ALP-98 round 2)")
# ALP-68 preserved: one lazy loader URL, no innerHTML picker items.
if main_js.count("translate.google.com/translate_a/element.js") != 1:
    fails.append("translate element.js must appear exactly once (lazy loader)")
if "item.innerHTML" in main_js:
    fails.append("picker item uses innerHTML (XSS surface)")


# --- Fix slice 2026-12-20 (qa FAIL 7878904920): picker labels in Spanish ---
# Google Translate re-translated the picker menu itself: English item was
# labelled "Espanol" (duplicate, 0/4 combos), one item garbled. Picker menu
# must be excluded from translation and language labels must be canonical
# native names by code, never already-translated legacy-select text.
open_picker = main_js.split("function openPicker")[1].split("function restorePicker")[0] \
    if "function openPicker" in main_js else ""
if "notranslate" not in open_picker:
    fails.append("picker menu not excluded from Google Translate (notranslate missing)")
if "translate', 'no'" not in open_picker and 'translate", "no"' not in open_picker:
    fails.append("picker menu missing translate=no")
if "function chillyLanguageLabel" not in main_js:
    fails.append("chillyLanguageLabel canonical-label helper missing")
else:
    m2 = re.search(r"\tfunction chillyLanguageLabel\(value, fallbackLabel\) \{.*?\n\t\}\n", main_js, re.S)
    if not m2:
        fails.append("chillyLanguageLabel helper not extractable")
    else:
        # Extract PICKERS fallback pairs from source for the harness.
        fb = re.search(r"language: \{[^}]*fallback: (\[\[.*?\]\]) \}", main_js, re.S)
        harness = "var PICKERS={language:{fallback:" + fb.group(1) + "}};\n" + m2.group(0) + """
const cases=[["en","Espa\u00f1ol"],["es","English"],["fr","garbled"],["xx","Custom"],["en",""]];
console.log(JSON.stringify(cases.map(c=>chillyLanguageLabel(c[0],c[1]))));
"""
        r = subprocess.run(["node", "-e", harness], capture_output=True, text=True)
        if r.returncode:
            fails.append("label harness failed: " + (r.stderr or r.stdout)[-400:])
        else:
            got = json.loads(r.stdout)
            want = ["English", "Espa\u00f1ol", "Fran\u00e7ais", "Custom", "English"]
            if got != want:
                fails.append(f"canonical label cases got {got} want {want}")
picker_opts = main_js.split("function pickerOptions")[1].split("function closePickers")[0] \
    if "function pickerOptions" in main_js else ""
if "chillyLanguageLabel(o.value" not in picker_opts:
    fails.append("pickerOptions does not canonicalise legacy language labels")

if fails:
    print("FAIL issue181 language persistence:", fails)
    raise SystemExit(1)
print("issue181 language persistence pass")
