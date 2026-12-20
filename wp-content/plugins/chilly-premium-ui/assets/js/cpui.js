/**
 * Chilly Premium UI — scoped front-end behaviour.
 * Everything is queried inside .cpui containers (plus the legacy
 * .chilly-destinations listing, ALP-104); no supplier calls, no network.
 */
(function () {
  'use strict';

  var supportEmail =
    (window.cpuiData && window.cpuiData.supportEmail) || 'support@chilly.red';

  /* ---- Live filter for destination / verified-plan grids ---- */
  document.querySelectorAll('.cpui [data-cpui-filter]').forEach(function (input) {
    var grid = document.querySelector(input.getAttribute('data-cpui-filter'));
    if (!grid) return;
    var empty = grid.parentElement
      ? grid.parentElement.querySelector('.cpui-filter-empty')
      : null;
    // ALP-104: header count must reflect filtered results, not the total.
    var countEl = null;
    var scope = grid.closest ? grid.closest('.cpui') : null;
    if (scope) {
      scope.querySelectorAll('.cpui-section-head .cpui-muted').forEach(function (el) {
        if (/^\d+ destinations?$/.test(el.textContent.trim())) countEl = el;
      });
    }

    function apply() {
      var q = input.value.trim().toLowerCase();
      var visible = 0;
      grid.querySelectorAll('[data-cpui-name]').forEach(function (item) {
        var show = !q || item.getAttribute('data-cpui-name').indexOf(q) !== -1;
        item.style.display = show ? '' : 'none';
        if (show) visible++;
      });
      if (empty) empty.hidden = visible !== 0;
      if (countEl) countEl.textContent = visible + (visible === 1 ? ' destination' : ' destinations');
    }
    input.addEventListener('input', apply);
    if (input.value) apply(); // honour ?cpui_q= pre-fill from home search
  });


  /* ---- ALP-104: legacy /all-destinations/ empty-state ----
     That listing is page content (.chilly-destinations, chips
     .chilly-dest-tabs [data-filter], .chilly-dest-search, cards
     .chilly-dest-card) with its own inline filtering; zero-result
     chip/search states left a blank grid with no message, and the
     nowrap chip row clipped "Fixed Data" at 390px. Inject an
     empty-state with a way back and wrap the chip row. */
  document.querySelectorAll('.chilly-destinations').forEach(function (root) {
    var grid = root.querySelector('.chilly-dest-grid');
    if (!grid || root.querySelector('[data-alp104-empty]')) return;
    var tabs = root.querySelector('.chilly-dest-tabs');
    if (tabs) { // page CSS uses !important nowrap/auto; inline must win
      tabs.style.setProperty('flex-wrap', 'wrap', 'important');
      tabs.style.setProperty('overflow-x', 'visible', 'important');
    }
    var empty = document.createElement('div');
    empty.setAttribute('data-alp104-empty', '');
    empty.setAttribute('role', 'status');
    empty.hidden = true;
    empty.style.cssText = 'text-align:center;padding:2rem 1rem;color:var(--cpui-muted,inherit)';
    var msg = document.createElement('p');
    msg.textContent = 'No destinations match your search.';
    msg.style.cssText = 'margin:0 0 1rem';
    var reset = document.createElement('button');
    reset.type = 'button';
    reset.textContent = 'View all destinations';
    reset.style.cssText = 'min-height:44px;padding:.6em 1.4em;border-radius:999px;cursor:pointer';
    reset.addEventListener('click', function () {
      var search = root.querySelector('.chilly-dest-search');
      if (search && search.value) {
        search.value = '';
        search.dispatchEvent(new Event('input', { bubbles: true }));
      }
      var all = root.querySelector('.chilly-dest-tabs [data-filter="all"]');
      if (all) all.click();
      sync();
    });
    empty.appendChild(msg);
    empty.appendChild(reset);
    grid.parentNode.insertBefore(empty, grid.nextSibling);
    function sync() {
      var visible = 0;
      grid.querySelectorAll('.chilly-dest-card').forEach(function (card) {
        if (card.style.display !== 'none' && card.getClientRects().length) visible++;
      });
      empty.hidden = visible !== 0;
    }
    function syncSoon() { window.requestAnimationFrame(sync); }
    root.querySelectorAll('.chilly-dest-tabs [data-filter]').forEach(function (chip) {
      chip.addEventListener('click', syncSoon);
    });
    var search = root.querySelector('.chilly-dest-search');
    if (search) search.addEventListener('input', syncSoon);
    if (window.MutationObserver) {
      new MutationObserver(syncSoon).observe(grid, {
        attributes: true, attributeFilter: ['style', 'class'], subtree: true, childList: true
      });
    }
    sync();
  });

  /* ---- Demo login form: sends nothing, explains itself ---- */
  document.querySelectorAll('.cpui [data-cpui-demo-form]').forEach(function (form) {
    form.addEventListener('submit', function (event) {
      event.preventDefault();
      var note = form.querySelector('[data-cpui-demo-note]');
      if (note) note.hidden = false;
    });
  });

  /* ---- Chatbot: canned intents only, human handoff by email ---- */
  var ANSWERS = {
    usage:
      'You can see data remaining and expiry under My eSIMs after signing in. ' +
      'Note: this preview shows DEMO usage only — live usage appears with your real eSIM.',
    install:
      'Connect to Wi-Fi, open Settings → Mobile/Cellular → Add eSIM, then scan the QR code ' +
      'for your plan. Label the line and set it as your mobile-data line when you arrive, ' +
      'and turn on data roaming for the eSIM line.',
    plan:
      'Start on the Destinations page, pick where you are travelling, then compare data and ' +
      'validity. Hotspot and local-IP are only promised where the plan page verifies them — ' +
      'if it says “not verified”, treat it as unknown.',
    fallback:
      'I can help with usage, installing your eSIM, or choosing a plan. For anything else, ' +
      'email us at ' + supportEmail + ' and a human will help.'
  };

  function intentFor(text) {
    var t = text.toLowerCase();
    if (/(usage|remaining|balance|data left|how much)/.test(t)) return 'usage';
    if (/(install|qr|activate|setup|set up|scan)/.test(t)) return 'install';
    if (/(plan|price|buy|destination|country|hotspot|local ip|unlimited)/.test(t)) return 'plan';
    return 'fallback';
  }

  document.querySelectorAll('[data-cpui-chatbot]').forEach(function (root) {
    var toggle = root.querySelector('[data-cpui-chatbot-toggle]');
    var panel = root.querySelector('.cpui-chatbot-panel');
    var close = root.querySelector('[data-cpui-chatbot-close]');
    var log = root.querySelector('[data-cpui-chatbot-log]');
    var form = root.querySelector('[data-cpui-chatbot-form]');
    var input = root.querySelector('[data-cpui-chatbot-input]');
    if (!toggle || !panel || !log) return;

    function setOpen(open) {
      panel.hidden = !open;
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
      if (open && input) input.focus();
    }
    toggle.addEventListener('click', function () {
      setOpen(panel.hidden);
    });
    if (close) close.addEventListener('click', function () { setOpen(false); });
    root.addEventListener('keydown', function (event) {
      if (event.key === 'Escape') setOpen(false);
    });

    function addMessage(text, who) {
      var p = document.createElement('p');
      p.className = 'cpui-chat-msg ' + (who === 'user' ? 'cpui-chat-user' : 'cpui-chat-bot');
      p.textContent = text; // textContent only — never inject HTML
      log.appendChild(p);
      log.scrollTop = log.scrollHeight;
    }

    root.querySelectorAll('[data-cpui-intent]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        var intent = btn.getAttribute('data-cpui-intent');
        addMessage(btn.textContent.trim(), 'user');
        addMessage(ANSWERS[intent] || ANSWERS.fallback, 'bot');
      });
    });

    if (form && input) {
      form.addEventListener('submit', function (event) {
        event.preventDefault();
        var text = input.value.trim();
        if (!text) return;
        addMessage(text, 'user');
        addMessage(ANSWERS[intentFor(text)], 'bot');
        input.value = '';
      });
    }
  });
})();

/* SPEC-009 (Gemini 001): checkout summary guard.
   Legacy refresh() wipes server-rendered rows and hides the summary
   when its AJAX session race returns count=0, while the native Woo
   summary is CSS-hidden => intermittent empty/0.00 checkout.
   Rule: an empty response never replaces a non-empty server summary;
   retry the summary endpoint and only apply non-empty data. */
(function () {
  'use strict';
  if (!/\/checkout(\/|$)/.test(window.location.pathname)) return;
  var wrap = document.getElementById('chilly-pay-wrap');
  var box = document.getElementById('chilly-pay-items');
  var totalEl = document.getElementById('chilly-pay-total-value');
  if (!wrap || !box) return;
  var serverSummary = Array.prototype.map.call(box.childNodes, function (n) { return n.cloneNode(true); });
  var serverTotal = totalEl ? totalEl.textContent : '';
  var hadItems = box.children.length > 0;
  if (!hadItems) return;

  function restore() {
    if (!box.children.length && serverSummary.length) serverSummary.forEach(function (n) { box.appendChild(n.cloneNode(true)); });
    if (totalEl && serverTotal && /^[^0-9]*0[.,]00/.test(totalEl.textContent.trim())) {
      totalEl.textContent = serverTotal;
    }
    if (wrap.style.display === 'none') wrap.style.display = '';
  }

  var tries = 0;
  function refresh() {
    if (tries >= 5) { restore(); return; }
    tries++;
    fetch('/wp-admin/admin-ajax.php?action=chilly_checkout_summary&_=' + Date.now(),
      { credentials: 'same-origin', cache: 'no-store' })
      .then(function (r) { return r.json(); })
      .then(function (d) {
        if (d && d.count > 0 && Array.isArray(d.items) && d.items.length) {
          if (box.children.length) serverSummary = Array.prototype.map.call(box.childNodes, function (n) { return n.cloneNode(true); });
          if (totalEl && d.total) serverTotal = String(d.total).trim();
          restore();
        } else {
          restore();
          setTimeout(refresh, 800 * tries);
        }
      })
      .catch(function () { restore(); setTimeout(refresh, 800 * tries); });
  }

  restore();
  setTimeout(refresh, 1200);
  var obs = new MutationObserver(function () { restore(); });
  obs.observe(wrap, { childList: true, subtree: true, attributes: true, attributeFilter: ['style'] });
  setTimeout(function () { obs.disconnect(); restore(); }, 20000);
})();

/* #244: one universal header component on product/cart/checkout.
   Legacy cart/checkout scripts remove server-rendered controls; restore
   the SAME controls, in the SAME order, inside .chilly-header__actions.
   Never build a duplicate cluster. */
(function () {
  'use strict';
  if (!/\/(cart|checkout)(\/|$)/.test(window.location.pathname)) return;
  function show(actions) {
    actions.style.setProperty('display', 'flex', 'important');
    actions.style.setProperty('visibility', 'visible', 'important');
    Array.prototype.forEach.call(actions.children, function (el) {
      el.style.setProperty('display', 'inline-flex', 'important');
      el.style.setProperty('visibility', 'visible', 'important');
      el.removeAttribute('hidden');
    });
  }
  function svgIcon(cls, shapes, size) {
    var ns = 'http://www.w3.org/2000/svg';
    var svg = document.createElementNS(ns, 'svg');
    if (cls) svg.setAttribute('class', cls);
    svg.setAttribute('viewBox', '0 0 24 24');
    svg.setAttribute('width', String(size || 20)); svg.setAttribute('height', String(size || 20));
    svg.setAttribute('fill', 'none'); svg.setAttribute('stroke', 'currentColor');
    svg.setAttribute('stroke-width', '2'); svg.setAttribute('aria-hidden', 'true');
    shapes.forEach(function (sh) {
      var el = document.createElementNS(ns, sh[0]);
      Object.keys(sh[1]).forEach(function (k) { el.setAttribute(k, sh[1][k]); });
      svg.appendChild(el);
    });
    return svg;
  }
  function rebuild() {
    // SPEC-012: keep legacy data-chilly-theme in sync with the single
    // source of truth html[data-theme] (legacy plugins key dark CSS off it).
    var _theme = document.documentElement.getAttribute('data-theme') === 'dark' ? 'dark' : 'light';
    if (document.documentElement.getAttribute('data-chilly-theme') !== _theme) document.documentElement.setAttribute('data-chilly-theme', _theme);
    var header = document.querySelector('header.chilly-header') || document.querySelector('header');
    if (!header) return;
    var inner = header.querySelector('.chilly-header__inner') || header;
    var actions = header.querySelector('.chilly-header__actions');
    if (!actions) {
      actions = document.createElement('div');
      actions.className = 'chilly-header__actions';
      inner.appendChild(actions);
    }
    var need = [
      ['[data-chilly-currency]', function () {
        var b = document.createElement('button');
        b.type = 'button'; b.className = 'chilly-pill chilly-currency-pill';
        b.setAttribute('data-chilly-currency', ''); b.setAttribute('aria-label', 'Change currency');
        var cur = 'USD';
        try { var v = window.localStorage.getItem('chilly_currency'); if (/^[A-Z]{3}$/.test(v || '')) cur = v; } catch (e) {}
        var cs = document.createElement('span'); cs.className = 'chilly-currency-code'; cs.textContent = cur; b.appendChild(cs);
        return b;
      }],
      ['[data-theme-toggle]', function () {
        var dark = document.documentElement.getAttribute('data-theme') === 'dark';
        var b = document.createElement('button');
        b.type = 'button'; b.className = 'chilly-icon-btn chilly-theme-toggle';
        b.setAttribute('data-theme-toggle', ''); b.setAttribute('aria-pressed', dark ? 'true' : 'false');
        b.setAttribute('aria-label', dark ? 'Switch to light mode' : 'Switch to dark mode');
        b.appendChild(svgIcon('chilly-icon-moon', [['path', {d: 'M21 12.8A9 9 0 1 1 11.2 3 7 7 0 0 0 21 12.8z'}]]));
        b.appendChild(svgIcon('chilly-icon-sun', [['circle', {cx: '12', cy: '12', r: '4'}]]));
        return b;
      }],
      ['[data-chilly-language]', function () {
        var b = document.createElement('button');
        b.type = 'button'; b.className = 'chilly-pill chilly-lang-pill';
        b.setAttribute('data-chilly-language', ''); b.setAttribute('aria-label', 'Change language (English, US)');
        var logo = header.querySelector('.chilly-logo__img');
        var base = logo ? logo.src.replace(/assets\/img\/[^/]+$/, 'assets/flags/us.svg') : '';
        if (base) { var im = document.createElement('img'); im.src = base; im.alt = ''; im.width = 20; im.height = 15; im.loading = 'lazy'; b.appendChild(im); }
        var en = document.createElement('span'); en.textContent = 'EN'; b.appendChild(en);
        return b;
      }],
      ['a.chilly-cart-link', function () {
        var a = document.createElement('a');
        a.className = 'chilly-icon-btn chilly-cart-link'; a.href = '/cart/';
        a.setAttribute('aria-label', 'Cart');
        a.appendChild(svgIcon('', [['circle', {cx: '9', cy: '20', r: '1.6'}], ['circle', {cx: '17', cy: '20', r: '1.6'}], ['path', {d: 'M3 3h2l2.4 12.4a1 1 0 0 0 1 .6h8.9a1 1 0 0 0 1-.8L20 7H6'}]], 21));
        return a;
      }],
      ['a.chilly-login-btn', function () {
        var a = document.createElement('a');
        a.className = 'chilly-btn chilly-btn--primary chilly-login-btn'; a.href = '/my-account/';
        a.textContent = document.body.classList.contains('logged-in') ? 'My account' : 'Log in';
        return a;
      }]
    ];
    var selects = header.querySelectorAll('select');
    var ordered = need.map(function (item) {
      return actions.querySelector(item[0]) || item[1]();
    });
    // Idempotent (#244 cart hang, CWE-400): appendChild of existing nodes
    // queues childList mutations, so unconditional rebuild + a body-wide
    // MutationObserver loops forever and freezes cart/checkout. Only
    // touch the DOM when something is actually missing/out of order.
    var current = Array.prototype.slice.call(actions.children);
    var inOrder = current.length === ordered.length &&
      ordered.every(function (el, i) { return current[i] === el; });
    var alreadyOrdered = inOrder;
    if (alreadyOrdered && !selects.length) return;
    Array.prototype.forEach.call(selects, function (sel) { sel.remove(); });
    ordered.forEach(function (el) { actions.appendChild(el); });
    show(actions);
  }
  rebuild();
  document.addEventListener('DOMContentLoaded', rebuild);
  setTimeout(rebuild, 800);
  setTimeout(rebuild, 2000);
  // Debounced, self-disconnecting observer scoped to the header only
  // (never the whole body subtree: cart/checkout blocks mutate body
  // constantly and rebuild() itself mutates the header): rebuild
  // mutations must never retrigger rebuild. No polling interval.
  var scheduled = false;
  var obs = new MutationObserver(function () {
    if (scheduled) return;
    scheduled = true;
    setTimeout(function () {
      scheduled = false;
      obs.disconnect();
      try { rebuild(); } finally {
        if (headerEl) obs.observe(headerEl, { childList: true, subtree: true });
      }
    }, 100);
  });
  var headerEl = document.querySelector('header.chilly-header') || document.querySelector('header');
  if (headerEl) obs.observe(headerEl, { childList: true, subtree: true });
})();

/* ALP-105 / US-007: local QR encoder (byte mode, ECC M, versions 1-10)
   + install wizard tabs/copy. The activation code never leaves the
   page: no external QR service, no network request. Original compact
   implementation of the QR specification (ISO/IEC 18004). */
(function () {
  'use strict';
  // [totalCodewords, ecPerBlock, [[blockCount, dataPerBlock], ...]]
  var TABLE_M = [null,
    [26,10,[[1,16]]],[44,16,[[1,28]]],[70,26,[[1,44]]],[100,18,[[2,32]]],
    [134,24,[[2,43]]],[172,16,[[4,27]]],[196,18,[[4,31]]],
    [242,22,[[2,38],[2,39]]],[292,22,[[3,36],[2,37]]],[346,26,[[4,43],[1,44]]]];
  var ALIGN = [null,[],[6,18],[6,22],[6,26],[6,30],[6,34],[6,22,38],[6,24,42],[6,26,46],[6,28,50]];
  var REMAINDER = [0,0,7,7,7,7,7,0,0,0,0];
  var EXP = [], LOG = [];
  (function () { var x = 1; for (var i = 0; i < 255; i++) { EXP[i] = x; LOG[x] = i; x <<= 1; if (x & 0x100) x ^= 0x11d; } })();
  function gfMul(a, b) { return (a && b) ? EXP[(LOG[a] + LOG[b]) % 255] : 0; }
  function rsDivisor(deg) {
    var res = []; for (var i = 0; i < deg - 1; i++) res.push(0); res.push(1);
    var root = 1;
    for (var j = 0; j < deg; j++) {
      for (var k = 0; k < res.length; k++) {
        res[k] = gfMul(res[k], root);
        if (k + 1 < res.length) res[k] ^= res[k + 1];
      }
      root = gfMul(root, 0x02);
    }
    return res;
  }
  function rsRemainder(data, divisor) {
    var res = divisor.map(function () { return 0; });
    data.forEach(function (b) {
      var factor = b ^ res.shift(); res.push(0);
      divisor.forEach(function (coef, i) { res[i] ^= gfMul(coef, factor); });
    });
    return res;
  }
  function utf8Bytes(str) {
    var out = [];
    for (var i = 0; i < str.length; i++) {
      var c = str.codePointAt(i); if (c > 0xffff) i++;
      if (c < 0x80) out.push(c);
      else if (c < 0x800) out.push(0xc0 | (c >> 6), 0x80 | (c & 0x3f));
      else if (c < 0x10000) out.push(0xe0 | (c >> 12), 0x80 | ((c >> 6) & 0x3f), 0x80 | (c & 0x3f));
      else out.push(0xf0 | (c >> 18), 0x80 | ((c >> 12) & 0x3f), 0x80 | ((c >> 6) & 0x3f), 0x80 | (c & 0x3f));
    }
    return out;
  }
  function dataCodewords(bytes, version, dataTotal) {
    var bits = [];
    function push(val, len) { for (var i = len - 1; i >= 0; i--) bits.push((val >>> i) & 1); }
    push(0x4, 4); push(bytes.length, version >= 10 ? 16 : 8);
    bytes.forEach(function (b) { push(b, 8); });
    var cap = dataTotal * 8;
    push(0, Math.min(4, cap - bits.length));
    while (bits.length % 8) bits.push(0);
    for (var pad = 0xec; bits.length < cap; pad ^= 0xec ^ 0x11) push(pad, 8);
    var out = [];
    for (var i = 0; i < bits.length; i += 8) {
      var byte = 0; for (var j = 0; j < 8; j++) byte = (byte << 1) | bits[i + j];
      out.push(byte);
    }
    return out;
  }
  function encode(text) {
    var bytes = utf8Bytes(String(text));
    var version = 0, spec = null, dataTotal = 0;
    for (var v = 1; v <= 10; v++) {
      var t = TABLE_M[v], total = 0;
      t[2].forEach(function (g) { total += g[0] * g[1]; });
      if (bytes.length <= total - (v >= 10 ? 3 : 2)) { version = v; spec = t; dataTotal = total; break; }
    }
    if (!version) return null;
    var data = dataCodewords(bytes, version, dataTotal);
    var divisor = rsDivisor(spec[1]), blocks = [], offset = 0;
    spec[2].forEach(function (g) {
      for (var i = 0; i < g[0]; i++) {
        var block = data.slice(offset, offset + g[1]); offset += g[1];
        blocks.push({ data: block, ec: rsRemainder(block, divisor) });
      }
    });
    var bits = [];
    function interleave(key) {
      var max = Math.max.apply(null, blocks.map(function (b) { return b[key].length; }));
      for (var i = 0; i < max; i++) blocks.forEach(function (b) {
        if (i < b[key].length) for (var j = 7; j >= 0; j--) bits.push((b[key][i] >>> j) & 1);
      });
    }
    interleave('data'); interleave('ec');
    for (var r = 0; r < REMAINDER[version]; r++) bits.push(0);

    var size = 17 + 4 * version;
    var modules = [], isFunc = [];
    for (var y = 0; y < size; y++) { modules.push(new Array(size).fill(false)); isFunc.push(new Array(size).fill(false)); }
    function setFunc(x, yy, dark) {
      if (x >= 0 && x < size && yy >= 0 && yy < size) { modules[yy][x] = !!dark; isFunc[yy][x] = true; }
    }
    // Timing.
    for (var i = 0; i < size; i++) { setFunc(6, i, i % 2 === 0); setFunc(i, 6, i % 2 === 0); }
    // Finder patterns with separators.
    [[3,3],[size-4,3],[3,size-4]].forEach(function (c) {
      for (var dy = -4; dy <= 4; dy++) for (var dx = -4; dx <= 4; dx++) {
        var dist = Math.max(Math.abs(dx), Math.abs(dy));
        setFunc(c[0] + dx, c[1] + dy, dist !== 2 && dist !== 4);
      }
    });
    // Alignment patterns.
    var centers = ALIGN[version];
    centers.forEach(function (cy) { centers.forEach(function (cx) {
      var skip = (cx === centers[0] && cy === centers[0]) ||
                 (cx === centers[0] && cy === centers[centers.length - 1]) ||
                 (cx === centers[centers.length - 1] && cy === centers[0]);
      if (skip && centers.length > 1) return;
      for (var dy = -2; dy <= 2; dy++) for (var dx = -2; dx <= 2; dx++)
        setFunc(cx + dx, cy + dy, Math.max(Math.abs(dx), Math.abs(dy)) !== 1);
    }); });
    // Reserve format bits (drawn after mask choice) + dark module.
    for (var f = 0; f < 9; f++) { setFunc(8, f, false); setFunc(f, 8, false); }
    for (var f2 = 0; f2 < 8; f2++) { setFunc(size - 1 - f2, 8, false); setFunc(8, size - 1 - f2, false); }
    setFunc(8, size - 8, true);
    // Version information.
    if (version >= 7) {
      var rem = version;
      for (var vi = 0; vi < 12; vi++) rem = (rem << 1) ^ ((rem >>> 11) * 0x1f25);
      var vbits = (version << 12) | rem;
      for (var k = 0; k < 18; k++) {
        var bit = ((vbits >>> k) & 1) !== 0;
        setFunc(size - 11 + (k % 3), Math.floor(k / 3), bit);
        setFunc(Math.floor(k / 3), size - 11 + (k % 3), bit);
      }
    }
    // Data placement, zigzag from bottom-right, skipping column 6.
    var bitIdx = 0;
    for (var right = size - 1; right >= 1; right -= 2) {
      if (right === 6) right = 5;
      for (var vert = 0; vert < size; vert++) {
        for (var j = 0; j < 2; j++) {
          var x = right - j;
          var upward = ((right + 1) & 2) === 0;
          var yy = upward ? size - 1 - vert : vert;
          if (!isFunc[yy][x]) {
            modules[yy][x] = bitIdx < bits.length && bits[bitIdx] === 1;
            bitIdx++;
          }
        }
      }
    }
    function maskBit(mask, x, yy) {
      switch (mask) {
        case 0: return (x + yy) % 2 === 0;
        case 1: return yy % 2 === 0;
        case 2: return x % 3 === 0;
        case 3: return (x + yy) % 3 === 0;
        case 4: return (Math.floor(x / 3) + Math.floor(yy / 2)) % 2 === 0;
        case 5: return (x * yy) % 2 + (x * yy) % 3 === 0;
        case 6: return ((x * yy) % 2 + (x * yy) % 3) % 2 === 0;
        default: return ((x + yy) % 2 + (x * yy) % 3) % 2 === 0;
      }
    }
    function drawFormat(m, mask) {
      var dataBits = mask; // ECC M format indicator = 00.
      var rem2 = dataBits;
      for (var i = 0; i < 10; i++) rem2 = (rem2 << 1) ^ ((rem2 >>> 9) * 0x537);
      var fbits = ((dataBits << 10) | rem2) ^ 0x5412;
      function get(i) { return ((fbits >>> i) & 1) !== 0; }
      var i2;
      for (i2 = 0; i2 < 6; i2++) m[i2][8] = get(i2);
      m[7][8] = get(6); m[8][8] = get(7); m[8][7] = get(8);
      for (i2 = 9; i2 < 15; i2++) m[8][14 - i2] = get(i2);
      for (i2 = 0; i2 < 8; i2++) m[8][size - 1 - i2] = get(i2);
      for (i2 = 8; i2 < 15; i2++) m[size - 15 + i2][8] = get(i2);
      m[size - 8][8] = true;
    }
    function penalty(m) {
      var score = 0, x, yy;
      function runPenalty(line) {
        var s = 0, runColor = line[0], runLen = 1;
        for (var i = 1; i < line.length; i++) {
          if (line[i] === runColor) runLen++;
          else { if (runLen >= 5) s += runLen - 2; runColor = line[i]; runLen = 1; }
        }
        if (runLen >= 5) s += runLen - 2;
        return s;
      }
      for (yy = 0; yy < size; yy++) score += runPenalty(m[yy]);
      for (x = 0; x < size; x++) score += runPenalty(m.map(function (row) { return row[x]; }));
      for (yy = 0; yy < size - 1; yy++) for (x = 0; x < size - 1; x++)
        if (m[yy][x] === m[yy][x+1] && m[yy][x] === m[yy+1][x] && m[yy][x] === m[yy+1][x+1]) score += 3;
      var dark = 0;
      m.forEach(function (row) { row.forEach(function (c) { if (c) dark++; }); });
      score += Math.abs(dark * 20 - size * size * 10) / (size * size) * 10;
      return score;
    }
    var best = null, bestScore = Infinity;
    for (var mask = 0; mask < 8; mask++) {
      var copy = modules.map(function (row) { return row.slice(); });
      for (var yy2 = 0; yy2 < size; yy2++) for (var x2 = 0; x2 < size; x2++)
        if (!isFunc[yy2][x2] && maskBit(mask, x2, yy2)) copy[yy2][x2] = !copy[yy2][x2];
      drawFormat(copy, mask);
      var s = penalty(copy);
      if (s < bestScore) { bestScore = s; best = copy; }
    }
    return best;
  }
  if (typeof window !== 'undefined') window.cpuiQrMatrix = encode;

  /* ---- Wizard behaviour (browser only) ---- */
  if (typeof document === 'undefined' || !document.querySelectorAll) return;
  document.querySelectorAll('[data-cpui-qr]').forEach(function (box) {
    var matrix = encode(box.getAttribute('data-cpui-qr') || '');
    if (!matrix) { box.textContent = 'QR code unavailable — use the manual details.'; return; }
    var n = matrix.length, quiet = 4, d = '';
    matrix.forEach(function (row, yy) { row.forEach(function (dark, x) {
      if (dark) d += 'M' + (x + quiet) + ' ' + (yy + quiet) + 'h1v1h-1z';
    }); });
    var svg = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
    svg.setAttribute('viewBox', '0 0 ' + (n + quiet * 2) + ' ' + (n + quiet * 2));
    svg.setAttribute('class', 'cpui-qr-svg');
    svg.setAttribute('aria-hidden', 'true');
    var bg = document.createElementNS('http://www.w3.org/2000/svg', 'rect');
    bg.setAttribute('width', String(n + quiet * 2)); bg.setAttribute('height', String(n + quiet * 2));
    bg.setAttribute('fill', '#ffffff');
    var path = document.createElementNS('http://www.w3.org/2000/svg', 'path');
    path.setAttribute('d', d); path.setAttribute('fill', '#000000');
    svg.appendChild(bg); svg.appendChild(path);
    box.appendChild(svg);
  });
  document.querySelectorAll('[data-cpui-install]').forEach(function (root) {
    var tabs = root.querySelectorAll('[data-cpui-install-tab]');
    tabs.forEach(function (tab) {
      tab.addEventListener('click', function () {
        var name = tab.getAttribute('data-cpui-install-tab');
        tabs.forEach(function (t) { t.setAttribute('aria-selected', t === tab ? 'true' : 'false'); });
        root.querySelectorAll('[data-cpui-install-panel]').forEach(function (panel) {
          panel.hidden = panel.getAttribute('data-cpui-install-panel') !== name;
        });
      });
    });
    var status = root.querySelector('[data-cpui-copy-status]');
    root.querySelectorAll('[data-cpui-copy]').forEach(function (btn) {
      btn.addEventListener('click', function () {
        var text = btn.getAttribute('data-cpui-copy') || '';
        function done() { if (status) status.textContent = 'Copied.'; }
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(text).then(done, function () { if (status) status.textContent = text; });
        } else if (status) { status.textContent = text; }
      });
    });
  });


  /* ---- Issue #144: device eSIM compatibility + carrier-lock check ----
     Advisory/optional, local data only, no network call. Unknown is
     honest; incompatible/unknown/locked requires explicit acknowledgement
     before an add-to-cart click in the same panel proceeds. No device
     selected = no gate, checkout works as before. */
  function cpuiDeviceCheck(model, lock) {
    var m = String(model || '').toLowerCase().trim();
    // Issue #382: the lock answer alone must have an effect. A
    // carrier-locked phone cannot use another carrier's eSIM whatever
    // the model, and confirming unlocked without a model prompts for
    // the model instead of silently doing nothing (QA
    // select-no-effect). Unsure with no model stays silent: that is
    // the initial state and checkout must remain ungated.
    if (!m && lock === 'locked') return { status: 'not-compatible', message: 'Not compatible yet: a carrier-locked phone cannot use another carrier\u2019s eSIM. Ask your carrier to unlock it first, then check again.' };
    if (!m && lock === 'unlocked') return { status: 'incomplete', message: 'Enter your device model above to finish the check. Carrier-unlocked is only half of it: the model must also support eSIM.' };
    if (!m) return { status: 'none', message: '' };
    var base = 'unknown';
    var num;
    if (/iphone\s*(xr|xs)\b/.test(m)) base = 'compatible';
    else if (/iphone\s*se\b/.test(m)) base = 'unknown'; // 2016 SE has no eSIM; SE 2020+ does.
    else if ((num = m.match(/iphone\s*(\d+)/))) base = (+num[1] >= 11) ? 'compatible' : 'not-compatible';
    else if (/iphone\s*x\b/.test(m)) base = 'not-compatible';
    else if ((num = m.match(/galaxy\s*z\s*(?:flip|fold)\s*(\d+)/))) base = (+num[1] >= 2) ? 'compatible' : 'unknown';
    else if (/galaxy\s*z\s*(flip|fold)\b/.test(m)) base = 'unknown'; // generation-less: first-gen has no eSIM.
    else if (/galaxy\s*s\s*20\s*fe\b/.test(m)) base = 'unknown'; // S20 FE eSIM is variant/carrier dependent.
    else if ((num = m.match(/galaxy\s*s\s*(\d+)/))) base = (+num[1] >= 20) ? 'compatible' : 'not-compatible';
    else if (/pixel\s*3a\b/.test(m)) base = 'unknown';
    else if ((num = m.match(/pixel\s*(\d+)/))) base = (+num[1] >= 4) ? 'compatible' : ((+num[1] === 3) ? 'unknown' : 'not-compatible'); // Pixel 3 eSIM was carrier-dependent.
    if (lock === 'locked') return { status: 'not-compatible', message: 'Not compatible yet: a carrier-locked phone cannot use another carrier\u2019s eSIM. Ask your carrier to unlock it first, then check again.' };
    if (base === 'not-compatible') return { status: 'not-compatible', message: 'Not compatible: this model does not support eSIM. Please use an eSIM-ready, carrier-unlocked phone.' };
    if (lock !== 'unlocked') return { status: 'unknown', message: 'Unknown: we cannot confirm this device until you confirm it is carrier-unlocked. Check Settings for \u201cAdd eSIM / Add mobile plan\u201d, or ask your carrier.' };
    if (base === 'compatible') return { status: 'compatible', message: 'Compatible: this model generally supports eSIM and you confirmed it is carrier-unlocked. Support can still vary by region of purchase, so confirm \u201cAdd eSIM\u201d appears in Settings before travelling.' };
    return { status: 'unknown', message: 'Unknown: we do not have this exact model in our local list, so we cannot confirm eSIM support. Check Settings for \u201cAdd eSIM / Add mobile plan\u201d and confirm the phone is carrier-unlocked before paying.' };
  }
  if (typeof window !== 'undefined') window.cpuiDeviceCheck = cpuiDeviceCheck;
  function cpuiDeviceCheckInit() {
    document.querySelectorAll('[data-cpui-device-check]').forEach(function (box) {
      if (box.getAttribute('data-cpui-device-init')) return;
      box.setAttribute('data-cpui-device-init', '1');
      var model = box.querySelector('.cpui-device-model');
      var lock = box.querySelector('.cpui-device-lock');
      var result = box.querySelector('.cpui-device-result');
      var ack = box.querySelector('.cpui-device-ack');
      var ackBox = box.querySelector('.cpui-device-ack-box');
      if (!model || !lock || !result || !ack || !ackBox) return;
      function render() {
        var r = cpuiDeviceCheck(model.value, lock.value);
        result.textContent = r.message;
        result.setAttribute('data-status', r.status);
        var warn = (r.status === 'not-compatible' || r.status === 'unknown');
        ack.hidden = !warn;
        if (!warn) ackBox.checked = false;
        box.setAttribute('data-cpui-device-status', r.status);
      }
      function onChange() { ackBox.checked = false; render(); }
      model.addEventListener('input', onChange);
      lock.addEventListener('change', onChange);
      // Delegate at document, not the checker container: when the
      // checker renders inside .cpui-destination-plans, the purchase
      // form can live outside that container (destination checkout
      // form), so container-bound events never bubble through.
      // Purchase-form/control scoping below keeps unrelated forms
      // and links unblocked.
      function blockGate(ev) {
        var st = box.getAttribute('data-cpui-device-status');
        if ((st === 'not-compatible' || st === 'unknown') && !ackBox.checked) {
          ev.preventDefault();
          ack.hidden = false;
          ackBox.focus();
          return true;
        }
        return false;
      }
      document.addEventListener('click', function (ev) {
        var a = ev.target && ev.target.closest ? ev.target.closest('a[href*="add-to-cart"], button.single_add_to_cart_button, button[name="add-to-cart"], #chilly-checkout') : null;
        if (!a) return;
        blockGate(ev);
      });
      // Submit without a click (Enter in the quantity field) must not
      // bypass the ack gate. Scope to purchase forms only -- a form
      // carrying an add-to-cart/checkout control, or a WooCommerce
      // cart/checkout form -- so search/coupon/newsletter forms and the
      // no-device/compatible/acked paths stay unblocked.
      document.addEventListener('submit', function (ev) {
        var form = ev.target;
        if (!form || form.tagName !== 'FORM') return;
        var purchase = (form.matches && form.matches('form.cart, form.checkout, form.woocommerce-checkout'))
          || (form.querySelector && form.querySelector('button.single_add_to_cart_button, button[name="add-to-cart"], input[name="add-to-cart"], #chilly-checkout'));
        if (!purchase) return;
        blockGate(ev);
      });
      render();
    });
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', cpuiDeviceCheckInit);
  } else {
    cpuiDeviceCheckInit();
  }

  /* ---- Issue #215: social "Soon" buttons + affiliate entry ----
     Legacy login renders 12 social buttons disabled, so their click
     handler (coming-soon message) is unreachable: dummy/no-effect.
     Re-enable as aria-disabled explainers: click shows the message
     in the login panel's live region (created if absent), text only.
     Also link Affiliate from footer/drawer where the theme omits it.
     Round 2 (2026-12-20 staging repro): cpui.js is printed in <head>
     with no defer, so a top-level query runs before the login panel
     exists and the buttons stay disabled. Wait for DOMContentLoaded
     (or run now if the DOM is already parsed). */
  function cpuiAffiliateSoonInit() {
  document.querySelectorAll('[data-csl-soon]').forEach(function (btn) {
    btn.disabled = false;
    btn.setAttribute('aria-disabled', 'true');
    btn.addEventListener('click', function () {
      var msg = document.getElementById('csl-msg');
      if (!msg) {
        msg = document.createElement('p');
        msg.id = 'csl-msg';
        msg.className = 'csl-msg';
        msg.setAttribute('role', 'status');
        msg.setAttribute('aria-live', 'polite');
        var wrap = btn.closest ? btn.closest('.csl-wrap') : null;
        (wrap || document.body).appendChild(msg);
      }
      msg.textContent = btn.getAttribute('data-csl-soon') +
        ' login is coming soon. Use the email code above.';
      msg.style.display = 'block';
    });
  });
  document.querySelectorAll('footer nav, .chilly-more-drawer__list').forEach(function (nav) {
    /* Dedupe per drawer/footer container, not per list/nav: the SEO
       shell drawer already carries Affiliate in its primary list, so
       a per-list check appended a second link into the secondary
       (login/cart) list; multiple footer navs duplicated the same
       way. The secondary list never receives the link. */
    if (nav.classList && nav.classList.contains('chilly-more-drawer__list--secondary')) return;
    var container = nav.closest ? nav.closest('#chilly-more-drawer, footer') : null;
    if ((container || nav).querySelector('a[href$="/affiliate/"]')) return;
    var a = document.createElement('a');
    a.href = '/affiliate/';
    a.textContent = 'Affiliate';
    a.className = 'cpui-affiliate-link';
    if (nav.tagName === 'UL') {
      var li = document.createElement('li');
      li.appendChild(a);
      nav.appendChild(li);
    } else {
      nav.appendChild(a);
    }
  });
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', cpuiAffiliateSoonInit);
  } else {
    cpuiAffiliateSoonInit();
  }
})();
