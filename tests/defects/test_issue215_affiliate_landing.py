"""Issue 215: guest affiliate landing + social Soon explanation.
Red: /affiliate/ 301s guests to bare login wall; 12 Soon buttons disabled
(click handler unreachable), no nav/footer affiliate link."""
import pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
P = ROOT / 'wp-content/plugins/chilly-premium-ui'
def read(p): return p.read_text() if p.exists() else ''
landing = read(P/'includes/affiliate-landing.php')
main = read(P/'chilly-premium-ui.php')
short = read(P/'includes/shortcodes.php')
guards = read(P/'includes/guards.php')
js = read(P/'assets/js/cpui.js')
css = read(P/'assets/css/cpui.css')
checks = {
 'landing module exists': bool(landing),
 'guest intercept before legacy redirect': "add_action( 'template_redirect', 'cpui_affiliate_guest_landing', 0 )" in landing,
 'guests only': 'is_user_logged_in()' in landing,
 'exact affiliate path': "'affiliate' !== $path" in landing,
 'terms 10pct commission': '10% commission' in landing,
 'terms 10pct coupon': '10% coupon' in landing,
 'terms 30-day attribution': '30-day' in landing,
 'join path my-account': "/my-account/" in landing and 'Join' in landing,
 'how it works': 'How it works' in landing,
 'no payout promise': 'no payout is submitted' in landing.lower() or 'payouts are managed' in landing,
 'module required': 'affiliate-landing.php' in main,
 'shortcode guest uses landing': 'cpui_affiliate_landing_html' in short,
 'seo footer affiliate link': guards.count("/affiliate/") >= 2,
 'js enables soon buttons': 'data-csl-soon' in js and 'disabled = false' in js,
 'js soon message textContent': 'login is coming soon' in js and 'textContent' in js,
 'js footer affiliate link': 'cpui-affiliate-link' in js,
 'css label no wrap': '.csl-social-label' in css and 'white-space:nowrap' in css.replace(' ',''),
}
fails=[k for k,v in checks.items() if not v]
for k,v in checks.items(): print(('PASS' if v else 'FAIL'),k)
if fails: print('issue215 FAIL:',fails); sys.exit(1)
print('issue215 affiliate landing ok')
