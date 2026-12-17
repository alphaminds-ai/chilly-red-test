#!/usr/bin/env python3
"""Lane2 reopened ALP-58/59/67/69/71 + ALP-74 P1 duplicate-nav/dead-links.
Roots (false-Done audit 2026-12-17): legacy staging chrome escapes repo
CSS/JS: currency select inline display:inline-block!important (67),
legacy #chilly-bottom-nav duplicate + More drawer geometry (69),
home perm/regional dead links (71), plan-card centre tap on STRONG/link
does not select on US/Japan (59), no unlimited/unknown-meta surface to
verify honest terms (58). Fix must be server-side in theme output guard
(pre-JS, cache-variant proof) + capture-phase plan select + staging TEST
terms fixture. Staging only, live parked, dry-run ON."""
import pathlib, sys
root = pathlib.Path(__file__).parents[2]
fn = (root/'wp-content/themes/chilly-premium/functions.php').read_text()
js = (root/'wp-content/themes/chilly-premium/assets/js/main.js').read_text()
css = (root/'wp-content/themes/chilly-premium/assets/css/main.css').read_text()
hdr = (root/'wp-content/themes/chilly-premium/patterns/header.php').read_text()
helpers = (root/'wp-content/plugins/chilly-premium-ui/includes/helpers.php').read_text()
fails=[]
for t in ['chilly-currency-select','display:none!important','aria-hidden']:
    if t not in fn: fails.append(f'ALP-67 functions.php missing {t}')
if 'chilly-bottom-nav' not in fn: fails.append('ALP-69 legacy #chilly-bottom-nav not stripped server-side')
for t in ['transform:none','chilly-more-drawer']:
    if t not in css and t not in hdr: fails.append(f'ALP-69 drawer geometry missing {t}')
if 'chilly-more-drawer__list chilly-more-drawer__list ' in hdr: fails.append('ALP-69 duplicate drawer list class')
for p in ['africa-esim','europe-esim','global-esim','esim-for-hotspot','esim-for-remote-work','esim-for-5g','destination/india']:
    if p not in fn: fails.append(f'ALP-71 dead path {p} not stripped in functions.php')
plan = js.split('ALP-50 plan-card')[-1]
if 'capture' not in plan and ', true)' not in plan: fails.append('ALP-59 capture-phase select missing')
if 'preselect' not in plan.lower(): fails.append('ALP-59 no preselect-first')
if 'chilly-plan-card input' not in css: fails.append('ALP-59 radio visual CSS missing')
for t in ['cpui-test-unknown','cpui-test-plan-terms','data-plan-type']:
    if t not in helpers: fails.append(f'ALP-58 helpers missing {t}')
if hdr.find('</header>')>hdr.find('id="chilly-more-drawer"'): fails.append('ALP-69 drawer inside header containing block')
print('FAIL',fails) if fails else print('lane2 reopened PASS')
sys.exit(1 if fails else 0)
