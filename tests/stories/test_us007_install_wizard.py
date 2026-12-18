#!/usr/bin/env python3
"""ALP-105 / US-007: QR + manual SM-DP+ code, iOS/Android install wizard.

T-E2E-US007-01 owner sees QR + manual code + iOS/Android wizard
T-SEC-US007-02 non-owner/guest denied, no payload leak
T-API-US007-03 supplier QR unavailable -> honest state, no fabricated code
T-QA-US007-04  mobile/desktop light/dark (Playwright evidence, live lane)

Static + node-harness checks (CI-safe, no network, no secrets).
"""
import pathlib, re, subprocess, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
PLUG = ROOT / "wp-content/plugins/chilly-premium-ui"
fails = []

def check(cond, msg):
    if not cond:
        fails.append(msg)

php_path = PLUG / "includes/install-wizard.php"
check(php_path.exists(), "includes/install-wizard.php missing")
php = php_path.read_text() if php_path.exists() else ""
main = (PLUG / "chilly-premium-ui.php").read_text()
js = (PLUG / "assets/js/cpui.js").read_text()
css = (PLUG / "assets/css/cpui.css").read_text()

# Wiring + native WooCommerce My Account endpoint (native first).
check("includes/install-wizard.php" in main, "install-wizard not required by plugin main")
check("woocommerce_get_query_vars" in php and "esim-install" in php,
      "native Woo My Account endpoint esim-install not registered")
check("woocommerce_account_menu_items" in php, "My Account menu item missing")
check("add_shortcode( 'chilly_esim_install'" in php, "shortcode chilly_esim_install missing")

# T-SEC-US007-02: ownership gate before any payload is read/rendered.
check("is_user_logged_in()" in php, "guest gate missing")
check("get_customer_id()" in php and "get_current_user_id()" in php,
      "order ownership check missing")
check("manage_woocommerce" in php, "admin capability path missing")
# Payload only from server-side order meta, never from request params.
check("_chilly_esim_install" in php, "server-side order-meta payload source missing")
for bad in ("$_GET['smdp", '$_GET["smdp', "$_REQUEST['activation", "$_POST['activation"):
    check(bad not in php, f"payload must never come from request: {bad}")
check("nocache_headers" in php, "no-cache headers missing for install payload page")

# T-API-US007-03: honest unavailable, validation, no fabricated real code.
check("cpui_install_unavailable" in php, "honest unavailable state missing")
check("preg_match" in php and "smdp" in php.lower(), "SM-DP+ format validation missing")
check("DEMO" in php and "demo.invalid" in php,
      "dry-run demo payload must be labelled DEMO on a .invalid host")
check("cpui_dry_run" in php, "demo payload must be gated on dry-run option")

# T-E2E-US007-01: QR + manual code + iOS/Android wizard + copy controls.
for token in ("data-cpui-qr", "SM-DP+", "data-cpui-copy", "iOS", "Android",
              "LPA:1$", "iccid", "data-cpui-install-tab"):
    check(token in php, f"wizard missing: {token}")
check("esc_html" in php and "esc_attr" in php, "output escaping missing")
# QR rendered locally only: no external QR service may receive the code.
for svc in ("api.qrserver", "chart.googleapis", "quickchart", "qrcode.tec-it"):
    check(svc not in php and svc not in js, f"external QR service leaks code: {svc}")
check("cpuiQrMatrix" in js, "local QR encoder missing in cpui.js")
check(".cpui-install" in css and "html[data-theme=\"dark\"]" in css,
      "install wizard CSS / dark theme missing")

# QR encoder functional harness (node): matrix shape, finder patterns,
# quiet-zone-free size = 17+4*version, deterministic, capacity guard.
harness = r"""
const fs=require('fs'),vm=require('vm');
const src=fs.readFileSync(process.argv[1],'utf8');
const sandbox={location:{pathname:'/'},document:{querySelectorAll:()=>[],querySelector:()=>null,getElementById:()=>null,addEventListener:()=>{}},console,MutationObserver:class{observe(){}disconnect(){}},CustomEvent:class{}};
sandbox.window=sandbox; vm.createContext(sandbox); vm.runInContext(src,sandbox);
const enc=sandbox.cpuiQrMatrix;
if(typeof enc!=='function'){console.error('no encoder');process.exit(1)}
const payload='LPA:1$demo.invalid$DEMO-ALP105-0001';
const m=enc(payload);
if(!m||m.length!==29||m.some(r=>r.length!==29)){console.error('size',m&&m.length);process.exit(1)}
const finder=(x,y)=>m[y][x]&&m[y][x+6]&&m[y+6][x]&&m[y+3][x+3]&&!m[y+1][x+1];
if(!finder(0,0)||!finder(22,0)||!finder(0,22)){console.error('finder');process.exit(1)}
if(JSON.stringify(enc(payload))!==JSON.stringify(m)){console.error('nondeterministic');process.exit(1)}
if(enc('x'.repeat(400))!==null){console.error('capacity guard');process.exit(1)}
const big=enc('LPA:1$smdp.example.com$'+'A1-'.repeat(30));
if(!big||big.length<37){console.error('larger version',big&&big.length);process.exit(1)}
console.log('qr harness ok', m.length, big.length);
"""
r = subprocess.run(["node", "-e", harness, str(PLUG / "assets/js/cpui.js")],
                   capture_output=True, text=True)
check(r.returncode == 0, "QR node harness: " + (r.stdout + r.stderr)[-400:])

print("FAIL", fails) if fails else print("US-007 install wizard checks pass")
sys.exit(1 if fails else 0)
