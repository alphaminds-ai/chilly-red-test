/**
 * Chilly Premium UI — scoped front-end behaviour.
 * Everything is queried inside .cpui containers; no global handlers,
 * no supplier calls, no network requests at all.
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

    function apply() {
      var q = input.value.trim().toLowerCase();
      var visible = 0;
      grid.querySelectorAll('[data-cpui-name]').forEach(function (item) {
        var show = !q || item.getAttribute('data-cpui-name').indexOf(q) !== -1;
        item.style.display = show ? '' : 'none';
        if (show) visible++;
      });
      if (empty) empty.hidden = visible !== 0;
    }
    input.addEventListener('input', apply);
    if (input.value) apply(); // honour ?cpui_q= pre-fill from home search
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

/* SPEC-009 (Gemini 006): cart header cluster must stay visible. */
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
    var premium = document.querySelector('header .chilly-header__actions');
    if (premium && Array.prototype.filter.call(premium.children, function (el) { return el.offsetParent !== null; }).length >= 3) return;
    var visible = Array.prototype.filter.call(actions.children, function (el) {
      return el.offsetParent !== null && getComputedStyle(el).display !== 'none';
    });
    if (visible.length >= 3) return;
    // Legacy cart scripts remove/hide the premium cluster; rebuild it.
    actions.textContent = '';
    function btn(cls, label, text, eventName) {
      var b = document.createElement('button');
      b.type = 'button'; b.className = cls; b.setAttribute('aria-label', label);
      b.textContent = text;
      b.addEventListener('click', function () {
        if (eventName === 'theme') {
          var dark = document.documentElement.getAttribute('data-theme') !== 'dark';
          document.documentElement.setAttribute('data-theme', dark ? 'dark' : 'light');
          document.documentElement.setAttribute('data-chilly-theme', dark ? 'dark' : 'light');
          try { var v=dark?'dark':'light'; window.localStorage.setItem('chilly-theme', v); window.localStorage.setItem('chilly_theme_manual', v); document.cookie='chilly_theme_manual='+v+';path=/;max-age=31536000;SameSite=Lax'; } catch (e) {}
        } else {
          document.dispatchEvent(new CustomEvent(eventName));
        }
      });
      actions.appendChild(b);
    }
    btn('cpui-cart-btn cpui-cart-currency', 'Change currency', 'USD', 'chilly:currency-open');
    btn('cpui-cart-btn cpui-cart-theme', 'Switch to dark mode', '\u263e', 'theme');
    btn('cpui-cart-btn cpui-cart-lang', 'Change language (English, US)', 'EN', 'chilly:language-open');
    show();
  }
  rebuild();
  document.addEventListener('DOMContentLoaded', rebuild);
  setTimeout(rebuild, 800);
  setTimeout(rebuild, 2000);
  var timer = null;
  var obs = new MutationObserver(function () {
    clearTimeout(timer);
    timer = setTimeout(rebuild, 150);
  });
  var header = document.querySelector('header');
  if (header) obs.observe(header, { childList: true, subtree: true });
  var iv = setInterval(rebuild, 1000);
  setTimeout(function () { obs.disconnect(); clearInterval(iv); rebuild(); }, 20000);
})();
