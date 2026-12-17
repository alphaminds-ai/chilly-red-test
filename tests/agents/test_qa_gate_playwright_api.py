import pathlib, re, sys
r = pathlib.Path(__file__).parents[2]; fails = []
qa = (r / 'scripts/qa_gate.mjs').read_text()
# Regression: CI "browser is not a function" — gate must guard the Playwright
# API surface and never call/shadow a bare `browser` identifier.
if "typeof chromium.launch!=='function'" not in qa: fails.append('qa_gate missing chromium.launch API guard')
if re.search(r'(?<![\w.])browser\s*\(', qa): fails.append('qa_gate calls bare browser()')
if re.search(r'const browser\s*=', qa): fails.append('qa_gate shadows browser identifier')
if 'chromium.launch()' not in qa: fails.append('qa_gate missing chromium.launch()')
wrap = r / 'scripts/ci/qa-gate.sh'
if not wrap.exists(): fails.append('scripts/ci/qa-gate.sh missing')
elif 'node scripts/qa_gate.mjs' not in wrap.read_text(): fails.append('qa-gate.sh does not run qa_gate.mjs')

# Regression: CI webServer timeout with BASE_URL=test.chillyred.online +
# local PHP server — gate must target staging directly, no local webServer,
# and normalize wrong/live domains to staging instead of timing out.
ci=(r/'.github/workflows/ci.yml').read_text()
for bad in ('ci-runner','webServer','8765'):
    if bad in ci: fails.append('workflow contains '+bad)
    if any(bad in ln and not ln.strip().startswith('//') for ln in qa.splitlines()): fails.append('qa gate contains '+bad)
if 'normalizeQaBase' not in qa: fails.append('qa_gate missing normalizeQaBase staging guard')
if 'test.blackbyte.net' not in qa: fails.append('qa_gate missing staging default')
wrap_t=wrap.read_text() if wrap.exists() else ''
if 'test.blackbyte.net' not in wrap_t: fails.append('qa-gate.sh missing staging default')

print('FAIL', fails) if fails else print('qa gate playwright api pass')
sys.exit(1 if fails else 0)
