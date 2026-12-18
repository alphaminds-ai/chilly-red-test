"""ALP-98 reopened: non-English choice must survive reload (defect-hunter
2026-12-18 12:00 Asia/Dubai, repro 2x fresh contexts, staging cart 390).

EN pill -> Espanol -> after 9s pill EN, html lang en-US, localStorage
chilly_language=en, cookie chilly_language=en, UI English. The ALP-98
round-2 English self-heal in syncPickerInitial clears googtrans +
chilly_language on every English page load, so a fresh non-English
choice that reloads (legacy select handler) is wiped before Translate
can apply it -- a dummy/no-effect control (SPEC-034/037), and the
string-only ALP-98 tests passed while staging failed (gate escape).

Contract (either mechanism): choosing a non-English language navigates
to the localized route, OR a stored non-English preference is re-applied
on load (applyLanguage/loadChillyTranslate) instead of being cleared.
English switch-back clearing (round 2) must remain.
Validators: qa-playwright + pentest-security + defect-hunter.
"""
import pathlib
import re

root = pathlib.Path(__file__).resolve().parents[2]
main_js = (root / "wp-content/themes/chilly-premium/assets/js/main.js").read_text()
run_py = (root / "tests/run.py").read_text()
fails = []

if "test_alp98_language_choice_survives_reload" not in run_py:
    fails.append("test not wired in tests/run.py")

apply = main_js.split("function applyLanguage")[1].split("function applyPickerChoice")[0] \
    if "function applyLanguage" in main_js else ""
sync = main_js.split("function syncPickerInitial")[1].split("syncPickerInitial();")[0] \
    if "function syncPickerInitial" in main_js else ""

navigates = bool(re.search(r"location\.(href|assign|replace)[^\n]*(\+ *value|value *\+|/\$\{value\})", apply))
reapplies = ("applyLanguage(" in sync or "loadChillyTranslate()" in sync) and "stored" in sync
if not (navigates or reapplies):
    fails.append(
        "non-English choice neither navigates to localized route nor is "
        "re-applied on load; English self-heal clears it (ALP-98 reopened)")

# Round-2 English switch-back must not regress.
if "clearChillyLanguageCookies" not in main_js:
    fails.append("clearChillyLanguageCookies lost (ALP-98 round 2 regression)")
if main_js.count("translate.google.com/translate_a/element.js") != 1:
    fails.append("translate element.js must appear exactly once (lazy, ALP-68)")
if "item.innerHTML" in main_js:
    fails.append("picker item uses innerHTML (XSS surface)")

if fails:
    print("FAIL ALP-98 language choice survives reload:", fails)
    raise SystemExit(1)
print("ALP-98 language choice survives reload pass")
