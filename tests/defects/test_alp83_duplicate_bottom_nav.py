#!/usr/bin/env python3
"""ALP-83 duplicate legacy bottom nav (parent ALP-74, slice B-02/B-03).

Staging rendered theme `.chilly-bottom-nav` (eSIM -> /destinations/) AND
legacy `#chilly-bottom-nav` (eSIM -> /all-destinations/), stacked incl.
desktop, legacy More dead (no drawer). Visual QA 2026-12-18 00:48 Dubai
(qv-2026-12-18-0048) PASS: exactly 1 .chilly-bottom-nav, More opens
drawer, aria-expanded=true. This is the wired count-assert regression
test that was missing (grep ALP-83 tests/ was 0): it fails if a second
bottom nav or the legacy id returns in any server-rendered source.
"""
import pathlib, re, sys
root = pathlib.Path(__file__).parents[2]
fails = []
sources = [p for p in (root / 'wp-content').rglob('*')
           if p.suffix in ('.php', '.html', '.js', '.css')]
markup = [p for p in sources if p.suffix in ('.php', '.html')]

# Exactly one bottom-nav element server-rendered across all markup.
# Class token must be exactly chilly-bottom-nav (not __item etc.).
nav_count = 0
nav_files = []
for p in markup:
    text = p.read_text(errors='ignore')
    for classes in re.findall(r'<nav\b[^>]*\bclass="([^"]*)"', text):
        if 'chilly-bottom-nav' in classes.split():
            nav_count += 1
            nav_files.append(str(p.relative_to(root)))
if nav_count != 1:
    fails.append(f'expected exactly 1 .chilly-bottom-nav nav, found {nav_count} in {nav_files}')

# Legacy duplicate must stay removed server-side, not CSS-hidden:
# no id="chilly-bottom-nav" and no #chilly-bottom-nav selector anywhere.
for p in sources:
    text = p.read_text(errors='ignore')
    if re.search(r'''\bid=["']chilly-bottom-nav["']''', text):
        fails.append(f'legacy #chilly-bottom-nav id returned in {p.relative_to(root)}')
    if '#chilly-bottom-nav' in text:
        fails.append(f'legacy #chilly-bottom-nav selector in {p.relative_to(root)}')

hdr = (root / 'wp-content/themes/chilly-premium/patterns/header.php').read_text()
# The single nav is the theme nav: eSIM -> /destinations/, never legacy route.
if "/all-destinations/" in hdr:
    fails.append('header.php links legacy /all-destinations/ (duplicate-nav route)')
# Exactly one More toggle and one drawer it controls (dead-More guard).
toggle_count = sum(p.read_text(errors='ignore').count('data-chilly-menu-toggle')
                   for p in markup)
if toggle_count != 1:
    fails.append(f'expected exactly 1 More toggle (data-chilly-menu-toggle), found {toggle_count}')
if hdr.count('id="chilly-more-drawer"') != 1:
    fails.append('expected exactly 1 #chilly-more-drawer in header.php')
if 'aria-controls="chilly-more-drawer"' not in hdr:
    fails.append('More toggle does not control chilly-more-drawer')

print('FAIL', fails) if fails else print('alp83 duplicate bottom-nav PASS (count=1, legacy id=0)')
sys.exit(1 if fails else 0)
