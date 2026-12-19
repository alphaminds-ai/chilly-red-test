# SPEC-068 — Issue #198 guide articles get the universal shell

Owner: theme-build (lane C). Validators (parallel): qa-playwright,
pentest-security, defect-hunter. Staging only; live parked; dry-run ON.

## Problem
Guide articles (`/guides/<slug>/`, e.g. install-esim-iphone,
install-esim-samsung) render the legacy standalone document: no
currency/language/theme controls, no `data-theme`, dark scheme renders
light with near-invisible headings, broken empty-src logo, missing
og:image, non-uniform footer (defect-hunter, 2026-12-18, 390+1440
light+dark).

## Root cause
`cpui_guard_seo_uniform_shell` (ALP-86) already rewrites exactly this
legacy shell to the one universal header/footer/bottom-nav, but its
scope is only the four SEO slugs plus locale home. Guide articles are
the same legacy document outside that scope, so they bypass it.
og:image is emitted on `wp_head` (ALP-89 mu-plugin), which legacy
standalone documents never fire.

## Slice (small, one file of logic)
- Extend shell-guard scope to guide articles only:
  stripped path matches `guides/<one-segment>` (locale prefix allowed).
  The `/guides/` index itself is issue #199, out of scope here.
- Stand-down unchanged: transform only when legacy `header.top` /
  `chilly-loc-header` is present, so an already-uniform guide page is
  never double-wrapped.
- Inject `og:image` (theme logo, escaped absolute URL) only when the
  document has none — never duplicate an existing tag.
- Dark shell CSS: article headings/list text get light ink so dark
  scheme is readable, mirroring existing main section/article rules.
- chilly-premium-ui 1.1.40 -> 1.1.41; README + CHANGELOG entries.

## Acceptance (Given/When/Then -> test)
- Given a legacy guide article, when requested, then the universal
  header renders exactly one currency pill, theme toggle and language
  pill, working logo, uniform footer and bottom nav.
  (T-198-1 scope + stand-down + control tokens)
- Given dark scheme/manual dark, when a guide article loads, then
  `data-theme` is set and headings/body text are readable.
  (T-198-2 bootstrap + dark heading CSS)
- Given a guide article with no og:image, when served, then exactly
  one og:image with an escaped absolute URL is present; an existing
  og:image is left untouched. (T-198-3)
- Given the guides index or any non-guide page, when requested, then
  this slice changes nothing. (T-198-4 scope is article-only)

Test: `tests/defects/test_issue198_guide_uniform_shell.py`, wired in
`tests/run.py`, red on main -> green with the fix. Hosted CI green,
then staging smoke on a guide article (390/1440, light/dark).
