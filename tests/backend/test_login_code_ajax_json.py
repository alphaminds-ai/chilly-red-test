#!/usr/bin/env python3
"""#188 regression: login-code AJAX must return JSON, not no-JS wp_die/HTML.

Root cause: handle() on init had no AJAX guard, so FormData hidden fields
chilly_magic_request/chilly_code_verify triggered magic_request()/code_verify()
(wp_die plain text / redirect HTML) before wp_ajax_csl_* JSON handlers ran.
Also: login code must not appear in the email subject.
"""
import pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
SRC = ROOT / 'wp-content/plugins/chilly-social-login/chilly-social-login.php'
fails = []
if not SRC.exists():
    print('FAIL plugin not in repo:', SRC); sys.exit(1)
s = SRC.read_text()
m = re.search(r'function handle_inner\(\) \{(.*?)\n    \}', s, re.S)
body = m.group(1) if m else ''
guard = body.find('wp_doing_ajax')
first = min([i for i in (body.find('magic_request'), body.find('code_verify')) if i >= 0] or [-1])
if guard < 0 or (first >= 0 and guard > first):
    fails.append('handle_inner lacks wp_doing_ajax guard before no-JS handlers')
if 'csl_send_code' not in body or 'csl_verify_code' not in body:
    fails.append('handle_inner guard does not name csl AJAX actions')
for fn in ('ajax_send_code', 'ajax_verify_code'):
    seg = re.search(r'function %s\(\) \{(.*?)\n    \}' % fn, s, re.S)
    if not seg or 'wp_send_json_success' not in seg.group(1):
        fails.append(fn + ' missing wp_send_json_success')
subj = re.search(r"\$subject\s*=\s*([^;]+);", s)
if not subj or '$code' in subj.group(1):
    fails.append('login code still in email subject: ' + (subj.group(1) if subj else 'none'))
if fails:
    print('FAIL ' + '; '.join(fails)); sys.exit(1)
print('PASS login-code AJAX JSON guard + subject without code')
