"""Issue 216: guest reseller landing with join/apply/pricing path.

Red: /reseller/ guest saw only 'Reseller Dashboard' + dry-run banner +
DEMO notice + Sign in (reproduced staging 390+1440 light+dark
2026-12-20); no program/pricing/margin info, no apply control, and
/reseller/ vs /my-account/reseller/ distinction unexplained.
"""
import pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
P = ROOT / 'wp-content/plugins/chilly-premium-ui'
def read(p): return p.read_text() if p.exists() else ''
landing = read(P/'includes/reseller-landing.php')
main = read(P/'chilly-premium-ui.php')
short = read(P/'includes/shortcodes.php')
run = read(ROOT/'tests/run.py')
# Guest branch of the reseller shortcode must not be the old bare notice.
m = re.search(r"function cpui_sc_reseller_dashboard.*?add_shortcode\( 'chilly_premium_reseller_dashboard'", short, re.S)
guest_fn = m.group(0) if m else ''
checks = {
 'landing module exists': bool(landing),
 'module required': 'reseller-landing.php' in main,
 'shortcode guest uses landing': 'cpui_reseller_landing_html' in guest_fn,
 'old bare demo notice gone from guest branch': 'This preview contains DEMO figures only' not in guest_fn,
 'signed-in reseller demo dashboard kept': 'cpui_demo_dashboard' in guest_fn and "cpui_user_has_role_like( 'reseller' )" in guest_fn,
 'program heading': 'Reseller program' in landing,
 'how it works': 'How it works' in landing,
 'pricing and margin section': 'Pricing and margin' in landing,
 'prepaid wallet model': 'prepaid wallet' in landing.lower(),
 'own markup': 'your own markup' in landing.lower(),
 'no invented wholesale rate': not re.search(r'\d+\s*%\s*(discount|margin|off wholesale)', landing.lower()),
 'wholesale pricing after approval': 'after approval' in landing.lower(),
 'apply control mailto partners': 'mailto:partners@chilly.red' in landing and 'Apply' in landing,
 'join path my-account': "/my-account/" in landing,
 'canonical distinction account tools': '/my-account/reseller/' in landing and 'Already a reseller' in landing,
 'dry-run honest': 'dry-run' in landing.lower() and 'no live' in landing.lower(),
 'escaped urls': 'esc_url' in landing,
 'wired in tests/run.py': 'test_issue216_reseller_landing.py' in run,
}
fails=[k for k,v in checks.items() if not v]
for k,v in checks.items(): print(('PASS' if v else 'FAIL'),k)
if fails: print('issue216 FAIL:',fails); sys.exit(1)
print('issue216 reseller landing ok')
