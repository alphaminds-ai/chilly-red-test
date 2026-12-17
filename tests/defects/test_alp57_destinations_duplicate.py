"""ALP-57 / defect:ef65290c3327 — /destinations/ duplicate block (SPEC-015).

Staging evidence 2026-12-17: Playwright 390 light + 1440 dark both show
2x 'All destinations'; HTML has cpui-destinations x2 and duplicate
id=cpui-dest-filter / id=cpui-dest-grid.

Root-cause guard: the destinations page template must have ONE source for
the destinations grid. Rendering post-content (which carries the
[chilly_premium_destinations] shortcode) AND the chilly-premium/destinations
pattern (which also emits that shortcode) duplicates the block and its IDs.
Fix options for owner lane (theme-build/backend via Coordinator): drop one
source in the template, or make the shortcode render-once with unique IDs
(then update this test to assert that guard instead).
"""
import pathlib

root = pathlib.Path(__file__).resolve().parents[2]
template = (root / "wp-content/themes/chilly-premium/templates/page-destinations.html").read_text()
shortcodes = (root / "wp-content/plugins/chilly-premium-ui/includes/shortcodes.php").read_text()

renders_post_content = "wp:post-content" in template
renders_destinations_pattern = "chilly-premium/destinations" in template
shortcode_render_once_guard = "cpui_destinations_rendered" in shortcodes

assert not (renders_post_content and renders_destinations_pattern) or shortcode_render_once_guard, (
    "ALP-57: page-destinations.html renders both post-content and the "
    "destinations pattern with no render-once guard in the shortcode -> "
    "duplicate All destinations block + duplicate cpui-dest-filter/grid IDs"
)

# Pattern must not add a second filter bar: shortcode already renders
# cpui-dest-filter; pattern chilly-dest-filter is a duplicate control.
pattern = (root / "wp-content/themes/chilly-premium/patterns/destinations.php").read_text()
assert "chilly-dest-filter" not in pattern, (
    "ALP-57: destinations pattern adds second filter input "
    "chilly-dest-filter alongside shortcode cpui-dest-filter"
)
print("ALP-57 destinations single-source pass")
