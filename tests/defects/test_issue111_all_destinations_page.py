"""Issue #111: /all-destinations/ must render the destination list.

Staging Playwright evidence 2026-12-19 (390/1440, light/dark): the page
renders 4 visible destination cards, matching the 4 non-empty product_cat
terms. But the page itself is not in the repository: cpui_page_definitions()
only defines 'destinations', so a rebuild/repair that recreates pages from
the repo would lose /all-destinations/ (the SEO landing URL linked from
search routing and menus) or recreate it empty -> title only, no list.

Guard: page definitions must include 'all-destinations' carrying the live
[chilly_premium_destinations] shortcode (derived from published WooCommerce
categories, nothing hardcoded). create_pages() is idempotent and leaves an
existing page untouched, so this only repairs a missing page.
"""
import pathlib
import re

root = pathlib.Path(__file__).resolve().parents[2]
plugin = (root / "wp-content/plugins/chilly-premium-ui/chilly-premium-ui.php").read_text()

match = re.search(
    r"'all-destinations'\s*=>\s*array\((.*?'content'\s*=>\s*'[^']*')",
    plugin,
    re.S,
)
assert match, (
    "issue111: cpui_page_definitions() has no 'all-destinations' page; "
    "repo-driven page repair would lose the /all-destinations/ list page"
)
assert "[chilly_premium_destinations]" in match.group(1), (
    "issue111: 'all-destinations' page must render the live destinations "
    "shortcode, not static/hardcoded content"
)
print("issue111 all-destinations page definition pass")
