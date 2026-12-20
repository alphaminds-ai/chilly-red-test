"""Issue #144 US-003: device eSIM compatibility + carrier-lock check.

AC: select/search device -> compatible / not-compatible / unknown before
payment, carrier-lock guidance, incompatible/unknown warning +
acknowledgement path (no silent dead-end, no false guarantee), no device
selected -> checkout still works (optional, advisory, never blocks silently).
Local data only: no supplier/payment call.
"""
import pathlib, re, subprocess, json

root = pathlib.Path(__file__).resolve().parents[2]
sc = (root / "wp-content/plugins/chilly-premium-ui/includes/shortcodes.php").read_text()
js = (root / "wp-content/plugins/chilly-premium-ui/assets/js/cpui.js").read_text()
css = (root / "wp-content/plugins/chilly-premium-ui/assets/css/cpui.css").read_text()
run = (root / "tests/run.py").read_text()
fails = []
def check(c, m):
    if not c: fails.append(m)

check("function cpui_device_check_html(" in sc, "renderer missing")
check("add_shortcode( 'chilly_premium_device_check'" in sc, "shortcode missing")
panel = sc.split("function cpui_sc_destination_plans(")[-1].split("add_shortcode( 'chilly_premium_destination_plans'")[0]
check("cpui_sc_device_check()" in panel or "echo cpui_device_check_html()" in panel,
      "purchase panel (pre-payment) does not render checker")
for token in ("data-cpui-device-check", "cpui-device-model", "cpui-device-lock",
              "cpui-device-result", "cpui-device-ack", 'aria-live="polite"',
              "carrier-unlocked", "optional"):
    check(token in sc, f"markup/copy missing {token}")
# Advisory: no form submission / supplier / payment endpoint in checker slice.
slice_ = sc.split("function cpui_device_check_html(")[-1].split("add_shortcode")[0]
for bad in ("wp_remote", "fetch(", "action=", "supplier", "NOWPayments"):
    check(bad not in slice_, f"checker must be local-only, found {bad}")
check("cpui-device" in css, "device checker CSS missing (light/dark vars)")
check("test_issue144_device_check" in run, "test not wired in tests/run.py")

# Behaviour: exact shipped pure function via node.
m = re.search(r"function cpuiDeviceCheck\(.*?^  \}\n", js, re.S | re.M)
check(m is not None, "cpuiDeviceCheck() missing in cpui.js")
check("data-cpui-device-check" in js, "cpui.js does not init checker")
check("textContent" in js.split("cpuiDeviceCheck")[-1], "result must use textContent")
if m:
    cases = [
        ["iPhone 15 Pro", "unlocked", "compatible"],
        ["iPhone XR", "unlocked", "compatible"],
        ["iPhone 8", "unlocked", "not-compatible"],
        ["iPhone 15", "locked", "not-compatible"],
        ["iPhone 15", "unsure", "unknown"],
        ["Samsung Galaxy S24", "unlocked", "compatible"],
        ["Samsung Galaxy S9", "unlocked", "not-compatible"],
        ["Google Pixel 8", "unlocked", "compatible"],
        ["Google Pixel 2", "unlocked", "not-compatible"],
        ["Galaxy Z Fold", "unlocked", "unknown"],
        ["Samsung Galaxy Z Fold", "unlocked", "unknown"],
        ["Galaxy Z Flip", "unlocked", "unknown"],
        ["Samsung Galaxy Z Fold 5", "unlocked", "compatible"],
        ["Samsung Galaxy S20 FE", "unlocked", "unknown"],
        ["Galaxy S20 FE 5G", "unlocked", "unknown"],
        ["Google Pixel 3", "unlocked", "unknown"],
        ["Pixel 3 XL", "unlocked", "unknown"],
        ["Google Pixel 4", "unlocked", "compatible"],
        ["Some Obscure Phone X1", "unlocked", "unknown"],
        ["", "unsure", "none"],
        # Issue #382: lock answer alone must have an effect (QA
        # select-no-effect:cpui-device-1lock). Locked with no model is
        # still not-compatible; unlocked with no model prompts for the
        # model instead of silently doing nothing.
        ["", "locked", "not-compatible"],
        ["", "unlocked", "incomplete"],
        ["<script>alert(1)</script>", "unlocked", "unknown"],
    ]
    script = m.group(0) + "\nconst cases=%s;\nconsole.log(JSON.stringify(cases.map(c=>cpuiDeviceCheck(c[0],c[1]))));\n" % json.dumps(cases)
    r = subprocess.run(["node", "-e", script], capture_output=True, text=True)
    check(r.returncode == 0, f"node run failed {r.stderr[-300:]}")
    if r.returncode == 0:
        got = json.loads(r.stdout)
        for (model, lock, want), g in zip(cases, got):
            check(g["status"] == want, f"{model!r}/{lock}: want {want} got {g['status']}")
            # Issue #382: every non-none status must carry visible text,
            # and none must stay silent (initial state, no gate).
            if want == "none":
                check(g["message"] == "", f"{model!r}/{lock}: none must have empty message")
            else:
                check(bool(g["message"].strip()), f"{model!r}/{lock}: {want} must show a message")

# Defect-hunter FAIL 7883737606 regressions.
check("document.addEventListener('click'" in js.split("function cpuiDeviceCheckInit")[-1].split("cpuiDeviceCheckInit();")[0],
      "ack gate must delegate at document (grid plan cards + forms outside checker container)")
check("addEventListener('click'" in js.split("cpuiDeviceCheckInit")[-1]
      and 'a[href*="add-to-cart"]' in js,
      "ack gate must delegate add-to-cart clicks (grid + panel + dynamic links)")
check("ackBox.checked = false" in js.split("function render")[0].split("cpuiDeviceCheckInit")[-1]
      or "function onChange" in js,
      "ack must reset on any model/lock change (no stale tick across warning states)")
check('class="cpui cpui-device-check"' in sc,
      "standalone shortcode root must carry .cpui so theme vars apply outside a wrapper")
check(re.search(r"(?m)^\.cpui-device-check\{", css) is not None,
      "device checker CSS must not require a .cpui ancestor (standalone shortcode)")

if fails:
    print("FAIL issue144 device check:", fails); raise SystemExit(1)
print("issue144 device compatibility + carrier-lock check pass")

# Post-merge staging blocker (PR378 finisher): checker existed only inside
# [chilly_premium_destination_plans], which no staging destination/product
# template renders ([data-cpui-device-check] count 0). Wiring must render
# the markup in the actual templates, live from published products.
wire = sc.split("function cpui_device_check_html(")[-1].split("function cpui_sc_destination_plans(")[0]
check("add_filter( 'render_block'" in wire and "woocommerce/add-to-cart-form" in wire,
      "product template: checker not wired before add-to-cart-form block")
check("add_filter( 'the_content'" in wire and "chilly-destination-page" in wire,
      "destination template: checker not wired into destination page content")
check("add_action( 'woocommerce_before_add_to_cart_form'" in wire,
      "classic product template hook missing")
check("add_action( 'woocommerce_before_shop_loop'" in wire and "is_product_category" in wire,
      "product-category (destination) archive hook missing")
check(wire.count("cpui_device_check_html()") >= 4,
      "template wiring does not render checker markup in every path")
check("cpui_products(" in wire and "'publish'" in wire,
      "wiring must derive live from published products only")
for hard in ("united-arab-emirates", "ae_1_7"):
    check(hard not in wire, f"hardcoded destination/product in wiring: {hard}")
check("data-cpui-device-check" in wire and "strpos" in wire,
      "wiring must dedupe when checker already rendered in content")
check("single_add_to_cart_button" in js and "chilly-checkout" in js,
      "ack gate must cover product submit button + destination checkout button")
if fails:
    print("FAIL issue144 template wiring:", fails); raise SystemExit(1)
print("issue144 template wiring pass")

# QA FAIL 7884366036 + defect-hunter FAIL 7884323464 regressions (PR379).
# 1. Once-per-request: destination-plans purchase panel must dedupe like
#    every other path, so mixed template+shortcode renders count=1.
check("cpui_device_check_already_rendered" in panel or "cpui_sc_device_check()" in panel,
      "destination-plans panel bypasses once-per-request dedupe (mixed path yields 2 checkers)")
check("echo cpui_device_check_html();" not in panel.replace(" ", ""),
      "destination-plans panel unconditionally echoes checker")
# Every checker render site outside the renderer itself must be guarded:
# the only bare cpui_device_check_html() calls allowed are behind
# cpui_device_check_already_rendered() / cpui_sc_device_check().
for m in re.finditer(r"echo cpui_device_check_html\(\)", sc):
    ctx = sc[sc.rfind("\nfunction ", 0, m.start()):m.start()]
    check("already_rendered" in ctx, f"unguarded checker echo at offset {m.start()}")
# 2. Ack gate must cover form submit without click (Enter in quantity),
#    scoped to purchase forms only, same warn+ack condition.
init = js.split("function cpuiDeviceCheckInit")[-1].split("cpuiDeviceCheckInit();")[0]
check("addEventListener('submit'" in init,
      "ack gate is click-only: form submit (Enter in quantity) bypasses ack")
check("single_add_to_cart_button" in init and "chilly-checkout" in init,
      "submit gate must scope to purchase forms (add-to-cart / checkout), not unrelated forms")
check(init.count("ackBox.checked") >= 1 and "not-compatible" in init and "unknown" in init,
      "submit gate must reuse warn (not-compatible/unknown) + unchecked-ack condition")
if fails:
    print("FAIL issue144 dedupe/submit-gate:", fails); raise SystemExit(1)
print("issue144 dedupe + submit gate pass")

# Defect-hunter FAIL 7884606128 regression (PR379): checker inside
# .cpui-destination-plans, purchase form OUTSIDE that container
# (destination #chilly-checkout form, Enter-in-quantity submit).
# Container-bound delegation never sees those events; both click and
# submit gates must delegate at document. Purchase-form/control
# scoping already prevents unrelated-form blocking.
check("document.addEventListener('click'" in init,
      "click gate bound to checker container: add-to-cart outside container escapes ack")
check("document.addEventListener('submit'" in init,
      "submit gate bound to checker container: purchase form outside container escapes ack")
check("closest('.cpui-destination-plans')" not in init
      and "closest('.cpui-purchase-panel')" not in init,
      "gate must not bind to closest container (form outside container escapes)")
if fails:
    print("FAIL issue144 document gate:", fails); raise SystemExit(1)
print("issue144 document-level gate pass")

# Post-merge staging blocker (PR379 finisher, disposition 7884950787):
# product checker count=1 but /destination/japan/ count=0. Staging
# destination URLs are virtual: every /destination/<slug>/ renders the
# same destination-plans page (page-id-27, post_name=destination-plans),
# and the destination markup is generated by a late the_content filter.
# Deriving the category from post_name therefore never matches a
# published category, and priority 20 can run before the markup exists.
dest = sc.split("function cpui_device_check_destination_slug_candidates(")[-1].split("add_shortcode")[0]
check("REQUEST_URI" in dest or "pagename" in dest,
      "destination slug must come from request path/query, not virtual page post_name")
check("'destination'" in dest,
      "destination slug must be the path segment after /destination/")
check(re.search(r"add_filter\(\s*'the_content',\s*'cpui_device_check_in_destination_content',\s*(?:9\d\d|\d{4,})\s*\)", sc) is not None,
      "destination content filter must run late (after destination markup is generated)")
check("cpui_device_check_destination_has_published" in dest,
      "destination checker must still require published products for that slug")
if fails:
    print("FAIL issue144 virtual destination:", fails); raise SystemExit(1)
print("issue144 virtual destination pass")
