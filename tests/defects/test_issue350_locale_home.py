#!/usr/bin/env python3
"""Issue #350: German home /de/ stripped + DE->English revert fails.

Staging repro 2026-12-20 (fresh contexts, 1440): EN home has search,
destination cards and prices; /de/ is a legacy locale document with
translated hero + 4 eSIM links only -- zero cards, prices or search,
and the universal-shell nav stays English. Picker flow EN -> Deutsch
lands /de/; Deutsch -> English stays /de/ German after 6s (direct
goto / restores EN).

Root causes in the ALP-86 uniform-shell transform (guards.php):
1. The shell only rewrites header/footer/bottom-nav; the locale-home
   body never gains the destination cards/prices/search the English
   home derives live from published products/categories.
2. The shell picker JS treats code-valued language options as
   googtrans + location.reload(), so choosing English on a
   locale-prefixed path reloads the same locale document forever.

Contract: locale home (single locale segment, non-English) gains a
search form and destination cards with live from-prices derived via
cpui_destination_categories()/cpui_category_from_prices() (nothing
hardcoded), nav labels translated for known locales, synthesised
language select marks the current locale selected, and the shell
picker navigates locale paths properly: English strips the locale
prefix, another locale swaps it, non-locale paths keep the existing
googtrans+reload behaviour. Behavioural regression below extracts
the exact cpuiLocaleTarget JS from guards.php and runs it in node.
Live retest is validator-owned.
"""
import pathlib, re, shutil, subprocess, sys, tempfile
root = pathlib.Path(__file__).resolve().parents[2]
fails = []
def need(path, needles):
    p = root / path
    if not p.exists():
        fails.append(f"{path} missing"); return ""
    t = p.read_text()
    for n in needles:
        if n not in t: fails.append(f"{path} missing: {n}")
    return t

guards = need("wp-content/plugins/chilly-premium-ui/includes/guards.php", [
    "Issue #350",
    "cpui_guard_locale_home_section",
    "cpui_destination_categories",
    "cpui_category_from_prices",
    "cpui-locale-home",
    "cpui-dest-card",
    "chilly-locale-search",
    # Translated nav/search labels for the reported locale.
    "Reiseziele",
    "Anmelden",
    "eSIMs suchen",
    # Picker navigation helper + wiring.
    "function cpuiLocaleTarget",
    "cpuiLocaleTarget(location.pathname,o.value)",
    # Validator round (defect/pentest/qa FAILs at 8d14f0d): literal
    # insertion so $ prices survive, /fil/ server locale detection.
    "preg_replace_callback( '#</main>#i'",
    "(?:fil|[a-z]{2}(?:-[a-z]{2})?)",
])
# preg_replace replacement string mangles $3.50 -> .50 (backreference).
if "preg_replace( '#</main>#i', $locale_section" in guards:
    fails.append("locale section inserted via preg_replace replacement string ($ price corruption)")
# fil must be recognised by BOTH server regexes (buffer gate + transform).
if guards.count("(?:fil|[a-z]{2}(?:-[a-z]{2})?)") < 2:
    fails.append("fil locale regex missing from a server-side detection site")

# Behavioural: extract cpuiLocaleTarget from the PHP-concatenated JS
# string and run it in node against locale/non-locale paths.
if guards and shutil.which("node"):
    lines = guards.splitlines()
    start = next((i for i, l in enumerate(lines) if "function cpuiLocaleTarget" in l), None)
    if start is None:
        fails.append("cpuiLocaleTarget not found for extraction")
    else:
        chunk = []
        for l in lines[start:start + 8]:
            m = re.search(r"'(.*)'\s*$", l.strip().rstrip(".").strip()) or re.search(r"'(.*)'", l)
            if m:
                chunk.append(m.group(1).replace("\\'", "'"))
            if "return null;}" in l:
                break
        js = "\n".join(chunk) + """
const cases = [
  ["/de/", "en", "/"],
  ["/de/all-destinations/", "en", "/all-destinations/"],
  ["/de/", "fr", "/fr/"],
  ["/de/destination/japan/", "es", "/es/destination/japan/"],
  ["/de/", "de", null],
  ["/de/", "zh-CN", "/zh-cn/"],
  ["/es/", "tl", "/fil/"],
  ["/", "en", null],
  ["/guides/some-article/", "en", null],
  ["/esim-deals/", "en", null],
  ["/cart/", "de", null],
  // Open redirect: remainder must collapse to exactly one slash.
  ["/de//evil.example/phish", "en", "/evil.example/phish"],
  ["/de/\\\\/evil.example", "en", "/evil.example"],
  ["/de//evil.example", "fr", "/fr/evil.example"],
  // fil is a real locale prefix (tl maps to it).
  ["/fil/", "en", "/"],
  ["/fil/", "de", "/de/"],
  ["/fil/destination/japan/", "en", "/destination/japan/"],
];
let bad = 0;
for (const [p, v, want] of cases) {
  const got = cpuiLocaleTarget(p, v);
  if (got !== want) { console.log("FAIL", p, v, "got", got, "want", want); bad++; }
}
process.exit(bad ? 1 : 0);
"""
        with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as f:
            f.write(js); tmp = f.name
        r = subprocess.run(["node", tmp], capture_output=True, text=True)
        if r.returncode:
            fails.append("cpuiLocaleTarget behaviour: " + (r.stdout + r.stderr)[-600:])
elif guards:
    fails.append("node unavailable for cpuiLocaleTarget behaviour")

if fails:
    print("FAIL issue350_locale_home")
    for f in fails: print(" -", f)
    sys.exit(1)
print("PASS issue350_locale_home")
