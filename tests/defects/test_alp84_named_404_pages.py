"""ALP-84: named landing/destination URLs 404 on staging (QV 05:42 FAIL).

12 named URLs 404 in 390/1440 x light/dark while linked crawl was clean
(dead links stripped, pages never created): /destination/india/,
/destination/japan/28-days/, /destination/uk/28-days/, /esim-for-5g/,
/esim-for-whatsapp/, /esim-for-business/, /esim-for-hajj-umrah/,
/esim-for-hotspot/, /esim-for-remote-work/, /europe-esim/, /asia-esim/,
/africa-esim/.

Fix contract: the 9 top-level slugs are real companion pages (created by
the versioned repair pass from cpui_page_definitions, honest copy +
live destinations shortcode, no invented prices/coverage); the 3 nested
destination paths 302-redirect to the live destination/destinations page
(no India category exists yet, japan/united-kingdom categories do).
Plugin version bumped so cpui_guard_repair_once reruns and creates pages.
"""
import pathlib
import re

root = pathlib.Path(__file__).resolve().parents[2]
plugin = (root / "wp-content/plugins/chilly-premium-ui/chilly-premium-ui.php").read_text()
guards = (root / "wp-content/plugins/chilly-premium-ui/includes/guards.php").read_text()
runpy = (root / "tests/run.py").read_text()

PAGES = [
    "esim-for-5g", "esim-for-whatsapp", "esim-for-business",
    "esim-for-hajj-umrah", "esim-for-hotspot", "esim-for-remote-work",
    "europe-esim", "asia-esim", "africa-esim",
]
missing = [s for s in PAGES if f"'{s}'" not in plugin]
assert not missing, f"ALP-84: landing pages not defined: {missing}"
assert plugin.count("[chilly_premium_destinations]") >= 1

REDIRECTS = {
    "destination/india": "/destinations/",
    "destination/japan/28-days": "/destination/japan/",
    "destination/uk/28-days": "/destination/united-kingdom/",
    "esim-for-hotspot": "/local-ip/",
}
for src, dst in REDIRECTS.items():
    assert src in guards, f"ALP-84: no redirect guard for /{src}/"
    assert dst in guards, f"ALP-84: redirect target {dst} missing"
assert "cpui_guard_named_404_redirect" in guards
assert "wp_safe_redirect" in guards

versions = re.findall(r"(?:Version:\s+|CPUI_VERSION', ')([0-9.]+)", plugin)
assert versions and all(v == "1.1.15" for v in versions), (
    f"ALP-84: plugin version must bump to 1.1.15 so repair creates pages, got {versions}"
)
assert "test_alp84_named_404_pages" in runpy, "ALP-84: test not wired in tests/run.py"
assert "cpui_guard_repair_once" in guards and "flush_rewrite_rules( false );" in guards, "ALP-84: repair must flush rewrites after creating pages (pretty permalinks 404d, pagename 200)"
assert "cpui_guard_landing_rewrite_rules" in guards and "add_rewrite_rule" in guards, "ALP-84: explicit top rewrite rules for landing slugs (flush alone still 404)"
print("ALP-84 named 404 pages pass")
