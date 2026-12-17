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
print('FAIL', fails) if fails else print('qa gate playwright api pass')
sys.exit(1 if fails else 0)
