"""ALP-98 round 2: English switch-back must have a lasting effect.

QV 2026-12-18 06:20 FAIL 4/4: Espanol -> English returns to / en-US with
pill EN, but ~7s later the page re-translates to Spanish (lang=es, pill ES,
picker aria-checked Espanol, select es) because cookies persist:
chilly_language=es AND =en (duplicate paths/domains) plus googtrans=/en/es.
English is a no-lasting-effect control (SPEC-037).

Fix contract: on English switch (picker choice, a[data-chilly-lang=en]
click, and English page load with stale cookies) clear googtrans +
chilly_language on every path/domain variant used, re-set only
chilly_language=en path=/, sync localStorage/select/pill/flag/picker
aria-checked to en, never load Translate for English, and strip eager
legacy Translate scripts while the picker has not lazy-loaded it.
Retest waits >=10s after switch-back (Playwright smoke, evidence dir).
Validators: qa-playwright + pentest-security + defect-hunter.
"""
import json
import pathlib
import re
import subprocess

root = pathlib.Path(__file__).resolve().parents[2]
main_js = (root / "wp-content/themes/chilly-premium/assets/js/main.js").read_text()
run_py = (root / "tests/run.py").read_text()
fails = []

if "test_alp98_english_switchback" not in run_py:
    fails.append("test_alp98_english_switchback not wired in tests/run.py")
if "clearChillyLanguageCookies" not in main_js:
    fails.append("main.js has no clearChillyLanguageCookies (ALP-98 round 2)")

# Behavioural harness: run the extracted clearing function in node with
# stubbed document/location and inspect every cookie write.
m = re.search(r"\tfunction clearChillyLanguageCookies\(\) \{.*?\n\t\}\n", main_js, re.S)
if not m:
    fails.append("clearChillyLanguageCookies function not extractable")
else:
    harness = """
const writes=[];
const document={cookie:''};
Object.defineProperty(document,'cookie',{get(){return 'googtrans=/en/es; chilly_language=es; chilly_language=en';},
  set(v){writes.push(v);}});
const window={location:{hostname:'test.blackbyte.net',pathname:'/'}};
const location=window.location;
const PICKERS={language:{fallback:[['en','English'],['es','Espanol'],['fr','Francais']]}};
""" + m.group(0) + """
clearChillyLanguageCookies();
console.log(JSON.stringify(writes));
"""
    r = subprocess.run(["node", "-e", harness], capture_output=True, text=True)
    if r.returncode:
        fails.append("node harness failed: " + (r.stderr or r.stdout)[-400:])
    else:
        writes = json.loads(r.stdout)
        for name in ("googtrans", "chilly_language"):
            exp = [w for w in writes if w.startswith(name + "=;") or w.startswith(name + "= ;")]
            if not exp:
                fails.append(f"{name} never expired")
                continue
            for needle in ("max-age=0", "expires=Thu, 01 Jan 1970"):
                if not any(needle in w for w in exp):
                    fails.append(f"{name} expiry missing {needle}")
            for path in ("path=/;", "path=/es/;", "path=/es;", "path=/fr/;", "path=/fr;"):
                if not any(path in w for w in exp):
                    fails.append(f"{name} not cleared on {path}")
            for dom in ("domain=test.blackbyte.net", "domain=.test.blackbyte.net",
                        "domain=blackbyte.net", "domain=.blackbyte.net"):
                if not any(dom in w for w in exp):
                    fails.append(f"{name} not cleared on {dom}")
            if not any("domain=" not in w for w in exp):
                fails.append(f"{name} host-only variant not cleared")
        # Exactly one surviving language cookie: chilly_language=en path=/.
        live = [w for w in writes if w.startswith("chilly_language=en")]
        if len(live) != 1 or "path=/;" not in live[0] or "max-age=0" in live[0]:
            fails.append(f"chilly_language=en re-set wrong: {live}")
        if any(w.startswith("googtrans=/en/") for w in writes):
            fails.append("clearing must not re-set googtrans")

# English choice must clear, not set googtrans=/en/en or load Translate.
apply = main_js.split("function applyLanguage")[1].split("function applyPickerChoice")[0] \
    if "function applyLanguage" in main_js else ""
if "value === 'en'" not in apply or "clearChillyLanguageCookies()" not in apply:
    fails.append("applyLanguage('en') does not clear cookies")
# English flag-link switch-back clears before navigation (capture phase).
_link = main_js.split("closest('a[data-chilly-lang=\"en\"]')")[1][:400] if "closest('a[data-chilly-lang=" in main_js else ""
if "clearChillyLanguageCookies()" not in _link or "}, true);" not in _link:
    fails.append("English link click does not clear cookies before navigation")
# English page load with stale cookies self-heals + syncs every control.
sync = main_js.split("function syncPickerInitial")[1].split("syncPickerInitial();")[0] \
    if "function syncPickerInitial" in main_js else ""
for needle in ("actual === 'en'", "clearChillyLanguageCookies()",
               "localStorage.setItem('chilly_language', 'en')",
               ".chilly-lang-btn", "Language: English"):
    if needle not in sync:
        fails.append(f"syncPickerInitial English sync missing {needle}")
# Picker aria-checked derives from actual page language, not stale select.
picker = main_js.split("function openPicker")[1].split("function restorePicker")[0] \
    if "function openPicker" in main_js else ""
if "document.documentElement.lang" not in picker:
    fails.append("openPicker aria-checked does not derive from actual lang")
# Eager legacy Translate stripped until picker lazy-loads it (ALP-68 kept).
if "translate.googleapis.com" not in main_js:
    fails.append("legacy Translate script strip missing googleapis host")
if main_js.count("translate.google.com/translate_a/element.js") != 1:
    fails.append("translate element.js must appear exactly once (lazy loader)")
if "item.innerHTML" in main_js:
    fails.append("picker item uses innerHTML (XSS surface)")

if fails:
    print("FAIL ALP-98 English switch-back:", fails)
    raise SystemExit(1)
print("ALP-98 English switch-back pass")
