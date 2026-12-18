# Frontend functional tester — staging test.blackbyte.net
2026-12-17/18 Asia/Dubai · Playwright Chromium real clicks · live parked, dry-run ON, no order/valid login

## Honest count
- Slice A crawl: 364 views (91 URLs ×390/1440×light/dark manual toggle), **1,218 occurrences → 60 deduped roots**
- Slice B interactive: 78 checks, 60 PASS/18 FAIL, **8 deduped defects, 25 occurrences, P1×7 P2×1**
- Slice C a11y/SEO/perf/security: 26 runs +156 URLs, **17 deduped findings**
- Cross-slice dedupe (404s, pageerror, tap targets, login label, duplicate nav, sitemap): **~75 unique root causes, >1,250 occurrences. Not 1,000 unique defects.**

## P1
1. Checkout Step2 Payment dead end: no payment/place-order/inputs/coupon (B ×4)
2. Currency AED mispricing: destination from-prices relabelled unconverted, product converted (B ×4)
3. Duplicate bottom nav overlap, eSIM wrong destination, More dead (B/A)
4. Cart no remove control (B ×4)
5. pageerror addEventListener null, 120 occ/60 pages (A/B)
6. 22-25 internal-linked 404s regional/use-case/destination variants (A/C)
7. Sitemap dead wp-sitemap 404 (C)
8. SEO/guide template 31 pages: no theme toggle, no mobile nav, broken logo 9 pages, header/footer non-uniform (A)

## P2/P3
Share plan copies nothing; tap targets 608 occ; href=# stars 120; duplicate _wpnonce; unlabelled csl-email; multiple H1; meta missing 10/16, og:image 16/16, Chilly Test titles; cart 63 scripts ~934KB; contrast 4.41; CSP unsafe-inline; favicon/manifest 404; thin content.

## Passes
Hero search, destination filter, theme toggle+persist main template, language Español translates, login validation/social disabled, plan select/qty/tabs, no overflow main, security headers.

Files sliceA/B/C .md/.json/.mjs + shots/
Linear: ALP-74 parent, child bugs to split P1 first WIP3 TDD.
