#!/usr/bin/env python3
"""ALP-86: legacy SEO pages must render the uniform shell.

Root cause (QV 2026-12-18 05:42, staging): /esim-deals/ /regional-esim/
 /cheap-unlimited-esim/ /local-ip-esim/ are standalone legacy documents
(header.top, no data-theme, legacy footer policy slugs, no/legacy bottom
nav, broken empty-src logo on local-ip-esim) emitted before
template_redirect, so the theme output buffer never sees them. The guard
must buffer from plugins_loaded (scoped to those slugs, locale prefix
allowed) and rewrite only the shell: uniform header/footer/bottom-nav,
data-theme bootstrap + working toggle, working logo, legacy selects
preserved (currency/language stay functional, never dummy controls).
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
guards = (ROOT / "wp-content/plugins/chilly-premium-ui/includes/guards.php").read_text()
run = (ROOT / "tests/run.py").read_text()

fails = []
for needle, label in [
    ("cpui_guard_seo_uniform_shell", "SEO shell guard missing"),
    ("'plugins_loaded', 'cpui_guard_seo_uniform_shell', 0",
     "must buffer from plugins_loaded:0 (legacy exits before template_redirect)"),
    ("esim-deals", "slug esim-deals missing"),
    ("regional-esim", "slug regional-esim missing"),
    ("cheap-unlimited-esim", "slug cheap-unlimited-esim missing"),
    ("local-ip-esim", "slug local-ip-esim missing"),
    ('<header class="top">', "must stand down unless legacy header.top present"),
    ("chilly-header", "uniform header class missing"),
    ("chilly-red-logo-light.svg", "working theme logo missing"),
    ("chilly-red-logo-dark.svg", "dark logo variant missing"),
    ("data-theme-toggle", "working theme toggle missing"),
    ("chilly-theme", "theme persistence key missing"),
    ("terms-and-conditions", "uniform Terms slug missing"),
    ("refund-and-returns-policy", "uniform Refund slug missing"),
    ("privacy-policy", "uniform Privacy slug missing"),
    ("acceptable-use-policy", "uniform Acceptable Use slug missing"),
    ("chilly-site-footer", "uniform footer class missing"),
    ('class="chilly-bottom-nav"', "uniform bottom nav missing"),
    ("chilly-more-drawer", "More must open a real drawer, not be dummy"),
    ("<select", "legacy currency/language selects must be preserved"),
    ("ln.remove()", "JS-injected legacy bottom nav must be removed"),
    ("MutationObserver", "legacy nav re-injection must be observed/removed"),
    (".chilly-logo__img{max-width:104px", "mobile header must shrink to fit 390"),
    ("main p{color:#cbd5e1}", "dark intro/body text contrast"),
]:
    if needle not in guards:
        fails.append(label)
# Legacy shell pieces must be removed, not duplicated.
section = guards.split("ALP-86", 1)[-1]
for needle, label in [
    ("chilly-bottom-nav[\"\\']", "legacy #chilly-bottom-nav strip missing"),
    ("header class=", "legacy header replacement missing"),
]:
    if needle not in section:
        fails.append(label)
for bad in ("/terms/'", "/refund-policy/'"):
    if bad in section:
        fails.append(f"legacy policy slug must not be emitted: {bad}")
if "test_alp86_seo_uniform_shell" not in run:
    fails.append("test not wired into tests/run.py")

if fails:
    print("FAIL ALP-86: " + "; ".join(fails))
    sys.exit(1)
# --- Round 2 (QV 2026-12-18 07:42 FAIL-partial): header CONTROLS differed
# by template (home language-only select + USD/EN pills, no login/cart at
# 1440; SEO pages varying visible language/currency selects, /local-ip-esim/
# no language control) and bottom-nav styling differed at 390. The shell
# must render the one universal header component: same visible control set
# as home (patterns/header.php), legacy selects hidden functional sources.
home_header = (ROOT / "wp-content/themes/chilly-premium/patterns/header.php").read_text()
section = guards.split("ALP-86 legacy SEO pages", 1)[-1]
for token in ["chilly-pill chilly-currency-pill", "data-chilly-currency",
              "chilly-icon-btn chilly-theme-toggle", "data-theme-toggle",
              "chilly-pill chilly-lang-pill", "data-chilly-language",
              "chilly-icon-btn chilly-cart-link", "chilly-cart-count",
              "chilly-btn chilly-btn--primary chilly-login-btn",
              "chilly-logo__img", "chilly-nav__list",
              "chilly-bottom-nav__item", "data-chilly-menu-toggle"]:
    if token not in home_header:
        fails.append(f"home header token missing (test stale): {token}")
    if token not in section:
        fails.append(f"SEO shell missing universal control: {token}")
# Control order identical to home: currency, theme, language, cart, login.
order = [section.find(t) for t in ["data-chilly-currency", "data-theme-toggle",
         "data-chilly-language", "chilly-cart-link", "chilly-login-btn"]]
if -1 in order or order != sorted(order):
    fails.append(f"SEO header control order differs from home: {order}")
for needle, label in [
    ("flags/' . $locale_flag", "language pill flag must follow locale (round 3)"),
    ("esc_html( $locale_short )", "language pill code must follow locale (round 3)"),
    ("chilly-currency-code", "currency pill code span (home) missing"),
    ("chilly-icon-moon", "theme toggle moon icon missing"),
    ("chilly-icon-sun", "theme toggle sun icon missing"),
    ("display:none!important", "legacy selects must be hidden, not visible controls"),
    ("data-cpui-seo-language", "synthesised language source for /local-ip-esim/ missing"),
    ("chilly-picker-menu", "currency/language picker menu missing (pills must not be dummy)"),
    ("aria-haspopup", "picker pills need aria-haspopup"),
    ("dispatchEvent", "picker choice must drive legacy select change handler"),
    ("border-radius:22px", "floating pill bottom-nav styling (home) missing"),
    ("grid-template-columns:repeat(4", "bottom-nav 4-column grid (home) missing"),
    (".chilly-bottom-nav__item.is-active", "bottom-nav active styling missing"),
    ("/cart/'", "cart href missing"),
    ("/my-account/'", "login href missing"),
    ("/destinations/'", "nav destinations href missing"),
    ("/guides/'", "nav guides href missing"),
    ("/support/'", "nav support href missing"),
]:
    if needle not in section:
        fails.append(label)
for bad, label in [
    ("chilly-basket-btn", "legacy basket button must be replaced by universal cart link"),
    (".chilly-header__actions select{border", "visible legacy select styling must go"),
    (".chilly-header__actions select{max-width:62px", "visible legacy select mobile styling must go"),
]:
    if bad in section:
        fails.append(label)

if fails:
    print("FAIL ALP-86: " + "; ".join(fails))
    sys.exit(1)
print("PASS ALP-86 SEO pages uniform shell guard (round 2 universal controls)")

# --- Round 3 (QV 2026-12-18 08:52 FAIL items only): home visible header was
# NOT identical to SEO (legacy inline JS killCartLinks removes the universal
# cart anchor, legacy CSS hides Log in at all widths, duplicate hidden legacy
# .chilly-header-right set re-injected after one-shot clean, href order
# /my-account/ before /cart/); language pill stayed EN/US-flag/English aria
# after Espanol choice on SEO pages; home language choice lands on /es/
# legacy shell (no data-theme/universal controls).
main_js = (ROOT / "wp-content/themes/chilly-premium/assets/js/main.js").read_text()
# Home VISIBLE controls: header.php order + persistent guard restoring them.
home_order = [home_header.find(t) for t in ["data-chilly-currency", "data-theme-toggle",
              "data-chilly-language", "chilly-cart-link", "chilly-login-btn"]]
if -1 in home_order or home_order != sorted(home_order):
    fails.append(f"home header control order differs: {home_order}")
for needle, label in [
    ("ALP-86 round 3", "round-3 home guard marker missing in main.js"),
    ("ensureUniversalHeader", "persistent home header guard missing"),
    ("chilly-cart-link", "guard must restore removed universal cart link"),
    ("chilly-login-btn", "guard must restore hidden Log in"),
    ("max-width: 412px", "Log in hidden <=412 by design must be honoured"),
    ("inline-flex", "guard must force visible display on cart/login"),
    ("setInterval", "legacy re-injection needs interval guard, not one-shot"),
    ("syncLangFlag", "home language pill flag must sync with chosen language"),
    ("es:'es'", "flag map must include es->es.svg"),
    ("en:'us'", "flag map must include en->us.svg"),
]:
    if needle not in main_js:
        fails.append(label)
# Legacy duplicate set removal must be in the persistent path (observer/interval),
# not only the one-shot clean at load.
if main_js.count("ensureGuarded") < 5:
    fails.append("ensureUniversalHeader must run on load + observer/interval")
# SEO language pill reflects chosen language (server locale + JS sync).
for needle, label in [
    ("syncLangPill", "SEO shell JS must sync language pill after choice"),
    ("googtrans", "SEO pill sync must read googtrans cookie"),
    ("locale_code", "SEO shell must derive locale from URL prefix server-side"),
    ("locale_flag", "SEO pill flag must follow locale, not hardcoded US"),
    ("locale_label", "SEO pill aria-label must follow locale, not English"),
    ("'' === $path", "locale home (/es/) must get uniform shell too"),
]:
    if needle not in section:
        fails.append(label)
if "'flags/us.svg' ); ?>\" alt=\"\" width=\"20\" height=\"15\" loading=\"lazy\"><span>EN</span>" in section:
    fails.append("SEO pill still hardcoded EN/US")
if fails:
    print("FAIL ALP-86 round3: " + "; ".join(fails))
    sys.exit(1)
for needle, label in [
    ("chilly-loc-header", "locale home legacy header must be uniformised"),
    ("(?:top|chilly-loc-header)", "legacy header regex must cover SEO + locale home"),
]:
    if needle not in section:
        fails.append(label)
if fails:
    print("FAIL ALP-86 round3 follow-up: " + "; ".join(fails))
    sys.exit(1)
print("PASS ALP-86 round 3 home visible controls + language pill sync")

# --- Round 3 fix4 (QV 2026-12-18 10:00 FAIL-partial): token-only assertions
# let the locale-footer gap escape -- transform footer regex was
# '#<footer>.*?</footer>#is', which never matches the staging locale footer
# <footer class="chilly-loc-footer">, and no assertion covered the
# /local-ip-esim/ pill aria after Espanol. Functional fixture: extract the
# actual header/footer/bottom-nav patterns from guards.php, apply them to
# legacy locale-home + SEO fixtures, and execute the extracted pill-sync JS
# (node when available) against a local-ip state (googtrans=/en/es,
# synthesised code-valued select still selected=en).
import re as _re
import shutil as _shutil
import subprocess as _sp

def _php_pattern(var):
    m = _re.search(r"preg_replace\(\s*'#([^']+)#is',\s*\$" + var + r"\b", section)
    return m.group(1) if m else None

_header_pat = _php_pattern("header")
_footer_pat = _php_pattern("footer")
if not _header_pat:
    fails.append("functional: header preg_replace pattern not found in guards")
if not _footer_pat:
    fails.append("functional: footer preg_replace pattern not found in guards")
# Replacement markup the patterns install must be the uniform shell.
for _needle, _label in [
    ('<header class="chilly-header"', "functional: uniform header markup missing"),
    ('<footer class="chilly-site-footer">', "functional: uniform footer markup missing"),
    ('<nav class="chilly-bottom-nav"', "functional: uniform bottom-nav markup missing"),
    ('id="cpui-seo-theme-bootstrap"', "functional: data-theme bootstrap missing"),
    ("str_replace( '</body>', $bottom", "functional: bottom nav not inserted before </body>"),
]:
    if _needle not in section:
        fails.append(_label)

def _apply_shell(fixture, label):
    out = fixture
    if _header_pat:
        out, n = _re.subn(_header_pat, '<header class="chilly-header">UNIFORM-HEADER</header>',
                          out, count=1, flags=_re.I | _re.S)
        if n != 1:
            fails.append(f"functional {label}: legacy header not replaced (n={n})")
    if _footer_pat:
        out, n = _re.subn(_footer_pat, '<footer class="chilly-site-footer">UNIFORM-FOOTER</footer>',
                          out, count=1, flags=_re.I | _re.S)
        if n != 1:
            fails.append(f"functional {label}: legacy footer not replaced (n={n})")
    out = _re.sub(r'<nav\b[^>]*\bid=["\']chilly-bottom-nav["\'][^>]*>.*?</nav>', '',
                  out, flags=_re.I | _re.S)
    out = out.replace('</body>', '<nav class="chilly-bottom-nav">UNIFORM-BOTTOM</nav></body>')
    out = out.replace('</head>', '<script id="cpui-seo-theme-bootstrap">data-theme</script></head>')
    for _bad in ("chilly-loc-header", "chilly-loc-footer", 'class="top"',
                 'id="chilly-bottom-nav"', "/terms/"):
        if _bad in out:
            fails.append(f"functional {label}: legacy shell remains: {_bad}")
    for _good in ('class="chilly-header"', 'class="chilly-site-footer"',
                  'class="chilly-bottom-nav"', "cpui-seo-theme-bootstrap",
                  "PAGE-CONTENT"):
        if out.count(_good) != 1:
            fails.append(f"functional {label}: expected exactly one {_good}, got {out.count(_good)}")
    return out

_apply_shell(
    '<html><head><title>es</title></head><body>'
    '<header class="chilly-loc-header"><select class="chilly-currency-select">'
    '<option selected>USD</option></select>legacy</header>'
    '<main>PAGE-CONTENT</main>'
    '<footer class="chilly-loc-footer"><a href="/terms/">Terms</a></footer>'
    '</body></html>', "locale-home /es/")
_apply_shell(
    '<html><head><title>seo</title></head><body>'
    '<header class="top">legacy</header><main>PAGE-CONTENT</main>'
    '<footer><a href="/terms/">Terms</a></footer>'
    '<nav id="chilly-bottom-nav">legacy</nav></body></html>', "seo header.top")

# local-ip aria after Espanol: code arrives via googtrans/storage with no
# label; label must resolve from the synthesised select option (value es).
for _needle, _label in [
    ("if(code&&!label&&sel)", "aria: label lookup when code has no label missing"),
    ("String(o.value).toLowerCase()===String(code).toLowerCase()",
     "aria: option value match must be case-insensitive"),
    ('btn.setAttribute("aria-label","Change language ("+label+")")',
     "aria: syncLangPill must set aria-label from resolved label"),
]:
    if _needle not in section:
        fails.append(_label)
_node = _shutil.which("node")
if _node:
    _start = section.rfind("'", 0, section.find("var LANG_FLAGS="))
    _end = section.rfind("'", 0, section.find("function openMenu"))
    _chunk = section[_start:_end] if -1 < _start < _end else ""
    _lits = _re.findall(r"'((?:\\.|[^'\\])*)'", _chunk)
    _js = "".join(s.replace("\\'", "'").replace("\\\\", "\\") for s in _lits)
    _harness = (
        'var btn={attrs:{},span:{textContent:"EN"},img:{src:"/flags/us.svg"},'
        'querySelector:function(s){return s==="span"?this.span:this.img;},'
        'setAttribute:function(k,v){this.attrs[k]=v;}};'
        'var sel={selectedIndex:0,options:['
        '{value:"en",textContent:"English",selected:true},'
        '{value:"es",textContent:"Espa\\u00f1ol",selected:false}]};'
        'var document={cookie:"googtrans=/en/es",querySelector:function(s){'
        'return s==="[data-chilly-language]"?btn:sel;}};'
        'var location={pathname:"/local-ip-esim/"};'
        'var localStorage={getItem:function(){return null;}};'
        + _js +
        'syncLangPillFromState();'
        'console.log(JSON.stringify({aria:btn.attrs["aria-label"]||null,'
        'code:btn.span.textContent,flag:btn.img.src}));'
    )
    _r = _sp.run([_node, "-e", _harness], capture_output=True, text=True, timeout=30)
    if _r.returncode != 0:
        fails.append("aria functional: node harness failed: " + _r.stderr[-300:])
    elif '"aria":"Change language (Espa' not in _r.stdout or '"code":"ES"' not in _r.stdout \
            or "/flags/es.svg" not in _r.stdout:
        fails.append("aria functional: local-ip pill after Espanol wrong: " + _r.stdout.strip())
# fix5 header control height parity (QV round 4 residual): the shell CSS
# mirrors theme main.css but legacy locale documents load no theme assets,
# so the theme's global *{box-sizing:border-box} is absent there. Anchor
# controls (Log in, cart) then compute content-box: Log in min-height 44 +
# padding 20 + border 2 = 66px (vs 44 elsewhere), cart 38 + 2 = 40px (vs
# 38), header taller; button pills stay 38 (UA border-box). The injected
# shell CSS must scope border-box to the whole shell so heights match the
# universal shell on every legacy document, /es/ included.
_shell_css = guards.split('<style id="cpui-seo-shell">', 1)[-1].split("</style>", 1)[0]
_border_box_shell = bool(_re.search(
    r"\.chilly-header \*[^']*\{box-sizing:border-box\}", _shell_css))
def _rule_px(selector, prop):
    _m = _re.search(_re.escape(selector) + r"\{[^}]*" + prop + r":(\d+)px", _shell_css)
    return int(_m.group(1)) if _m else None
_login_min = _rule_px(".chilly-btn", "min-height")
_login_pad = _re.search(r"\.chilly-btn\{[^}]*padding:(\d+)px", _shell_css)
_login_pad = int(_login_pad.group(1)) if _login_pad else None
_cart_h = _rule_px(".chilly-icon-btn", "height")
_pill_min = _rule_px(".chilly-pill", "min-height")
if None in (_login_min, _login_pad, _cart_h, _pill_min):
    fails.append("parity: shell control metrics unparsable "
                 f"(login_min={_login_min} login_pad={_login_pad} cart={_cart_h} pill={_pill_min})")
else:
    _extra = 0 if _border_box_shell else 2 * _login_pad + 2
    _login_rendered = _login_min + _extra
    _cart_rendered = _cart_h + (0 if _border_box_shell else 2)
    if not _border_box_shell:
        fails.append("parity: shell CSS lacks scoped .chilly-header * "
                     "box-sizing:border-box (theme global absent on legacy docs)")
    if _login_rendered != 44:
        fails.append(f"parity: Log in rendered height {_login_rendered}px != universal 44px")
    if _cart_rendered != 38:
        fails.append(f"parity: cart rendered height {_cart_rendered}px != universal 38px")
    if _pill_min != 38:
        fails.append(f"parity: pill min-height {_pill_min}px != universal 38px")
if fails:
    print("FAIL ALP-86 fix5: " + "; ".join(fails))
    sys.exit(1)
print("PASS ALP-86 round3 fix4 functional locale shell + local-ip aria")
print("PASS ALP-86 fix5 header control height parity (login 44 / cart 38 / pill 38)")
