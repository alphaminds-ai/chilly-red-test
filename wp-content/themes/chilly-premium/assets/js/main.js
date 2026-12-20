/**
 * Chilly Premium — theme JS (presentation only).
 * Dark toggle (localStorage + html[data-theme]), mobile drawer (bottom-nav
 * "More" is the only toggle — no hamburger), destination search filter over
 * data-driven DOM cards, plan-type tabs, chatbot + currency/language hooks
 * for the companion plugin. No catalogue data is hardcoded here.
 */
(function () {
	'use strict';

	var STORAGE_KEY = 'chilly-theme';
	var root = document.documentElement;

	/* ---------------------------------------------------------- theme */
	function currentTheme() {
		return root.getAttribute('data-theme') === 'dark' ? 'dark' : 'light';
	}
	function applyTheme(theme, persist) {
		root.setAttribute('data-theme', theme);
		root.setAttribute('data-chilly-theme', theme); // legacy staging plugins key dark CSS off this attr (SPEC-012)
		if (persist) {
			try { window.localStorage.setItem(STORAGE_KEY, theme); window.localStorage.setItem('chilly_theme_manual', theme); document.cookie='chilly_theme_manual='+theme+';path=/;max-age=31536000;SameSite=Lax'; } catch (e) { /* private mode */ }
		}
		document.querySelectorAll('[data-theme-toggle]').forEach(function (btn) {
			var dark = theme === 'dark';
			btn.setAttribute('aria-pressed', dark ? 'true' : 'false');
			btn.setAttribute('aria-label', dark
				? ((window.ChillyPremium && ChillyPremium.i18n.switchLight) || 'Switch to light mode')
				: ((window.ChillyPremium && ChillyPremium.i18n.switchDark) || 'Switch to dark mode'));
		});
		document.dispatchEvent(new CustomEvent('chilly:theme-change', { detail: { theme: theme } }));
	}
	// Sync toggle state with the pre-paint bootstrap in functions.php.
	applyTheme(currentTheme(), true);
	/* ALP-102: delegate so universal controls added after load (cart
	   fallback rebuilt when legacy JS removes the server cluster) work. */
	document.addEventListener('click', function (e) {
		if (e.target.closest && e.target.closest('[data-theme-toggle]')) {
			applyTheme(currentTheme() === 'dark' ? 'light' : 'dark', true);
		}
	});

	/* --------------------------------------------------- header shadow */
	var header = document.querySelector('[data-chilly-header]');
	if (header) {
		var onScroll = function () {
			header.classList.toggle('is-scrolled', window.scrollY > 4);
		};
		window.addEventListener('scroll', onScroll, { passive: true });
		onScroll();
	}

	/* ------------------------------------------- mobile drawer ("More") */
	var menu = document.querySelector('[data-chilly-mobile-menu]');
	var menuToggles = document.querySelectorAll('[data-chilly-menu-toggle]');
	function setMenu(open) {
		if (!menu) return;
		menu.hidden = !open;
		menuToggles.forEach(function (btn) {
			btn.setAttribute('aria-expanded', open ? 'true' : 'false');
		});
		if (open) {
			var first = menu.querySelector('a');
			if (first) first.focus({ preventScroll: true });
		}
	}
	menuToggles.forEach(function (btn) {
		btn.addEventListener('click', function () {
			setMenu(menu ? menu.hidden : false);
		});
	});
	if (menu) {
		menu.addEventListener('click', function (event) {
			if (event.target.closest('a')) setMenu(false);
		});
	}
	document.addEventListener('keydown', function (event) {
		if (event.key === 'Escape') {
			setMenu(false);
			setChatbot(false);
		}
	});
	// Drawer is a mobile/tablet surface; never leave it open on desktop.
	window.matchMedia('(min-width: 1025px)').addEventListener('change', function (mq) {
		if (mq.matches) setMenu(false);
	});

	/* --------------------------------------- destination search filter */
	// Companion/fallback cards opt in with data-chilly-filter-item and an
	// optional data-search string; filtering is purely over rendered DOM.
	document.querySelectorAll('[data-chilly-search]').forEach(function (input) {
		var scope = input.closest('section, main, body') || document;
		var items = scope.querySelectorAll('[data-chilly-filter-item]');
		var empty = scope.querySelector('[data-chilly-empty]');
		var count = scope.querySelector('[data-chilly-filter-count]');
		if (!items.length) return;
		input.addEventListener('input', function () {
			var q = input.value.trim().toLowerCase();
			var visible = 0;
			items.forEach(function (item) {
				var haystack = (item.getAttribute('data-search') || item.textContent || '').toLowerCase();
				var show = !q || haystack.indexOf(q) !== -1;
				item.hidden = !show;
				if (show) visible++;
			});
			if (empty) empty.hidden = visible !== 0;
			if (count) count.textContent = q ? visible + ' / ' + items.length : '';
		});
	});

	/* ------------------------------------------------- plan-type tabs */
	// Cards opt in with data-plan-type="fixed|unlimited|regional".
	var planTabs = document.querySelectorAll('[data-chilly-plan-filter]');
	if (planTabs.length) {
		planTabs.forEach(function (tab) {
			tab.addEventListener('click', function () {
				var type = tab.getAttribute('data-chilly-plan-filter');
				planTabs.forEach(function (t) {
					var active = t === tab;
					t.classList.toggle('is-active', active);
					t.setAttribute('aria-selected', active ? 'true' : 'false');
				});
				document.querySelectorAll('[data-plan-type]').forEach(function (card) {
					card.hidden = type !== 'all' && card.getAttribute('data-plan-type') !== type;
				});
				document.dispatchEvent(new CustomEvent('chilly:plan-filter', { detail: { type: type } }));
			});
		});
	}

	/* ------------------------------------- chatbot + companion hooks */
	var chatPanel = document.querySelector('[data-chilly-chatbot-panel]');
	var chatToggles = document.querySelectorAll('[data-chilly-chatbot-toggle]');
	function setChatbot(open) {
		if (chatPanel) chatPanel.hidden = !open;
		chatToggles.forEach(function (btn) {
			btn.setAttribute('aria-expanded', open ? 'true' : 'false');
		});
	}
	chatToggles.forEach(function (btn) {
		btn.addEventListener('click', function () {
			var open = chatPanel ? chatPanel.hidden : true;
			setChatbot(open);
			// Companion chatbot can listen and take over the conversation.
			document.dispatchEvent(new CustomEvent('chilly:chatbot-toggle', { detail: { open: open } }));
		});
	});
	/* Currency / language pickers (defect fix 2026-12-17): pills open a
	   real menu built from the legacy chilly-ui selects (hidden by CSS).
	   Choosing sets the legacy select + dispatches change; choice persists
	   cookie+localStorage. USD / English default. Fallback if legacy absent.
	   ALP-68: the legacy language select has NO handler anywhere, so the
	   language picker drives Google Translate itself, lazy-loaded only
	   when the selector opens (never on page load). */
	var PICKERS = {
		currency: { select: 'select.chilly-currency-select', key: 'chilly_currency', fallback: ['USD','AED','EUR','GBP','INR','SAR','PKR','PHP','THB','JPY','KRW','SGD','HKD','CNY','TWD','MYR','IDR','VND'] },
		language: { select: '.chilly-language-select select, select.chilly-language-select', key: 'chilly_language', fallback: [['en','English'],['ar','العربية'],['hi','हिन्दी'],['ur','اردو'],['zh-CN','简体中文'],['zh-TW','繁體中文'],['ko','한국어'],['ja','日本語'],['th','ไทย'],['vi','Tiếng Việt'],['id','Bahasa Indonesia'],['ms','Bahasa Melayu'],['tl','Filipino'],['my','မြန်မာ'],['km','ខ្មែរ'],['lo','ລາວ'],['bn','বাংলা'],['ta','தமிழ்'],['te','తెలుగు'],['ml','മലയാളം'],['fr','Français'],['de','Deutsch'],['es','Español'],['pt','Português'],['ru','Русский']] }
	};
	/* ALP-86 round 3: language pill flag follows the chosen language
	   (was stuck on US flag after Espanol). Flag files are theme assets;
	   derive URL from the pill's existing img src filename swap. */
	var LANG_FLAGS = {en:'us',es:'es',ar:'ae',hi:'in',ur:'pk','zh-cn':'cn','zh-tw':'tw',ko:'kr',ja:'jp',th:'th',vi:'vn',id:'id',ms:'my',tl:'ph',my:'mm',km:'kh',lo:'la',bn:'bd',ta:'in',te:'in',ml:'in',fr:'fr',de:'de',pt:'pt',ru:'ru'};
	function syncLangFlag(btn, code) {
		var img = btn ? btn.querySelector('img') : null;
		var flag = LANG_FLAGS[String(code || 'en').toLowerCase()];
		if (img && flag) img.src = img.src.replace(/\/[a-z]{2}\.svg(\?.*)?$/, '/' + flag + '.svg');
	}
	/* Issue #181 fix slice 2026-12-20: language labels are canonical
	   native names by code. Legacy-select text may already be Google
	   Translated (English item read back as "Español", one item garbled),
	   so never trust it for known codes. Unknown codes keep their label. */
	function chillyLanguageLabel(value, fallbackLabel) {
		var pairs = PICKERS.language.fallback;
		for (var i = 0; i < pairs.length; i++) { if (pairs[i][0] === value) return pairs[i][1]; }
		return fallbackLabel;
	}
	function pickerOptions(kind) {
		var cfg = PICKERS[kind], sel = document.querySelector(cfg.select);
		if (sel && sel.options.length) return { sel: sel, opts: Array.prototype.map.call(sel.options, function (o) { return { value: o.value, label: kind === 'language' ? chillyLanguageLabel(o.value, o.textContent.trim()) : o.textContent.trim() }; }) };
		return { sel: null, opts: cfg.fallback.map(function (v) { return Array.isArray(v) ? { value: v[0], label: v[1] } : { value: v, label: v }; }) };
	}
	function closePickers() {
		document.querySelectorAll('.chilly-picker-menu').forEach(function (m) { m.remove(); });
		document.querySelectorAll('[data-chilly-picker]').forEach(function (b) { b.setAttribute('aria-expanded', 'false'); });
	}
	/* ALP-68 Google Translate, lazy-load ONLY on language selector open.
	   Fixed https URL, loaded once; our picker menu is the visible
	   selector, the widget combo stays off-screen and is driven on
	   choice. Exposed for the delegated guard fallback below. */
	function loadGoogleTranslate() {
		if (window.__chillyTranslateLoaded) return;
		window.__chillyTranslateLoaded = true;
		window.googleTranslateElementInit = function () {
			try { new google.translate.TranslateElement({ pageLanguage: 'en', autoDisplay: false }, 'chilly-google-translate'); } catch (err) { /* blocked/offline: picker + cookie still persist */ }
		};
		var d = document.createElement('div');
		d.hidden = true; d.id = 'chilly-google-translate'; d.className = 'chilly-translate-box';
		d.setAttribute('aria-hidden', 'true');
		d.style.cssText = 'position:absolute;left:-9999px;top:-9999px;width:1px;height:1px;overflow:hidden';
		document.body.appendChild(d);
		var s = document.createElement('script');
		s.src = 'https://translate.google.com/translate_a/element.js?cb=googleTranslateElementInit';
		s.async = true; s.onerror = function () { window.__chillyTranslateLoaded = false; d.remove(); }; document.head.appendChild(s);
	}
	function loadChillyTranslate() { loadGoogleTranslate(); }
	window.__chillyLoadTranslate = loadChillyTranslate;
	/* ALP-98 round 2: English switch-back had no lasting effect --
	   googtrans=/en/es plus duplicate chilly_language cookies (different
	   paths/domains) survived, so legacy Translate re-translated the
	   English home to Spanish ~7s after switch-back (SPEC-037 dummy).
	   Expire both cookies on every path/domain variant used (host-only,
	   host, .host, parent, .parent x /, /<lang>, /<lang>/ for every
	   picker language + current path prefixes), then re-set only
	   chilly_language=en path=/. No googtrans survives English. */
	function clearChillyLanguageCookies() {
		var host = window.location.hostname, parts = host.split('.');
		var domains = ['', host, '.' + host];
		if (parts.length > 2) { var parent = parts.slice(1).join('.'); domains.push(parent, '.' + parent); }
		var paths = { '/': 1 };
		PICKERS.language.fallback.forEach(function (v) { var c = Array.isArray(v) ? v[0] : v; paths['/' + c] = 1; paths['/' + c + '/'] = 1; });
		var seg = window.location.pathname.split('/').filter(Boolean), acc = '';
		seg.forEach(function (x) { acc += '/' + x; paths[acc] = 1; paths[acc + '/'] = 1; });
		['googtrans', 'chilly_language'].forEach(function (name) {
			Object.keys(paths).forEach(function (path) {
				domains.forEach(function (domain) {
					document.cookie = name + '=;path=' + path + ';max-age=0;expires=Thu, 01 Jan 1970 00:00:00 GMT;SameSite=Lax' + (domain ? ';domain=' + domain : '');
				});
			});
		});
		document.cookie = 'chilly_language=en;path=/;max-age=31536000;SameSite=Lax';
	}
	function applyLanguage(value) {
		if (!/^[a-z]{2,3}(-[A-Z]{2})?$/.test(value)) return; // allowlist: no cookie/combo injection
		if (value === 'en') {
			/* ALP-98 round 2: English = clear translation state, never
			   googtrans=/en/en and never load Translate. If this page was
			   translated in place, reload once cookies are gone so the
			   original English DOM returns and cannot re-translate. */
			var wasTranslated = /(?:^|; )googtrans=\/en\/(?!en(?:;|$))/.test(document.cookie);
			clearChillyLanguageCookies();
			document.documentElement.lang = 'en';
			if (wasTranslated) window.location.reload();
			return;
		}
		document.documentElement.lang = value;
		document.cookie = 'googtrans=/en/' + value + ';path=/;max-age=31536000;SameSite=Lax';
		loadChillyTranslate();
		var tries = 0, timer = window.setInterval(function () {
			var combo = document.querySelector('.goog-te-combo');
			if (combo) { combo.value = value; combo.dispatchEvent(new Event('change', { bubbles: true })); window.clearInterval(timer); }
			else if (++tries > 25) window.clearInterval(timer); // ~5s; cookie persists if widget blocked
		}, 200);
	}
	function applyPickerChoice(kind, value, label, btn) {
		var cfg = PICKERS[kind], data = pickerOptions(kind);
		/* ALP-67 allowlist: only known currency codes may navigate/persist. */
		if (kind === 'currency' && PICKERS.currency.fallback.indexOf(value) < 0) { closePickers(); return; }
		if (kind !== 'currency' && data.sel) { data.sel.value = value; data.sel.dispatchEvent(new Event('change', { bubbles: true })); }
		try { window.localStorage.setItem(cfg.key, value); } catch (e) {}
		document.cookie = cfg.key + '=' + encodeURIComponent(value) + ';path=/;max-age=31536000;SameSite=Lax';
		if (btn) {
			if (kind === 'currency') { var code = btn.querySelector('.chilly-currency-code'); if (code) code.textContent = value; else btn.textContent = value; }
			else { var span = btn.querySelector('span'); if (span) span.textContent = value.split('-')[0].toUpperCase(); btn.setAttribute('aria-label', 'Change language (' + label + ')'); syncLangFlag(btn, value); }
		}
		if (kind === 'language') applyLanguage(value);
		/* ALP-67: server conversion is the only numeric path; legacy select
		   is removed, so always navigate with both conversion params. */
		if (kind === 'currency') { var u = new URL(window.location.href); u.searchParams.set('chilly_currency', value); u.searchParams.set('chilly_cur_set', value); window.location.href = u.toString(); return; }
		document.dispatchEvent(new CustomEvent('chilly:' + kind + '-change', { detail: { value: value, label: label } }));
		closePickers();
	}
	function openPicker(kind, btn) {
		var wasOpen = btn.getAttribute('aria-expanded') === 'true';
		closePickers(); if (wasOpen) return;
		if (kind === 'language') loadGoogleTranslate();
		if (kind === 'language') loadChillyTranslate();
		var data = pickerOptions(kind), menu = document.createElement('div');
		/* Issue #181: picker labels are native language names / currency
		   codes; Google Translate must never re-translate the menu itself
		   (English item became "Español" in Spanish UI, 0/4 combos). */
		menu.className = 'chilly-picker-menu notranslate'; menu.setAttribute('role', 'menu');
		menu.setAttribute('translate', 'no');
		menu.setAttribute('aria-label', kind === 'currency' ? 'Choose currency' : 'Choose language');
		var current = data.sel ? data.sel.value : (function () { try { return window.localStorage.getItem(PICKERS[kind].key); } catch (e) { return null; } })();
		/* ALP-98 round 2: picker aria-checked = actual page language,
		   never a stale select/cookie (checked Espanol on English home). */
		if (kind === 'language') {
			var actualLang = (document.documentElement.lang || 'en').toLowerCase();
			if (actualLang === 'en-us') actualLang = 'en';
			if (actualLang === 'fil') actualLang = 'tl';
			data.opts.forEach(function (o) { if (o.value.toLowerCase() === actualLang) current = o.value; });
		}
		data.opts.forEach(function (o) {
			var item = document.createElement('button');
			item.type = 'button'; item.className = 'chilly-picker-menu__item'; item.setAttribute('role', 'menuitemradio');
			item.setAttribute('aria-checked', o.value === current ? 'true' : 'false');
			item.textContent = o.label;
			item.addEventListener('click', function () { applyPickerChoice(kind, o.value, o.label, btn); });
			menu.appendChild(item);
		});
		document.body.appendChild(menu);
		var r = btn.getBoundingClientRect();
		menu.style.top = (r.bottom + window.scrollY + 8) + 'px';
		menu.style.left = Math.max(8, Math.min(r.left + window.scrollX, window.innerWidth - menu.offsetWidth - 8)) + 'px';
		btn.setAttribute('aria-expanded', 'true');
		var first = menu.querySelector('[aria-checked="true"]') || menu.firstChild;
		if (first) first.focus({ preventScroll: true });
	}
	function restorePicker(kind) { try { return window.localStorage.getItem(PICKERS[kind].key); } catch (e) { return null; } }
	/* Issue #181: intentional stored language vs stale switch-back
	   cookies. Intent needs stored non-en code + matching cookie and
	   no chilly_language=en (English switch-back sets en, round 2). */
	function chillyStoredLanguageIntent(stored, cookie) {
		if (!stored || stored === 'en' || !/^[a-z]{2,3}(-[A-Z]{2})?$/.test(stored)) return null;
		var vals = [], re = /(?:^|;\s*)chilly_language=([^;]+)/g, m;
		/* Malformed percent-encoding (e.g. chilly_language=%) must not
		   throw URIError and kill the initial picker sync; keep the raw value,
		   which simply never matches en/stored. */
		while ((m = re.exec(cookie || ''))) { try { vals.push(decodeURIComponent(m[1])); } catch (e) { vals.push(m[1]); } }
		if (vals.indexOf('en') > -1) return null;
		if (vals.indexOf(stored) > -1) return stored;
		/* Exact cookie boundary: googtrans=/en/est or xgoogtrans=/en/es
		   or another cookie's value must not count as intent for es.
		   stored is allowlisted above ([a-z-]), safe inside RegExp. */
		return new RegExp('(?:^|;\\s*)googtrans=/en/' + stored + '(?:;|$)').test(cookie || '') ? stored : null;
	}
	function syncPickerInitial() {
		['currency', 'language'].forEach(function (kind) {
			var data = pickerOptions(kind), stored = restorePicker(kind);
			if (kind === 'currency') { var m = document.cookie.match(/(?:^|; )chilly_currency=([A-Z]{3})/); var q = new URLSearchParams(window.location.search).get('chilly_cur_set'); var srv = (q && PICKERS.currency.fallback.indexOf(q) >= 0) ? q : (m && PICKERS.currency.fallback.indexOf(m[1]) >= 0 ? m[1] : null); if (srv) stored = srv; }
			/* ALP-98: language pill/select must show the language the page
			   is actually in (documentElement.lang), never a stored
			   preference alone -- stored 'es' on an English page rendered
			   an ES pill over English content (dummy control, SPEC-037).
			   Choosing a language still navigates/translates for real;
			   Google Translate stays lazy-load on language tap (ALP-68). */
			var current;
			if (kind === 'language') {
				var actual = (document.documentElement.lang || 'en').toLowerCase();
				if (actual === 'en-us') actual = 'en';
				if (actual === 'fil') actual = 'tl'; // /fil/ route, 'tl' option
				current = actual;
				data.opts.forEach(function (o) { if (o.value.toLowerCase() === actual) current = o.value; });
			} else {
				current = stored || 'USD';
			}
			var intent = kind === 'language' && actual === 'en' ? chillyStoredLanguageIntent(stored, document.cookie) : null;
			if (intent) {
				/* Issue #181: cart/checkout are server-English; restore the
				   language the user already chose instead of clearing it.
				   Pill syncs to intent below; Translate loads only because
				   a prior explicit choice exists (fresh page stays lazy). */
				current = intent;
				data.opts.forEach(function (o) { if (o.value.toLowerCase() === intent.toLowerCase()) current = o.value; });
				applyLanguage(intent);
			} else if (kind === 'language' && actual === 'en') {
				/* ALP-98 round 2: English page + stale translation cookies
				   (switch-back from /es/ or /fr/) self-heals before legacy
				   Translate can re-translate: clear every variant, sync
				   storage/select/flag to en. Clean English page: no writes
				   beyond storage sync. */
				if (/(?:^|; )(?:googtrans=\/en\/(?!en(?:;|$))|chilly_language=(?!en(?:;|$)))/.test(document.cookie)) clearChillyLanguageCookies();
				try { window.localStorage.setItem('chilly_language', 'en'); } catch (e) {}
				document.querySelectorAll('.chilly-lang-btn').forEach(function (flagBtn) {
					flagBtn.textContent = '\u{1F1FA}\u{1F1F8}';
					flagBtn.setAttribute('aria-label', 'Language: English');
				});
			}
			if (data.sel && data.sel.value !== current) data.sel.value = current;
			document.querySelectorAll(kind === 'currency' ? '[data-chilly-currency]' : '[data-chilly-language]').forEach(function (btn) {
				if (kind === 'currency') { var code = btn.querySelector('.chilly-currency-code'); if (code) code.textContent = current; }
				else { var span = btn.querySelector('span'); if (span) span.textContent = current.split('-')[0].toUpperCase(); var opt = data.opts.filter(function (o) { return o.value === current; })[0]; if (opt) btn.setAttribute('aria-label', 'Change language (' + opt.label + ')'); syncLangFlag(btn, current); }
			});
		});
	}
	syncPickerInitial();
	/* ALP-98 round 2: clear translation cookies BEFORE the English
	   switch-back navigation (flag menu a[data-chilly-lang="en"] on
	   /es/, /fr/, ...), so the English page never sees googtrans and
	   cannot re-translate seconds later. Navigation itself untouched. */
	document.addEventListener('click', function (e) {
		var link = e.target.closest ? e.target.closest('a[data-chilly-lang="en"]') : null;
		if (!link) return;
		clearChillyLanguageCookies();
		try { window.localStorage.setItem('chilly_language', 'en'); } catch (err) {}
	}, true);
	[['currency', '[data-chilly-currency]'], ['language', '[data-chilly-language]']].forEach(function (pair) {
		document.querySelectorAll(pair[1]).forEach(function (btn) {
			btn.setAttribute('data-chilly-picker', pair[0]);
			btn.setAttribute('aria-haspopup', 'menu'); btn.setAttribute('aria-expanded', 'false');
		});
	});
	/* ALP-102: delegated picker binding for late-added universal controls
	   (cart fallback). Capture phase so the close-on-outside-click handler
	   below cannot immediately close a menu this click just opened. */
	document.addEventListener('click', function (e) {
		if (!e.target.closest) return;
		var curBtn = e.target.closest('[data-chilly-currency]');
		var langBtn = e.target.closest('[data-chilly-language]');
		var btn = curBtn || langBtn;
		if (!btn) return;
		e.stopPropagation();
		btn.setAttribute('data-chilly-picker', curBtn ? 'currency' : 'language');
		btn.setAttribute('aria-haspopup', 'menu');
		if (!btn.hasAttribute('aria-expanded')) btn.setAttribute('aria-expanded', 'false');
		openPicker(curBtn ? 'currency' : 'language', btn);
	}, true);
	document.addEventListener('click', function (e) { if (!e.target.closest('.chilly-picker-menu')) closePickers(); });
	document.addEventListener('keydown', function (e) { if (e.key === 'Escape') closePickers(); });
	/* Bottom nav active state: real links + aria-current by path */
	(function () {
		var path = window.location.pathname.replace(/\/+$/, '') || '/';
		document.querySelectorAll('.chilly-bottom-nav__item[href]').forEach(function (a) {
			var href = new URL(a.href).pathname.replace(/\/+$/, '') || '/';
			var active = href === '/' ? path === '/' : (path === href || path.indexOf(href + '/') === 0);
			a.classList.toggle('is-active', active);
			if (active) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current');
		});
	})();
})();

/* Premium guard: single logo variant, lazy Translate, remove legacy injected chrome */
(function(){
  function syncLogo(){var dark=document.documentElement.getAttribute('data-theme')==='dark';document.querySelectorAll('[data-chilly-logo]').forEach(function(img){var want=dark?img.dataset.logoDark:img.dataset.logoLight;if(want&&img.getAttribute('src')!==want)img.setAttribute('src',want);});}
  syncLogo(); new MutationObserver(syncLogo).observe(document.documentElement,{attributes:true,attributeFilter:['data-theme']});
  /* ALP-67: legacy currency select is REMOVED (duplicate control; picker
     navigates server conversion). Language select stays hidden (ALP-68). */
  var legacy=['.chilly-header-right','#chilly-aff-share','#chilly-chat','#chilly-chat-btn','#chilly-more-sheet','.chilly-more-sheet','#chilly-mobile-menu:not([data-chilly-mobile-menu])'];
  function hideLegacySelects(){document.querySelectorAll('select.chilly-currency-select').forEach(function(el){el.remove();});document.querySelectorAll('.chilly-language-select,select.chilly-language-select').forEach(function(el){el.style.setProperty('display','none','important');el.setAttribute('aria-hidden','true');el.setAttribute('tabindex','-1');});}
  function clean(){hideLegacySelects();legacy.forEach(function(sel){document.querySelectorAll(sel).forEach(function(el){el.remove();});});
    document.querySelectorAll('link[rel="preload"][href*="chilly-ui/chilly-hero"]').forEach(function(el){el.remove();});
    /* Strip eager legacy Translate only until selector open lazy-loads it (ALP-68).
       ALP-98 round 2: also googleapis host + late injection (observer below),
       so stale googtrans can never re-translate an English page. */
    if(!window.__chillyTranslateLoaded)document.querySelectorAll('script[src*="translate.google.com"],script[src*="translate.googleapis.com"]').forEach(function(el){el.remove();});}
  /* ALP-86 round 3: home visible header must equal the SEO universal set
     (currency>toggle>language>cart>login, Log in hidden <=412 by design).
     Legacy inline JS killCartLinks removes the universal cart anchor,
     legacy CSS hides Log in at all widths, and the duplicate legacy
     .chilly-header-right set is re-injected after the one-shot clean.
     Persistent guard (cart ALP-102 pattern): remove legacy set, restore
     cart/login in order, force visible. Checkout logo-only and cart
     (own ALP-102 guard) are untouched. Idempotent: mutates only on
     difference, so the observer cannot loop. */
  function ensureUniversalHeader(){
    if(/\/(checkout|cart)(\/|$)/.test(window.location.pathname))return;
    var actions=document.querySelector('header .chilly-header__actions');
    if(!actions)return;
    var basket=document.querySelector('header .chilly-basket-btn');
    var badge=basket?basket.querySelector('.chilly-basket-badge'):null;
    var count=badge?parseInt(badge.textContent,10):0;
    clean();
    var cart=actions.querySelector('a.chilly-cart-link');
    if(!cart){
      cart=document.createElement('a');
      cart.className='chilly-icon-btn chilly-cart-link';
      cart.href=basket?basket.getAttribute('href'):'/cart/';
      cart.setAttribute('aria-label','Cart');
      var NS='http://www.w3.org/2000/svg',svg=document.createElementNS(NS,'svg');
      svg.setAttribute('viewBox','0 0 24 24');svg.setAttribute('width','21');svg.setAttribute('height','21');
      svg.setAttribute('fill','none');svg.setAttribute('stroke','currentColor');svg.setAttribute('stroke-width','2');
      svg.setAttribute('stroke-linecap','round');svg.setAttribute('stroke-linejoin','round');svg.setAttribute('aria-hidden','true');
      [['circle',{cx:'9',cy:'20',r:'1.6'}],['circle',{cx:'17',cy:'20',r:'1.6'}],
       ['path',{d:'M3 3h2l2.4 12.4a1 1 0 0 0 1 .6h8.9a1 1 0 0 0 1-.8L20 7H6'}]].forEach(function(spec){
        var node=document.createElementNS(NS,spec[0]);
        Object.keys(spec[1]).forEach(function(k){node.setAttribute(k,spec[1][k]);});
        svg.appendChild(node);
      });
      cart.appendChild(svg);
      var countEl=document.createElement('span');
      countEl.className='chilly-cart-count';countEl.textContent=count>0?String(count):'0';
      if(!(count>0))countEl.hidden=true;
      cart.appendChild(countEl);
      actions.appendChild(cart);
    }
    var login=actions.querySelector('a.chilly-login-btn');
    if(!login){
      login=document.createElement('a');
      login.className='chilly-btn chilly-btn--primary chilly-login-btn';
      login.href='/my-account/'; login.textContent='Log in';
      actions.appendChild(login);
    }
    var order=['[data-chilly-currency]','[data-theme-toggle]','[data-chilly-language]','a.chilly-cart-link','a.chilly-login-btn']
      .map(function(sel){return actions.querySelector(sel);}).filter(Boolean);
    var kids=Array.prototype.filter.call(actions.children,function(el){return order.indexOf(el)>=0;});
    if(kids.join()!==order.join())order.forEach(function(el){actions.appendChild(el);});
    [cart,login].forEach(function(el){
      el.removeAttribute('hidden');
      if(el===login&&window.matchMedia('(max-width: 412px)').matches){
        if(el.style.getPropertyValue('display'))el.style.removeProperty('display');
      }else if(el.style.getPropertyValue('display')!=='inline-flex'||el.style.getPropertyPriority('display')!=='important'){
        el.style.setProperty('display','inline-flex','important');
      }
      if(el.style.getPropertyValue('visibility')!=='visible')el.style.setProperty('visibility','visible','important');
    });
  }
  var ensuring=false;
  function ensureGuarded(){if(ensuring)return;ensuring=true;try{ensureUniversalHeader();}finally{ensuring=false;}}
  clean(); ensureGuarded();
  document.addEventListener('DOMContentLoaded',ensureGuarded);
  setTimeout(ensureGuarded,800);
  if(window.matchMedia)window.matchMedia('(max-width: 412px)').addEventListener('change',ensureGuarded);
  new MutationObserver(function(){hideLegacySelects();ensureGuarded();if(!window.__chillyTranslateLoaded)document.querySelectorAll('script[src*="translate.google.com"],script[src*="translate.googleapis.com"]').forEach(function(el){el.remove();});}).observe(document.documentElement,{childList:true,subtree:true,attributes:true,attributeFilter:['style']});
  setInterval(ensureGuarded,1000);
  /* Delegated fallback for language buttons added after picker binding;
     picker buttons stopPropagation and lazy-load in openPicker instead. */
  document.addEventListener('click',function(e){if(e.target.closest&&e.target.closest('[data-chilly-language]')&&window.__chillyLoadTranslate)window.__chillyLoadTranslate();});
})();

/* ALP-50 plan-card select + checkout fallback (theme-owned, idempotent).
   Legacy destination markup is <label class="chilly-plan-card"> wrapping
   input[name="chilly-plan"] plus #chilly-checkout / #chilly-checkout-form.
   Label clicks already check the radio natively; this syncs
   data-selected/aria-checked for QA + styling and guarantees selection
   if legacy handlers are absent. Checkout fallback runs after the click
   dispatch and only submits when the hidden product field is still empty
   (legacy handler did not run), so it never double-submits and never
   invents a selection when no plan is chosen. */
(function () {
	'use strict';
	function syncSelected() {
		document.querySelectorAll('.chilly-plan-card').forEach(function (card) {
			var radio = card.querySelector('input[name="chilly-plan"]');
			var selected = !!(radio && radio.checked);
			card.setAttribute('data-selected', selected ? 'true' : 'false');
			card.setAttribute('aria-checked', selected ? 'true' : 'false');
		});
	}
	document.addEventListener('click', function (event) {
		var card = event.target.closest ? event.target.closest('.chilly-plan-card') : null;
		if (!card) return;
		// Inner link/inputs keep their own behaviour (plan details,
		// days/qty, the radio itself native). Buttons are NOT excluded:
		// the share button/panel inflates the card (~594px at 390px), so
		// a centre tap hits share — it must still select the plan while
		// the share action proceeds (ALP-50 click no-op).
		var radio = card.querySelector('input[name="chilly-plan"]');
		if (radio && !radio.checked) {
			radio.checked = true;
			radio.dispatchEvent(new Event('change', { bubbles: true }));
		}
		syncSelected();
	});
	// ALP-59 reopen: capture-phase select so centre tap on STRONG title
	// selects on every destination (legacy handlers stopped bubble/native
	// label select on US/Japan). Qty/days inputs keep their behaviour.
	// ALP-97: the Plan details link must navigate to its /product/ page
	// (selection still syncs first); only non-details card anchors are
	// intercepted so a centre tap cannot navigate away mid-buy-journey.
	document.addEventListener('click', function (event) {
		var card = event.target.closest ? event.target.closest('.chilly-plan-card') : null;
		if (!card) return;
		if (event.target.closest('input[type="number"],.chilly-days-input')) return;
		var radio = card.querySelector('input[name="chilly-plan"]');
		if (radio && !radio.checked) {
			radio.checked = true;
			radio.dispatchEvent(new Event('change', { bubbles: true }));
		}
		var link = event.target.closest('a');
		var isPlanDetails = !!(link && (/\/product\//.test(link.pathname || link.href || '') ||
			/plan details/i.test(link.textContent || '')));
		if (link && !isPlanDetails) { event.preventDefault(); event.stopPropagation(); }
		syncSelected();
	}, true);
	document.addEventListener('change', function (event) {
		if (event.target && event.target.name === 'chilly-plan') syncSelected();
	});
	// Preselect first plan: checkout never empty, 1-tap buy; selected
	// state is visible (radio + data-selected) so choice stays explicit.
	if (!document.querySelector('input[name="chilly-plan"]:checked')) {
		var first = document.querySelector('.chilly-plan-card input[name="chilly-plan"]');
		if (first) first.checked = true;
	}
	syncSelected();

	var checkoutBtn = document.getElementById('chilly-checkout');
	if (checkoutBtn) {
		checkoutBtn.addEventListener('click', function () {
			window.setTimeout(function () {
				var form = document.getElementById('chilly-checkout-form');
				var product = document.getElementById('chilly-checkout-product');
				var selected = document.querySelector('input[name="chilly-plan"]:checked');
				if (!form || !product || !selected || product.value) return;
				product.value = selected.value;
				var qty = document.getElementById('chilly-qty-input');
				var qtyField = document.getElementById('chilly-checkout-qty');
				if (qty && qtyField) qtyField.value = qty.value || '1';
				form.submit();
			}, 0);
		});
	}
})();

/* issue221 cart/checkout hydration gate (theme-owned, idempotent).
   Woo block cart server-renders Proceed to Checkout as an enabled link
   while items/total are skeletons (Store API still in flight). The
   server guard pre-gates it (aria-disabled + tabindex=-1) and CSS
   :has(skeleton) blocks pointer + dims it pre-JS; this keeps the
   accessible state in sync for EVERY skeleton episode, including a
   late quantity-update skeleton after first hydration: observer and
   click/keyboard gates are installed unconditionally, sync() runs on
   every mutation and before judging any activation, and nothing
   disconnects permanently. Bounded safety release: after 15s of one
   continuous episode, aria/tabindex clear AND the region gets
   data-chilly-hydration-released so CSS overrides its :has pointer
   gate -- pointer, keyboard and aria release together, never a
   dead end. When the skeleton finally goes, the override clears and
   the next episode gates again from scratch. */
(function () {
	'use strict';
	var episodeStart = null;
	var released = false;
	var timer = null;
	function regions() {
		return [document.querySelector('.wc-block-cart'),
			document.querySelector('.wc-block-checkout')];
	}
	function hydrating(region) {
		return !!(region && region.querySelector('.wc-block-components-skeleton__element'));
	}
	function setAttr(el, name, value) {
		if (el.getAttribute(name) !== value) el.setAttribute(name, value);
	}
	function clearAttr(el, name) {
		if (el.getAttribute(name) !== null) el.removeAttribute(name);
	}
	function sync() {
		var regs = regions();
		var rawBusy = hydrating(regs[0]) || hydrating(regs[1]);
		if (rawBusy) {
			if (episodeStart === null) {
				episodeStart = Date.now();
				released = false;
				timer = window.setTimeout(function () { timer = null; sync(); }, 15100);
			}
			if (Date.now() - episodeStart > 15000) released = true;
		} else {
			episodeStart = null;
			released = false;
			if (timer !== null) { window.clearTimeout(timer); timer = null; }
		}
		var busy = rawBusy && !released;
		regs.forEach(function (region) {
			if (!region) return;
			if (busy) setAttr(region, 'aria-busy', 'true');
			else clearAttr(region, 'aria-busy');
			if (rawBusy && released) setAttr(region, 'data-chilly-hydration-released', 'true');
			else clearAttr(region, 'data-chilly-hydration-released');
		});
		document.querySelectorAll('.wc-block-cart__submit-button').forEach(function (btn) {
			if (busy) {
				setAttr(btn, 'aria-disabled', 'true');
				setAttr(btn, 'data-chilly-hydrating', 'true');
				setAttr(btn, 'tabindex', '-1');
			} else if (btn.getAttribute('data-chilly-hydrating') === 'true'
				|| btn.getAttribute('aria-disabled') === 'true') {
				clearAttr(btn, 'aria-disabled');
				clearAttr(btn, 'data-chilly-hydrating');
				clearAttr(btn, 'tabindex');
			}
		});
		return busy;
	}
	function gate(event) {
		var btn = event.target && event.target.closest
			? event.target.closest('.wc-block-cart__submit-button') : null;
		/* Sync first: a skeleton that appeared since the last mutation
		   callback must block this activation even if aria is not set yet. */
		if (btn && sync()) {
			event.preventDefault();
			event.stopPropagation();
		}
	}
	document.addEventListener('click', gate, true);
	document.addEventListener('keydown', function (event) {
		if (event.key === 'Enter' || event.key === ' ') gate(event);
	}, true);
	/* Observer is unconditional (never one-shot, never conditional on
	   the region existing yet): main.js can run before .wc-block-cart
	   is parsed or before document.body exists, and gating the install
	   on either left late skeletons ungated and the button stuck
	   aria-disabled after removal (qa FAIL 7880808282). documentElement
	   always exists and its subtree survives Woo replacing body/region
	   nodes; sync() is a no-op without a region or submit button. */
	var observer = new MutationObserver(function () { sync(); });
	observer.observe(document.documentElement, { childList: true, subtree: true, attributes: true,
		attributeFilter: ['aria-disabled', 'tabindex', 'aria-busy',
			'data-chilly-hydration-released', 'data-chilly-hydrating'] });
	sync();
})();
