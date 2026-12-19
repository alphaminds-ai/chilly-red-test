#!/usr/bin/env python3
"""Issue #199: /guides/ index must list every published guide.

Guide articles are published child pages of the Guides page, not posts.
The shortcode previously queried post_type=post only, so the index said
"No guides published yet." while the articles were live and orphaned,
and the secondary help-pages list truncated them away. The fix must be
data-driven (child-page query, nothing hardcoded), must only show the
empty notice when there are truly no guides, and must not duplicate
guide children in the help-pages list. ALP-88 guest hiding stays.
"""
import pathlib, sys
root = pathlib.Path(__file__).resolve().parents[2]
fails = []
def read(p):
    f = root / p
    return f.read_text() if f.exists() else ""
sc = read("wp-content/plugins/chilly-premium-ui/includes/shortcodes.php")
body = sc.split("function cpui_sc_guides")[1].split("add_shortcode( 'chilly_premium_guides'")[0] if "function cpui_sc_guides" in sc else ""
checks = [
    ("'post_parent'" in body, "guides query selects child pages of the guides index (post_parent)"),
    ("get_page_by_path( 'guides' )" in body or 'get_page_by_path( "guides" )' in body,
     "guides parent resolved data-driven from the guides page, not hardcoded IDs"),
    ("'post_type'           => 'page'" in body or "'post_type' => 'page'" in body,
     "guide articles queried as pages"),
    ("cpui_guide_articles" in sc and "apply_filters(" in sc and "'cpui_guide_articles'" in sc,
     "legacy guide routes come from a filterable registry (articles are not WP pages)"),
    (all(slug in sc for slug in ("install-esim-iphone", "install-esim-samsung",
        "esim-not-working", "apn-settings", "esim-compatibility",
        "keep-your-number", "top-up-esim")),
     "registry covers every live legacy guide article from issue #199"),
    ("$legacy_guides" in body and "home_url( '/guides/'" in body,
     "legacy guides rendered with home_url links in the index"),
    ("$seen_guide_slugs" in body,
     "legacy guides deduped against child-page guides"),
    ("$guide_pages" in body and "have_posts()" in body,
     "guide pages rendered in the index grid"),
    ("No guides published yet." in body and "$has_guides" in body,
     "empty notice gated on having no guides at all ($has_guides)"),
    ("post_parent" in body.split("Help pages")[0] and "$guide_ids" in body,
     "help-pages list excludes guide children (no duplication/truncation)"),
    ("cpui_guest_hidden_page_slugs" in body and "current_user_can( 'manage_options' )" in body,
     "ALP-88 guest-hidden admin pages still filtered"),
    ("esc_url( get_permalink" in body or "the_permalink()" in body,
     "guide links escaped/native permalink"),
]
for ok, why in checks:
    if not ok:
        fails.append(why)
print("FAIL", fails) if fails else print("issue199 guides index PASS")
sys.exit(1 if fails else 0)
