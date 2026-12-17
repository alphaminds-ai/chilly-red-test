# ALP-68 language selector — growth-localization evidence + queued patch

Staging only (`test.blackbyte.net`), live parked, dry-run ON. 2026-12-17.

## Repro (Playwright, 390/1440 × light/dark, pre-PR#10 staging)
- EN pill visible; click opened empty `.chilly-translate-box`, no picker
  menu, Google widget never rendered (`.goog-te-combo` absent).
- Pre-click: translate.google requests 0, gravatar 0, failed 0,
  preload links 0 (hero image loads normally, not aborted).
- Legacy `select.chilly-language-select` change to `ar` set
  `chilly_language=ar`, `googtrans=/en/ar`, `dir=rtl` — but page text
  stayed English: eager Translate is stripped in `functions.php` and the
  widget was never lazy-loaded on selector open. Cookie-only ≠ translated.

## Dedupe / ownership
PR #10 `[theme-build] Currency/language pickers + bottom-nav (ALP-67/68/69)`
owns `main.js`/`main.css` (picker menus from legacy selects). This lane did
NOT edit those files concurrently. Gap in PR #10: picker click
`stopPropagation` + guard `if legacy select return` ⇒ Translate never
lazy-loads; fallback options are names not codes; no restore on load;
empty visible translate box on widget failure.

## TDD
`tests/defects/test_alp68_language_lazy_translate.py` — FAIL (8) on PR #10
`main.js`, PASS on patched copy. Wire into `tests/run.py` when patch lands.

## Patch (this PR, after PR #10 merged 9ffc5eb + staging deploy)
Applied to merged `main.js`; test wired into `tests/run.py`; theme 1.0.3.
Note: staging LiteSpeed cache served stale HTML/old main.js ver after
PR #10 deploy (menu absent); cache-busted URL showed menu opens (65 items).
Purge LiteSpeed after deploy or smoke with cache-bust.
- `loadChillyTranslate()` only on language selector open, once; hidden
  widget (no empty box); `onerror` removes box/script and resets for retry.
- Choice sets `googtrans=/en/<code>`, `html[lang/dir]`, drives
  `.goog-te-combo`; legacy select + cookie/localStorage persist as before.
- `restorePicker()` restores pill/legacy value on load; fallback options
  carry codes (`ar/hi/zh-CN/...`, full legacy list incl. my/km/lo/bn/ta/te/ml).
- Guard `clean()` no longer removes the lazy script (`data-chilly-lazy`).

## Validation of patched copy (pre-merge harness, stubbed Translate)
390/1440 × light/dark: translate requests 0 pre-open → 1 on open; menu
opens (`aria-expanded=true`, box hidden); choosing Arabic ⇒
`TRANSLATED:ar`, `dir=rtl`, `lang=ar`, `googtrans=/en/ar`, pill `AR`,
legacy `ar`, persisted. Sibling `test_currency_language_bottomnav.py` PASS,
`node --check` PASS.

## Still required before Done
This PR CI + security_gate + tests/run.py green → merge → staging deploy
(+ LiteSpeed purge) → Playwright retest mobile/desktop light/dark
(real Google widget may be rate-limited from VM proxy: `google.com/sorry`
ORB-blocked 2026-12-17 — menu/cookie/dir must still work, translation
verified when widget loads) → qa-playwright + defect-hunter retest.
No Done without that QA evidence.
