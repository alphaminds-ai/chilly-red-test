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

/* SPEC-009 (Gemini 006) + ALP-102: cart header cluster must stay visible
   and functional; legacy removal continues past 20s, so the guard
   observer/interval stay alive for the life of the cart page. */
(function () {
  'use strict';
  if (!/\/cart(\/|$)/.test(window.location.pathname)) return;
  function show() {
    document.querySelectorAll('header .chilly-header__actions, header .chilly-header__actions > button, header .chilly-header__actions > a.chilly-cart-link')
      .forEach(function (el) {
        el.style.setProperty('display', el.classList.contains('chilly-header__actions') ? 'flex' : 'inline-flex', 'important');
        el.style.setProperty('visibility', 'visible', 'important');
        el.removeAttribute('hidden');
      });
  }
  function rebuild() {
    show();
    var actions = document.querySelector('header .cpui-cart-cluster');
    if (!actions) {
      var inner = document.querySelector('header .chilly-header__inner') || document.querySelector('header');
      if (!inner) return;
      actions = document.createElement('div');
      actions.className = 'cpui-cart-cluster'; actions.style.cssText='display:flex;gap:3px;margin-left:auto;align-items:center';
      inner.appendChild(actions);
    }
    /* ALP-102: legacy cart scripts remove the server-rendered universal
       controls. Rebuild the SAME universal controls (classes + data
       attributes the theme binds by delegation), never dead lookalikes.
       Stability (smoke 2026-12-18): server controls briefly reappear,
       clearing the fallback then left the header empty when legacy
       removed them again (flicker, aria-expanded lost). So: a complete
       fallback is never cleared; duplicate server controls outside the
       fallback are removed instead (cpui-cart-cluster dedupe). With no
       fallback and a complete server cluster, build nothing. */
    var visible = Array.prototype.filter.call(actions.children, function (el) {
      return el.offsetParent !== null && getComputedStyle(el).display !== 'none';
    });
    var outside = [];
    ['[data-chilly-currency]', '[data-theme-toggle]', '[data-chilly-language]'].forEach(function (sel) {
      document.querySelectorAll('header ' + sel).forEach(function (el) {
        if (!el.closest('.cpui-cart-cluster')) outside.push(el);
      });
    });
    if (visible.length >= 3) {
      outside.forEach(function (el) { el.remove(); });
      return;
    }
    var universal = ['[data-chilly-currency]', '[data-theme-toggle]', '[data-chilly-language]'].every(function (sel) {
      return outside.some(function (el) { return el.matches(sel) && el.offsetParent !== null; });
    });
    if (universal) return;
    actions.textContent = '';
    function btn(cls, label, attrs, build) {
      var b = document.createElement('button');
      b.type = 'button'; b.className = cls; b.setAttribute('aria-label', label);
      Object.keys(attrs).forEach(function (k) { b.setAttribute(k, attrs[k]); });
      build(b);
      actions.appendChild(b);
    }
    function span(cls, text) {
      var el = document.createElement('span');
      if (cls) el.className = cls;
      el.textContent = text;
      return el;
    }
    function svgIcon(cls, paths) {
      var NS = 'http://www.w3.org/2000/svg';
      var svg = document.createElementNS(NS, 'svg');
      svg.setAttribute('class', cls); svg.setAttribute('viewBox', '0 0 24 24');
      svg.setAttribute('width', '20'); svg.setAttribute('height', '20');
      svg.setAttribute('fill', 'none'); svg.setAttribute('stroke', 'currentColor');
      svg.setAttribute('stroke-width', '2'); svg.setAttribute('stroke-linecap', 'round');
      svg.setAttribute('aria-hidden', 'true');
      paths.forEach(function (d) {
        var path = document.createElementNS(NS, 'path');
        path.setAttribute('d', d);
        svg.appendChild(path);
      });
      return svg;
    }
    var dark = document.documentElement.getAttribute('data-theme') === 'dark';
    var cur = 'USD';
    try { var stored = window.localStorage.getItem('chilly_currency'); if (/^[A-Z]{3}$/.test(stored || '')) cur = stored; } catch (e) {}
    var lang = (document.documentElement.lang || 'en').split('-')[0].toUpperCase();
    btn('chilly-pill chilly-currency-pill', 'Change currency',
      { 'data-chilly-currency': '', 'aria-haspopup': 'menu', 'aria-expanded': document.querySelector('.chilly-picker-menu[aria-label="Choose currency"]') ? 'true' : 'false' },
      function (b) { b.appendChild(span('chilly-currency-code', cur)); });
    btn('chilly-icon-btn chilly-theme-toggle', dark ? 'Switch to light mode' : 'Switch to dark mode',
      { 'data-theme-toggle': '', 'aria-pressed': dark ? 'true' : 'false' },
      function (b) {
        b.appendChild(svgIcon('chilly-icon-moon', ['M21 12.8A9 9 0 1 1 11.2 3 7 7 0 0 0 21 12.8z']));
        b.appendChild(svgIcon('chilly-icon-sun', ['M12 2v2m0 16v2M4.9 4.9l1.4 1.4m11.4 11.4 1.4 1.4M2 12h2m16 0h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4']));
      });
    btn('chilly-pill chilly-lang-pill', 'Change language (English, US)',
      { 'data-chilly-language': '', 'aria-haspopup': 'menu', 'aria-expanded': document.querySelector('.chilly-picker-menu[aria-label="Choose language"]') ? 'true' : 'false' },
      function (b) { b.appendChild(span('', lang)); });
    show();
  }
  rebuild();
  document.addEventListener('DOMContentLoaded', rebuild);
  setTimeout(rebuild, 800);
  setTimeout(rebuild, 2000);
  /* ALP-102 round 2: legacy removes fallback children (and can replace
     the header node, detaching a header-scoped observer); the 150ms
     debounce + 1s interval left the header empty in smoke samples.
     Observe body and rebuild synchronously in the mutation microtask
     (cpui-cart-cluster sync-rebuild), reentrancy-guarded; a complete
     fallback rebuild is a no-op, so this cannot loop. */
  var rebuilding = false;
  var obs = new MutationObserver(function () {
    if (rebuilding) return;
    rebuilding = true;
    try { rebuild(); } finally { rebuilding = false; }
  });
  if (document.body) obs.observe(document.body, { childList: true, subtree: true });
  else document.addEventListener('DOMContentLoaded', function () {
    if (document.body) obs.observe(document.body, { childList: true, subtree: true });
  });
  setInterval(rebuild, 1000);
})();
