#!/usr/bin/env python3
"""Issue 111: homepage Popular plans must derive live from published
WooCommerce products via cpui plan cards, never the native [products]
shortcode whose placeholder image renders alt="Placeholder" cards."""
import pathlib, sys
root = pathlib.Path(__file__).resolve().parents[2]
front = (root/'wp-content/themes/chilly-premium/templates/front-page.html').read_text()
short = (root/'wp-content/plugins/chilly-premium-ui/includes/shortcodes.php').read_text()
fails = []
if '[products' in front:
    fails.append('front-page still uses native [products] shortcode (placeholder images)')
if '[chilly_premium_featured_plans' not in front:
    fails.append('front-page missing chilly_premium_featured_plans shortcode')
if "add_shortcode( 'chilly_premium_featured_plans'" not in short:
    fails.append('featured_plans shortcode not registered in plugin')
if 'function cpui_sc_featured_plans' not in short:
    fails.append('cpui_sc_featured_plans missing')
else:
    body = short.split('function cpui_sc_featured_plans',1)[1].split('add_shortcode',1)[0]
    if 'cpui_products(' not in body:
        fails.append('featured plans does not derive from cpui_products (published Woo)')
    if 'cpui_plan_card(' not in body:
        fails.append('featured plans does not render cpui_plan_card')
    if 'placeholder' in body.lower():
        fails.append('featured plans references placeholder')
if fails:
    print('FAIL issue111 popular plans: ' + '; '.join(fails)); sys.exit(1)
print('issue111 popular plans ok')
