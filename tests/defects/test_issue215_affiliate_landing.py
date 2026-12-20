"""Issue 215: guest affiliate landing + social Soon explanation.
Red: /affiliate/ 301s guests to bare login wall; 12 Soon buttons disabled
(click handler unreachable), no nav/footer affiliate link."""
import pathlib, shutil, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
P = ROOT / 'wp-content/plugins/chilly-premium-ui'
def read(p): return p.read_text() if p.exists() else ''
landing = read(P/'includes/affiliate-landing.php')
main = read(P/'chilly-premium-ui.php')
short = read(P/'includes/shortcodes.php')
guards = read(P/'includes/guards.php')
js = read(P/'assets/js/cpui.js')
css = read(P/'assets/css/cpui.css')

def affiliate_counts_per_container():
    """Run cpui.js in Node against a minimal DOM and count affiliate
    links per drawer/footer container. Regression (defect-hunter PR
    #349): per-list dedupe appended a second Affiliate link into the
    secondary drawer list when the primary already had one, and could
    duplicate across multiple footer navs. Each container must end
    with exactly one affiliate link, in the primary list/nav."""
    node = shutil.which('node')
    if not node:
        return None
    harness = r'''
const fs = require('fs'), vm = require('vm');
const src = fs.readFileSync(process.argv[1], 'utf8');
class El {
  constructor(tag, cls, id, href) {
    this.tagName = tag.toUpperCase(); this.children = []; this.parent = null;
    this.className = cls || ''; this.id = id || ''; this.href = href || '';
    this.textContent = ''; this.style = { setProperty() {} }; this.attrs = {};
  }
  get classList() { const c = this.className.split(/\s+/).filter(Boolean);
    return { contains: (x) => c.includes(x) }; }
  appendChild(k) { k.parent = this; this.children.push(k); return k; }
  setAttribute(k, v) { this.attrs[k] = v; if (k === 'id') this.id = v; }
  getAttribute(k) { return k === 'id' ? (this.id || null) : (this.attrs[k] ?? null); }
  matchesOne(sel) {
    if (sel.startsWith('#')) return this.id === sel.slice(1);
    if (sel.startsWith('.')) return this.classList.contains(sel.slice(1));
    return this.tagName === sel.toUpperCase();
  }
  closest(sel) { let n = this;
    while (n) { if (sel.split(',').some((s) => n.matchesOne(s.trim()))) return n; n = n.parent; }
    return null; }
  descendants(out) { for (const k of this.children) { out.push(k); k.descendants(out); } return out; }
  querySelector(sel) {
    const m = sel.match(/^a\[href\$="([^"]+)"\]$/);
    return this.descendants([]).find((e) => m
      ? e.tagName === 'A' && e.href.endsWith(m[1]) : e.matchesOne(sel)) || null;
  }
}
function link(href) { return new El('a', '', '', href); }
function li(href) { const n = new El('li'); n.appendChild(link(href)); return n; }
function scenario(seoShell) {
  const drawer = new El('div', 'chilly-more-drawer', 'chilly-more-drawer');
  const primary = new El('ul', 'chilly-more-drawer__list');
  primary.appendChild(li('/destinations/'));
  if (seoShell) primary.appendChild(li('/affiliate/'));
  const secondary = new El('ul',
    'chilly-more-drawer__list chilly-more-drawer__list--secondary');
  secondary.appendChild(li('/my-account/')); secondary.appendChild(li('/cart/'));
  drawer.appendChild(primary); drawer.appendChild(secondary);
  const footer = new El('footer');
  const navA = new El('nav'); navA.appendChild(link('/terms-and-conditions/'));
  if (seoShell) navA.appendChild(link('/affiliate/'));
  const navB = new El('nav'); navB.appendChild(link('/privacy-policy/'));
  footer.appendChild(navA); footer.appendChild(navB);
  const targets = [primary, secondary, navA, navB];
  const document = {
    querySelectorAll: (sel) => sel.includes('chilly-more-drawer') ? targets : [],
    querySelector: () => null, getElementById: () => null,
    createElement: (t) => new El(t), createElementNS: (ns, t) => new El(t),
    addEventListener() {}, documentElement: new El('html'), body: new El('body'),
  };
  const window = { location: { pathname: '/' },
    localStorage: { getItem: () => null } };
  const ctx = vm.createContext({ window, document, console,
    MutationObserver: class { observe() {} disconnect() {} },
    setTimeout, navigator: {} });
  vm.runInContext(src, ctx);
  const count = (root) => root.descendants([])
    .filter((e) => e.tagName === 'A' && e.href.endsWith('/affiliate/')).length;
  return { drawer: count(drawer), footer: count(footer),
           secondary: count(secondary), primary: count(primary) };
}
console.log(JSON.stringify({ seo: scenario(true), bare: scenario(false) }));
'''
    r = subprocess.run([node, '-e', harness, str(P/'assets/js/cpui.js')],
                       capture_output=True, text=True, timeout=30)
    if r.returncode != 0:
        print('node harness failed:', r.stderr.strip()[:500])
        return None
    import json
    return json.loads(r.stdout.strip().splitlines()[-1])

counts = affiliate_counts_per_container()
print('affiliate link counts per container:', counts)
checks = {
 'landing module exists': bool(landing),
 'guest intercept before legacy redirect': "add_action( 'template_redirect', 'cpui_affiliate_guest_landing', -9999 )" in landing,
 'wp_redirect login-wall intercept': "add_filter( 'wp_redirect', 'cpui_affiliate_intercept_login_wall', -9999 )" in landing and 'my-account/affiliate' in landing,
 'soon init waits for DOM': 'DOMContentLoaded' in js and 'cpuiAffiliateSoonInit' in js,
 'guests only': 'is_user_logged_in()' in landing,
 'exact affiliate path': "'affiliate' === $path" in landing,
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
 'one affiliate link per drawer (seo shell)': bool(counts) and counts['seo']['drawer'] == 1,
 'one affiliate link per footer (seo shell)': bool(counts) and counts['seo']['footer'] == 1,
 'no affiliate link in secondary drawer list': bool(counts) and counts['seo']['secondary'] == 0 and counts['bare']['secondary'] == 0,
 'one affiliate link per drawer (bare)': bool(counts) and counts['bare']['drawer'] == 1 and counts['bare']['primary'] == 1,
 'one affiliate link per footer (bare)': bool(counts) and counts['bare']['footer'] == 1,
 'css label no wrap': '.csl-social-label' in css and 'white-space:nowrap' in css.replace(' ',''),
}
fails=[k for k,v in checks.items() if not v]
for k,v in checks.items(): print(('PASS' if v else 'FAIL'),k)
if fails: print('issue215 FAIL:',fails); sys.exit(1)
print('issue215 affiliate landing ok')
