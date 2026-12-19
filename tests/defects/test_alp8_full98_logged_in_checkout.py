#!/usr/bin/env python3
"""ALP-8 (#91) full 98 matrix + logged-in checkout regression.

2026-12-17 evidence (docs/QA-ALP7-ALP8-2026-12-17.md): 7 widths x
light/dark x 7 pages = 98/98 guest pass; logged-in checkout NOT covered
(no throwaway account). Since then scripts/qa_gate.mjs shrank to 34
guest cells (6 pages, full set only at 390/1440) and QA_TEST_USER/
QA_TEST_PASS were only read for a SKIP log line, never used to log in.
This test fails if the full-98 rerun mode or the logged-in checkout
path disappears again. No credentials in code: env/secret only.
"""
import pathlib, re, sys
root = pathlib.Path(__file__).parents[2]
gate = (root / 'scripts/qa_gate.mjs').read_text()
fails = []

m = re.search(r"FULL_MATRIX_PAGES=\[([^\]]+)\]", gate)
pages = re.findall(r"'([^']+)'", m.group(1)) if m else []
expected = ['/', '/destinations/', '/cart/', '/checkout/',
            '/my-account/', '/support/', '/my-esims/']
if pages != expected:
    fails.append(f'FULL_MATRIX_PAGES {pages} != ALP-8 7 pages {expected}')
widths = [320, 360, 390, 412, 768, 1024, 1440]
if len(pages) * len(widths) * 2 != 98:
    fails.append(f'matrix cells {len(pages)}x{len(widths)}x2 != 98')
if "QA_FULL_MATRIX" not in gate:
    fails.append('QA_FULL_MATRIX rerun mode missing')
if not re.search(r"fullMatrix\?pages:", gate):
    fails.append('full-matrix mode must run every page at every width')
# Default (per-PR) page set unchanged: destination detail stays covered.
if "'/destination/united-arab-emirates/'" not in gate:
    fails.append('default gate lost destination-detail page')
# Logged-in checkout: credentials actually used, never hardcoded.
if 'fill(user)' not in gate or 'fill(pass)' not in gate:
    fails.append('QA_TEST_USER/QA_TEST_PASS only read for SKIP log, never used')
if 'QA_STORAGE_STATE' not in gate:
    fails.append('QA_STORAGE_STATE (email-code login session) support missing')
if 'QA_REQUIRE_LOGGED_IN' not in gate:
    fails.append('QA_REQUIRE_LOGGED_IN fail-closed switch missing')
if 'logged-in-checkout' not in gate:
    fails.append('logged-in checkout cell missing')
if re.search(r"(password|passwd)\s*[:=]\s*['\"][^'\"]+['\"]", gate, re.I):
    fails.append('hardcoded password literal in qa_gate.mjs')
if 'place-order' in gate or 'place_order' in gate:
    fails.append('qa_gate must never place an order (dry-run ON)')
# Pentest (#323): credentials/storage state only to test.blackbyte.net,
# checked on base and after redirects; PII/authenticated screenshots
# dropped (never into public-repo artifacts), other shots mask fields.
_allow = re.search(r"CREDENTIAL_HOST_ALLOWLIST=\[([^\]]*)\]", gate)
if not _allow or re.findall(r"'([^']+)'", _allow.group(1)) != ['test.blackbyte.net']:
    fails.append('credential host allowlist must be exactly [test.blackbyte.net]')
if 'credentialHostAllowed(base)' not in gate or 'credentialHostAllowed(page.url())' not in gate:
    fails.append('credential host must be checked on base and after redirects')
if 'SCREENSHOT-DROPPED-PII' not in gate or 'logged-in-checkout-390.png' in gate:
    fails.append('logged-in/PII screenshots must be dropped, not artifacted')
if "mask:[page.locator('input,textarea,select')]" not in gate:
    fails.append('remaining fail screenshots must mask form fields')
if gate.count('page.screenshot(') != 1:
    fails.append('only screenshotPiiSafe may call page.screenshot')

print('FAIL', fails) if fails else print('alp8 full98+logged-in PASS (98 cells, env-only creds, no order)')
sys.exit(1 if fails else 0)
