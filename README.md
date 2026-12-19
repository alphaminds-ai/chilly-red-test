- Issue 199 follow-up guides registry (theme-build): staging smoke after PR #306 still showed 'No guides published yet.' — guide articles are legacy standalone documents, not WordPress pages/posts (REST empty), so no query can discover them. Index now also lists the filterable cpui_guide_articles route registry (7 live articles, live titles) merged/deduped by slug with child-page guides and posts; empty notice only when truly none. chilly-premium-ui 1.1.43. TDD test_issue199 updated red (hosted Stage 05 run 50436204026) -> green. Validators qa-playwright+pentest-security+defect-hunter, staging smoke /guides/ before Done. Live parked, dry-run ON.
- Issue 199 guides index (theme-build): /guides/ said 'No guides published yet.' while 7+ guide articles were live, because cpui_sc_guides queried posts only and guide articles are published child pages of the Guides page. Index now lists every published child-page guide data-driven (post_parent query, menu_order/title, bounded 100, nothing hardcoded, no Guides page matches nothing), posts still listed, empty notice only when no guides at all, help-pages list no longer duplicates/truncates guide children or the index, ALP-88 guest-hidden admin pages preserved. chilly-premium-ui 1.1.42 (main took 1.1.41 for #198). TDD tests/defects/test_issue199_guides_index.py red (hosted Stage 05 run 50434518195) -> green, wired tests/run.py. Validators qa-playwright+pentest-security+defect-hunter. Staging only, live parked, dry-run ON.
- Issue #198 guide articles universal shell (theme-build, lane C): /guides/<slug>/ legacy standalone documents bypassed the ALP-86 uniform-shell guard (0 currency/language/theme controls, no data-theme, dark near-invisible headings, broken empty-src logo, missing og:image, non-uniform footer). Shell scope extended to guide articles only (one segment after guides/, locale prefix allowed; /guides/ index is #199), legacy-header stand-down preserved, og:image injected only when absent (escaped theme logo, never duplicate), dark heading/list ink added. chilly-premium-ui 1.1.41. SPEC-068, TDD tests/defects/test_issue198_guide_uniform_shell.py red->green wired tests/run.py. Validators qa-playwright+pentest-security+defect-hunter parallel. Staging only, live parked, dry-run ON.
- Issues 219/223 cache/session containment (wordpress-platform): PR 227 guard reapplies onto current main (its branch predated main and would have reverted newer guards) and extends to personalised HTML. Session API routes (/wp-json/wc/store/*, affiliate-share-context) plus any frontend request with a WooCommerce/logged-in session cookie or add-to-cart are marked DONOTCACHEPAGE + LiteSpeed nocache at plugins_loaded/rest_pre_dispatch/template_redirect, so cart responses and added-to-cart notices cannot enter the shared cache; anonymous pages stay cacheable. chilly-premium-ui 1.1.36, version-bump repair purges poisoned entries once on deploy. TDD tests/defects/test_issue219_session_api_nocache.py red on main -> green, wired tests/run.py. Validators qa-playwright+pentest-security+defect-hunter two-session isolation before Done; LiteSpeed Do Not Cache URIs exclusion still queued hosting step. Staging only, live parked, dry-run ON.
- ALP-86 fix5 header control height parity (theme-build): QV round 4 FAIL-partial residual only - /es/ 1440 Log in 87x66 vs 87x44 elsewhere, cart 40x40 vs 38x38, header taller. Root cause: injected shell CSS mirrors theme main.css but legacy locale documents load no theme assets, so the theme global *{box-sizing:border-box} is absent and anchor controls computed content-box (44+20+2=66, 38+2=40; button pills stayed 38). Shell CSS now scopes box-sizing:border-box to the injected shell only (header/bottom-nav/drawer/picker/footer descendants), page content untouched. Wired parity assertion appended to tests/defects/test_alp86_seo_uniform_shell.py (already wired tests/run.py) computing rendered login/cart/pill heights from shell CSS, red 66/40 -> green 44/38/38; chilly-premium-ui 1.1.31 (main had taken 1.1.30 for ALP-105, preserved). Validators qa-playwright+pentest-security+defect-hunter shift-left, independent re-QV required before Done. Staging only, live parked, dry-run ON.
- ALP-86 round 3 fix4 (theme-build): QV 2026-12-18 10:00 FAIL-partial residuals only — branch updated onto current main (ALP-87/89 preserved), locale-home footer regex now matches <footer class="chilly-loc-footer"> (was bare <footer> only, uniform footer never delivered on /es/), functional wired assertions added to test_alp86_seo_uniform_shell.py (locale header/footer/bottom-nav transform fixture + local-ip language aria after Espanol, red->green); chilly-premium-ui 1.1.29. Validators qa-playwright+pentest-security+defect-hunter shift-left, independent re-QV required before Done. Staging only, live parked, dry-run ON.
- ALP-87 residual (growth-localization): QV 2026-12-18 09:20 FAIL-partial — sitemap listed 3 redirect-only locs (shop 302 -> /all-destinations/, affiliate 301 -> /my-account/affiliate/ private area, esim-for-hotspot 302 -> /local-ip/); follow-check masked them. Sitemap now excludes shop (Woo page ID + slug), affiliate and esim-for-hotspot slugs; wired test_alp87_sitemap_chain.py --live now asserts every listed loc is canonical direct (nofollow) 200 and none of the 3 redirect paths is listed. TDD red->green wired tests/run.py; chilly-premium-ui 1.1.28. Validators qa-playwright+pentest-security+defect-hunter. Staging only, live parked, dry-run ON.
- ALP-102 cart language label (theme-build): cart fallback language pill keeps its EN label visible at mobile widths (no flag in fallback); test `python3 tests/defects/test_alp102_cart_universal_header.py` wired in tests/run.py; chilly-premium-ui 1.1.26. Staging only, live parked, dry-run ON.

# chilly-red-test

TEST test.blackbyte.net - auto deploy staging on main

- ALP-89 follow-up (growth-localization): live crawl after 1.0.0 deploy -- meta descriptions present+unique on all 12 probed pages, but og/twitter image still missing because staging has no featured image, custom logo or WP site icon set (brand favicon is a legacy chilly-ui file). Image chain now falls back to that existing favicon PNG, guarded by file_exists so no broken URL is ever emitted; mu-plugin 1.0.1. Test extended red->green. Validators qa-playwright+pentest-security+defect-hunter. Staging only, live parked, dry-run ON.

- ALP-89 meta/og/twitter image (growth-localization): meta description missing on non-front pages, og/twitter image missing everywhere; no repo code emitted them and host-only legacy chilly-ui emits og/twitter title+description+card without image (front-page description only). New standalone mu-plugin wp-content/mu-plugins/chilly-seo-meta.php 1.0.0 (auto-loads on deploy, ALP-86/102/85 files untouched) emits only the missing tags -- description derived excerpt->stripped content->term/archive->unique title+site fallback, image derived featured image->custom logo->site icon, escaped, front-page description skipped to avoid duplicating legacy, staging noindex untouched. TDD tests/defects/test_alp89_meta_og_image.py red->green wired tests/run.py (static CI, --live crawl staging). Validators qa-playwright+pentest-security+defect-hunter. Staging only, live parked, dry-run ON.

- ALP-87 sitemap chain (growth-localization): /sitemap.xml 301 -> /wp-sitemap.xml 404 HTML because staging noindex (blog_public=0) disables WP core sitemaps by default. New chilly-premium-ui includes/sitemap.php forces wp_sitemaps_enabled true (late priority, plugin load before init) without touching blog_public/noindex or the physical robots.txt Disallow; users provider removed (no author enumeration), attachment post type and cart/checkout/my-account/admin-analytics pages excluded. TDD tests/defects/test_alp87_sitemap_chain.py red->green wired tests/run.py (static in CI, --live chain check staging); chilly-premium-ui 1.1.22. Validators qa-playwright+pentest-security+defect-hunter. Staging only, live parked, dry-run ON.

- ALP-87 follow-up (growth-localization): live chain smoke after 1.1.22 — index+page child 200 XML but 3 listed duplicate pages 404 (esim-for-whatsapp-2/business-2/hajj-umrah-2, ALP-84 seed duplicates shadowed by legacy routing) and 3 URLs listed twice. Sitemap now excludes duplicate '<base>-2' pages where the base page exists, dedupes identical loc entries (wp_sitemaps_posts_entry), and also excludes my-esims/supplier-ops/cpui-test-plan-terms. TDD test_alp87_sitemap_chain.py extended red->green; chilly-premium-ui 1.1.23. Staging only, live parked, dry-run ON.

- ALP-86 round 3 home visible header + language pill (theme-build): QV 08:52 FAIL items only — home showed no visible cart, Log in display:none all widths, duplicate hidden legacy .chilly-header-right set, href order differed (legacy killCartLinks removes universal cart anchor, legacy CSS hides Log in, legacy set re-injected after one-shot clean); theme main.js persistent ensureUniversalHeader guard (observer+interval, checkout/cart untouched) removes legacy set and restores currency>toggle>language>cart>login visible (Log in hidden <=412 by design). Language pill no longer stale EN/US after Espanol: SEO shell derives locale from URL prefix server-side (code/flag/aria) and shell JS syncLangPill re-syncs from select/googtrans/storage and on choice; home pill flag syncs via syncLangFlag. Sibling locale home (/es/) now gets the uniform shell. TDD test_alp86_seo_uniform_shell.py round-3 assertions red->green wired tests/run.py; chilly-premium-ui 1.1.25, theme 1.0.10. Validators qa-playwright+pentest-security+defect-hunter. Staging only, live parked, dry-run ON.

## Workflow
Build -> Test -> Validation -> Fix -> Test -> Validated -> Next step. Adaptive uniform all pages, no overflow/leaking, zero Gravatar, external-domain inventory, no aborted preloads.

## Structure
- wp-content/themes/chilly-premium
- wp-content/plugins/chilly-premium-ui
- .github/workflows/ci.yml, deploy.yml

Binary hero WebP/PNG assets excluded from MCP snapshot push; upload via GitHub web or FTP and keep list in docs/ASSETS.md.

## GitHub Secrets required (Settings > Secrets and variables > Actions)
FTP_HOST, FTP_USERNAME, FTP_PASSWORD, FTP_SERVER_DIR (e.g. /domains/.../public_html/wp-content/)
Supplier/payment secret names (SPEC-061, staging environment, values by Sohail only): ESIMACCESS_API_KEY, ESIMACCESS_API_SECRET, MULTIBYTE_API_TOKEN, QUADCELL_API_KEY, NOWPAYMENTS_API_KEY, NOWPAYMENTS_IPN_SECRET. Variables STAGING_PRIVATE_CONFIG_DIR + STAGING_SUPPLIER_SECRETS_ENABLED gate the fail-closed private-config copy outside public_html. See docs/SUPPLIER-SECRETS.md.
Variable QA_BASE_URL=https://test.blackbyte.net
Live repo also: Settings > Environments > production > Required reviewers = Sohail.
Never commit credentials.

## TDD + SDD
Spec first (`specs/`), failing test first (`tests/`), loop Spec→Test→Build→Test→Validation→Fix→Validated. See CONTRIBUTING.md, docs/TDD-SDD.md.

## OWASP DevSecOps
Security stage: Gitleaks, Semgrep SAST, Trivy SCA/IaC, ZAP DAST staging-only, SBOM+provenance, pinning, CODEOWNERS. See docs/OWASP-DEVSECOPS-CHECKLIST.md, specs/003-owasp-devsecops-pipeline.md. Browser adds .github/workflows/security.yml (MCP 403 workflows).

## User stories
P0/P1 stories customer/reseller/affiliate/admin/supplier-ops with acceptance criteria mapped to tests: specs/004-user-stories.md

## Notion + Linear
Specs/stories Git source of truth, Notion mirror, Linear issues/projects/status sync at stage changes, no secrets. See docs/NOTION-LINEAR-PIPELINE.md, specs/005-notion-linear-pipeline.md.

## DevSecOps handover
Runbook docs/RUNBOOK-HANDOVER.md, release docs/RELEASE.md, rotation docs/SECRET-ROTATION.md, rollback docs/ROLLBACK-DRILL.md, spec specs/006-devsecops-handover.md. Actions SHA-pinned, SBOM/provenance artifacts, ZAP DAST staging-only, rollback/release workflows (browser sync .github/workflows/*, MCP 403).

## Permanent agents
28 permanent agents, single owner per file/task, stay in lane, Git trailer `Agent: <slug>`: docs/AGENTS-REGISTRY.md, agents/, specs/007-agent-registry.md.

## Checkout/routing guards
SPEC-009 (Gemini 001-006): specs/009-checkout-routing-guards.md, guards in chilly-premium-ui includes/guards.php + cpui.js checkout guard (staging only, live parked, dry-run ON).

## Autonomous DevSecOps (2026-12-17)
GitHub Actions, 25-agent loop SPEC-013, docs/DEVSECOPS-AUTONOMOUS-LOOP.md. Live parked, dry-run ON.

## US-002 honest unlimited (ALP-43)
Plan cards show honest terms before checkout via `cpui_plan_terms_notice()` (chilly-premium-ui helpers): fixed data = hard stop; unlimited = daily allowance + fair-use speed cap or "fair-use speed not stated"; unknown = "Data terms not stated". Test: `python3 tests/stories/test_us002_honest_unlimited.py` (in tests/run.py).

## ALP-86 SEO uniform header (round 2)
Legacy SEO pages (/esim-deals/ /regional-esim/ /cheap-unlimited-esim/ /local-ip-esim/) render the same universal header controls and floating bottom-nav as home via the chilly-premium-ui guard shell (legacy currency/language selects hidden as picker sources). Test: `python3 tests/defects/test_alp86_seo_uniform_shell.py` (in tests/run.py). Staging only, live parked, dry-run ON.

## ALP-88 support route + guest admin link
/support/ and /contact/ always render FAQ + mailto form via chilly-premium-ui includes/support-route.php (unbacked chat claim stripped); guest help lists hide admin-analytics/supplier-ops. Test: `python3 tests/defects/test_alp88_support_guest_admin.py` (in tests/run.py). Staging only, live parked, dry-run ON.

- Stall fix (SPEC-069, 2026-12-19): watchdog minute checks, caps active9/build3/validation3/ready6/design2/staging2, ack/heartbeat/verdict HANDOFF, dashboard under 10 minutes, quota budgets, runner queue, spawn/escalate dedupe + alert recovery, Stage 05 gate (PR #316 pending verdicts, not merged), Daily Bugs, focus lifted, 10/10 merged/tagged caveat — see `docs/STALL-FIX.md` + `specs/069-stall-fix-operating-rules.md`. Live parked, dry-run ON.
