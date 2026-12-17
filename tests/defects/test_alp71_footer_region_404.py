"""ALP-71 / defect:43a68e7b7d10 — footer region/use-case links 404 (SPEC-015).

Staging evidence 2026-12-17 22:00 Dubai: 118 internal links crawled from
home/support/guides/reseller, 12 footer landing paths returned 404 twice
(africa/americas/asia/caribbean/europe/global/middle-east/north-america/
oceania/south-america-esim, esim-for-hotspot, esim-for-remote-work);
Playwright CLI 390px /africa-esim/ HTTP 404.

Guard: footer.php must not hardcode landing paths with no page behind them.
Fix options for owner lane (theme-build/SEO via Coordinator): create the
pages (then remove them from DEAD_PATHS with staging 200 evidence) or drop
the links until the pages exist.
"""
import pathlib

root = pathlib.Path(__file__).resolve().parents[2]
footer = (root / "wp-content/themes/chilly-premium/patterns/footer.php").read_text()

DEAD_PATHS = [
    "/africa-esim/", "/americas-esim/", "/asia-esim/", "/caribbean-esim/",
    "/europe-esim/", "/global-esim/", "/middle-east-esim/",
    "/north-america-esim/", "/oceania-esim/", "/south-america-esim/",
    "/esim-for-hotspot/", "/esim-for-remote-work/",
]
dead_linked = [p for p in DEAD_PATHS if p in footer]
assert not dead_linked, (
    f"ALP-71: footer.php links landing pages that 404 on staging: {dead_linked}"
)
print("ALP-71 footer landing links pass")
