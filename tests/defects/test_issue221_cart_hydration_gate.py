#!/usr/bin/env python3
"""Issue #221: cart/checkout hydration gate.

Staging repro 2026-12-20 (390+1440 light+dark, Store API held):
Woo block cart renders skeleton items + Estimated total "Updating..."
while Proceed to Checkout is a plain enabled <a href=/checkout/>
(aria-disabled absent, opacity 1, pointer-events auto), and the
Updating label is clipped at the 390 right edge.

Validator FAILs on PR #364 head 01fbad1 (qa-playwright 7879507793,
defect-hunter 7879476774) added three bounded causes:
1. Late skeleton (quantity update) after first hydration was not
   re-gated: observer disconnected / never installed when the first
   sync was not busy, click handler only blocked if aria was set.
2. 15s safety release cleared aria but CSS :has(skeleton) kept
   pointer-events:none/opacity:.55 forever (dead end, divergence).
3. Keyboard/programmatic activation was not gated before theme JS
   ran (CSS pointer-events does not stop Tab+Enter).

Contract: server-rendered aria-disabled+tabindex=-1 on Proceed while
the cart HTML contains a skeleton; CSS :has(skeleton) pointer gate
with a data-chilly-hydration-released override for the bounded
safety release; theme JS installs observer+click gate
unconditionally, syncs on every mutation and before judging a
click, re-gates every later skeleton episode, and releases pointer
+ keyboard + aria together after 15s of one continuous episode.
Updating label can shrink inside the totals row instead of clipping.
Behavioural regression below runs the exact issue221 JS block in
node against a DOM stub (late skeleton, click sync-first, timeout
release, re-gate after release, region absent at script time).
Post-merge qa FAIL 7880808282: observer was only installed when a
region and document.body already existed at script time, so a
script-before-region parse left late skeletons ungated and the
button stuck aria-disabled after removal. Observer must install
unconditionally on documentElement. Live retest is validator-owned.
"""
import pathlib, shutil, subprocess, sys, tempfile
root = pathlib.Path(__file__).resolve().parents[2]
fails = []
def need(path, needles):
    p = root / path
    if not p.exists():
        fails.append(f"{path} missing"); return
    t = p.read_text()
    for n in needles:
        if n not in t: fails.append(f"{path} missing: {n}")
def forbid(path, needles):
    p = root / path
    if not p.exists():
        fails.append(f"{path} missing"); return
    t = p.read_text()
    for n in needles:
        if n in t: fails.append(f"{path} must not contain: {n}")

need("wp-content/themes/chilly-premium/assets/css/main.css", [
    ".wc-block-cart:has(.wc-block-components-skeleton__element) .wc-block-cart__submit-button",
    "pointer-events:none",
    # Safety release must override the :has gate, not diverge from it.
    '.wc-block-cart[data-chilly-hydration-released="true"]:has(.wc-block-components-skeleton__element) .wc-block-cart__submit-button{pointer-events:auto;opacity:1',
    ".wc-block-components-totals-footer-item",
    "min-width:0",
])
need("wp-content/themes/chilly-premium/assets/js/main.js", [
    "issue221",
    "wc-block-cart__submit-button",
    "aria-disabled",
    "aria-busy",
    "wc-block-components-skeleton__element",
    "preventDefault",
    "data-chilly-hydration-released",
    "tabindex",
])
# One-shot observer / early return were the late-skeleton escape.
forbid("wp-content/themes/chilly-premium/assets/js/main.js", [
    "if (!sync()) return;",
    "observer.disconnect()",
])
# Updating label must be able to shrink, not clip (ALP-99 rule in guards).
need("wp-content/plugins/chilly-premium-ui/includes/guards.php", [
    'content:"Updating',
    "min-width:0!important",
    "max-width:100%!important",
    # Server-rendered pre-JS keyboard/aria gate on the Proceed link.
    "cpui_guard_221_cart_hydration_gate",
    'aria-disabled="true"',
    'tabindex="-1"',
    "wc-block-cart__submit-button",
    "wc-block-components-skeleton__element",
])
need("tests/run.py", ["test_issue221_cart_hydration_gate"])

HARNESS = r"""
const fs = require('fs');
const src = fs.readFileSync(process.argv[2], 'utf8');
const block = src.slice(src.indexOf('/* issue221'));
if (!block.startsWith('/* issue221')) { console.log('FAIL no issue221 block'); process.exit(1); }
let now = 1000000; Date.now = () => now;
let failures = [];
function check(name, cond) { if (!cond) failures.push(name); console.log((cond ? 'ok ' : 'FAIL ') + name); }
function el(isBtn) {
  return { attrs: {}, skeleton: false,
    setAttribute(k, v) { this.attrs[k] = v; },
    getAttribute(k) { return k in this.attrs ? this.attrs[k] : null; },
    removeAttribute(k) { delete this.attrs[k]; },
    querySelector(sel) { return sel.includes('skeleton') && this.skeleton ? {} : null; },
    closest(sel) { return isBtn && sel.includes('submit-button') ? this : null; } };
}
function scenario(initialSkeleton, opts) {
  opts = opts || {};
  const cart = el(false); cart.skeleton = initialSkeleton;
  const btn = el(true);
  let clickHandler = null, keyHandler = null, observerCb = null, observeTarget = null, timers = [];
  let regionPresent = !opts.regionAbsentAtLoad;
  const docEl = { tag: 'html' };
  global.document = {
    body: opts.regionAbsentAtLoad ? null : {},
    documentElement: docEl,
    querySelector(sel) { return sel === '.wc-block-cart' && regionPresent ? cart : null; },
    querySelectorAll(sel) { return sel.includes('submit-button') ? [btn] : []; },
    addEventListener(type, fn) { if (type === 'click') clickHandler = fn; if (type === 'keydown') keyHandler = fn; }
  };
  global.window = { setTimeout(fn, ms) { timers.push({fn, ms}); return timers.length; },
                    clearTimeout(id) { timers[id - 1] = null; } };
  global.MutationObserver = class { constructor(cb) { observerCb = cb; } observe(target) { observeTarget = target; } disconnect() { observerCb = null; } };
  eval(block);
  return { cart, btn, timers, docEl,
    showRegion() { regionPresent = true; },
    observeTarget() { return observeTarget; },
    mutate() { if (observerCb) observerCb(); },
    hasObserver() { return !!observerCb; },
    click() { let prevented = false;
      clickHandler({ target: btn, preventDefault() { prevented = true; }, stopPropagation() {} });
      return prevented; },
    enter() { if (!keyHandler) return false; let prevented = false;
      keyHandler({ target: btn, key: 'Enter', preventDefault() { prevented = true; }, stopPropagation() {} });
      return prevented; },
    fireTimers() { const t = timers.slice(); timers.length = 0; t.forEach(x => x && x.fn()); } };
}
// A: initial hydration clean, late skeleton (qty update) must re-gate.
let a = scenario(false);
check('A observer installed even when first sync not busy', a.hasObserver());
check('A initially released', a.btn.getAttribute('aria-disabled') === null && a.click() === false);
a.cart.skeleton = true; a.mutate();
check('A late skeleton sets aria-disabled', a.btn.getAttribute('aria-disabled') === 'true');
check('A late skeleton sets aria-busy', a.cart.getAttribute('aria-busy') === 'true');
check('A late skeleton tabindex -1', a.btn.getAttribute('tabindex') === '-1');
check('A late skeleton click blocked', a.click() === true);
check('A late skeleton Enter blocked', a.enter() === true);
a.cart.skeleton = false; a.mutate();
check('A release clears aria/tabindex', a.btn.getAttribute('aria-disabled') === null && a.btn.getAttribute('tabindex') === null);
check('A released click allowed', a.click() === false);
check('A observer still installed after release', a.hasObserver());
// B: click sync-first (skeleton appeared, mutation not yet delivered).
let b = scenario(false);
b.cart.skeleton = true;
check('B click judged after sync, blocked without prior aria', b.click() === true);
check('B sync set aria-disabled', b.btn.getAttribute('aria-disabled') === 'true');
// C: continuous skeleton >15s safety release frees aria+pointer contract.
let c = scenario(true);
check('C gated at start', c.btn.getAttribute('aria-disabled') === 'true' && c.click() === true);
now += 16000; c.fireTimers();
check('C timeout clears aria-disabled', c.btn.getAttribute('aria-disabled') === null);
check('C timeout clears aria-busy', c.cart.getAttribute('aria-busy') === null);
check('C timeout sets released override for CSS', c.cart.getAttribute('data-chilly-hydration-released') === 'true');
check('C timeout click allowed despite skeleton', c.click() === false);
c.cart.skeleton = false; c.mutate();
check('C override cleared when skeleton goes', c.cart.getAttribute('data-chilly-hydration-released') === null);
c.cart.skeleton = true; c.mutate();
check('C new episode re-gates after release', c.btn.getAttribute('aria-disabled') === 'true' && c.click() === true);
// D: region absent at script time (main.js ran before .wc-block-cart was
// parsed, document.body still null) -- observer must still be installed
// (on documentElement), gate a later skeleton, and release on removal
// instead of leaving aria-disabled/tabindex stuck (qa FAIL 7880808282).
let d = scenario(false, { regionAbsentAtLoad: true });
check('D observer installed with no region/body at load', d.hasObserver());
check('D observer target is documentElement', d.observeTarget() === d.docEl);
d.showRegion(); d.cart.skeleton = true; d.mutate();
check('D late-appearing region skeleton gates', d.btn.getAttribute('aria-disabled') === 'true' && d.btn.getAttribute('tabindex') === '-1' && d.cart.getAttribute('aria-busy') === 'true');
check('D gated click blocked', d.click() === true);
d.cart.skeleton = false; d.mutate();
check('D removal releases, never stuck disabled', d.btn.getAttribute('aria-disabled') === null && d.btn.getAttribute('tabindex') === null && d.cart.getAttribute('aria-busy') === null);
check('D released click allowed', d.click() === false);
console.log(failures.length ? 'FAIL ' + failures.join('; ') : 'behavioural issue221 gate pass');
process.exit(failures.length ? 1 : 0);
"""
node = shutil.which("node")
if not node:
    fails.append("node missing for behavioural issue221 regression")
else:
    with tempfile.NamedTemporaryFile("w", suffix=".js", delete=False) as fh:
        fh.write(HARNESS); harness = fh.name
    r = subprocess.run([node, harness, str(root / "wp-content/themes/chilly-premium/assets/js/main.js")],
                       capture_output=True, text=True)
    print(r.stdout, end="")
    if r.returncode != 0:
        fails.append("behavioural issue221 regression failed: " + (r.stderr.strip() or r.stdout.strip().splitlines()[-1:] and r.stdout.strip().splitlines()[-1] or ""))
print("FAIL", fails) if fails else print("issue221 cart hydration gate contracts pass")
sys.exit(1 if fails else 0)
