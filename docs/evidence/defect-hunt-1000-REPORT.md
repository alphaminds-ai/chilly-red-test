# Defect Hunter — 1000-defect hunt, staging test.blackbyte.net
2026-12-17 22:40–22:54 Asia/Dubai · Playwright CLI/library Chromium · live parked, dry-run ON, no orders/credentials/fixes

## Honest count
- **94 slice-deduped defects** (A crawl 59 + B interactive 15 + C content/SEO/a11y/perf/security 20)
- **~80 unique root causes** after cross-slice dedupe (404s, sitemap, 503/slow, tap targets, admin link, Technical-details clip, header non-uniformity counted once)
- **873 occurrences in slice A alone** (60 pages × 390/1440 × light/dark = 240 checks, 154 links); total occurrences across slices >1000. **Not 1000 unique defects — inventing that would be hallucination.** Staging has only 20 WP pages + 6 products published, so 1000 unique root defects do not exist to find.
- Severity (slice counts): P1/high 6, P2/medium 45, P3/low 24, P4 19

## P1 / High
1. Desktop header overlap, giant currency select 695px covers header, logo 871px on my-account/checkout (B-01, ALP-73 known)
2. Two duplicate bottom navs stacked, also desktop, conflicting eSIM destination (B-02)
3. More bottom-nav button no effect (B-03)
4. Mobile hero search "Nothing found" for United, Enter no-op (B-04)
5. 22+ internal-linked pages 404: europe/asia/global/middle-east/africa/americas/caribbean/oceania/north/south-america-esim, esim-for-hotspot/remote-work/5g/whatsapp/business/hajj-umrah, /destination/india/, japan/28-days, uk/28-days (A/C01)
6. Intermittent 503/slow my-account/cart/checkout/legal, TTFB spikes 12–29s under load (A/C02/C03/B-13)

## P2 / Medium (selected)
Header/footer non-uniform 9 SEO pages missing nav/policy links; theme attribute missing 8 SEO pages; broken logo image /local-ip-esim/; sitemap chain dead; duplicate currency pill+select; 12 enabled coming-soon social buttons; support no form/FAQ/chat; home link farm incl Admin Analytics guest 200; UAE related links overlap + Technical details clipped 397>390; destination cards bypass /destination/, only 4 destinations; plan picker qty stepper detached, share URL identical; meta description missing 9/20; og/twitter image missing 19/19; tap targets <24px; bottom-nav contrast 4.21:1; cart/checkout 63 scripts 892KB 509KB HTML; CSP unsafe-inline/https wildcards.

## P3/P4
404 bare template no H1; duplicate _wpnonce id; unlabelled csl-email; duplicate titles; empty alt flags/hero; multiple H1; star-rating href=# x20; product placeholder image no dimensions; COOP/CORP absent; favicon 404; Permissions-Policy interest-cohort warning 234 occ; language picker 65 items no search; robots Disallow all (staging intentional, launch check).

## Coverage / gaps
A: 60 pages BFS, 240 config checks. B: 6 key pages ×4 configs + real clicks theme/currency/language/search/bottom-nav. C: 20 pages + 56 HEAD. Not verified: logged-in states (no throwaway creds this run), checkout with item/payment, currency AED conversion capture, language pick close, every-button sampler (wrap-up cut). Queue left 24 pages uncrawled in A.

## Files
sliceA/B/C .md+.json + raw evidence in this folder.
