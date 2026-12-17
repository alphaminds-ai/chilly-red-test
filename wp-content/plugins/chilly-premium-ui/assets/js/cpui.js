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
