#!/usr/bin/env python3
"""ALP-60 US-001: legacy ?s= search routing + destination compare table.

T-US001-SEARCH: ?s=<term> on a page path (not is_search) must route like
cpui_q (exact/alias -> destination, ambiguous/unknown -> filtered grid),
never the WordPress pagename+s 404.
T-US001-COMPARE: compare table derived live from published Woo products
(nothing hardcoded), sorted price ascending, honest "Not stated" cells.
T-US001-HONEST: daily-unlimited rows carry daily allowance + fair-use
speed or "not stated"; no fabricated network/IP/hotspot.
"""
import pathlib, sys
r = pathlib.Path(__file__).resolve().parents[2]
p = r / 'wp-content/plugins/chilly-premium-ui'
g = (p / 'includes/guards.php').read_text()
h = (p / 'includes/helpers.php').read_text()
s = (p / 'includes/shortcodes.php').read_text()
css = (p / 'assets/css/cpui.css').read_text()
fails = []

# SEARCH: s param read in route guard, page-path fallback to cpui_q grid,
# product search (post_type) not hijacked.
for token in ["$_GET['s']", 'cpui_guard_search_destination_route',
              "add_query_arg( array( 'cpui_q' => $q )",
              "$_GET['post_type']"]:
    if token not in g:
        fails.append('guards missing ' + token)

# COMPARE helper: live products, price sort, all fact columns, honest cells.
for token in ['function cpui_compare_table_html', 'cpui-compare',
              'cpui-table-cards', 'Not stated', 'Daily unlimited',
              'cpui_plan_fact', 'get_price_html', 'usort']:
    if token not in h:
        fails.append('helpers missing ' + token)
for col in ['Plan', 'Type', 'Data', 'Validity', 'Network', 'IP country',
            'Hotspot', 'Price']:
    if col not in h:
        fails.append('compare column missing ' + col)
# No hardcoded destination/product/price in the compare helper.
helper = h[h.find('function cpui_compare_table_html'):]
helper = helper[:helper.find('\nfunction ', 10)] if '\nfunction ' in helper[10:] else helper
for bad in ['united-arab-emirates', 'United Arab Emirates']:
    if bad in helper:
        fails.append('compare helper hardcodes ' + bad)

# Surfaces: destination-plans shortcode + legacy /destination/<slug>/ page.
if 'cpui_compare_table_html( $products )' not in s:
    fails.append('shortcode does not render compare table')
for token in ['cpui_guard_destination_compare', 'chilly-destination-seo',
              'cpui_products( $slug']:
    if token not in g:
        fails.append('guards compare injection missing ' + token)
if '.cpui-compare' not in css:
    fails.append('css missing .cpui-compare')

print('FAIL', fails) if fails else print('us001 search+compare PASS')
sys.exit(1 if fails else 0)
