#!/usr/bin/env python3
"""ALP-87: sitemap chain must resolve on staging (test.blackbyte.net).

Defect (QV 2026-12-18 07:42): /sitemap.xml 301 -> /wp-sitemap.xml 404 HTML,
no sitemap index/children. Root cause: staging is intentionally noindex
(blog_public=0), and WordPress core sitemaps default to disabled when
blog_public is 0, so the core route returns a clean 404. The physical
robots.txt "Disallow: /" is intentional staging behaviour and must stay.

Fix contract (repo code, chilly-premium-ui):
- includes/sitemap.php forces wp_sitemaps_enabled true (late priority),
  without touching blog_public/noindex or robots.txt.
- Users sitemap provider removed (no author enumeration).
- Attachment post type excluded; transactional/private pages
  (cart/checkout/my-account/admin-analytics) excluded from page sitemap.
- Redirect-only pages excluded (QV 2026-12-18 09:20 FAIL-partial): shop
  (302 -> /all-destinations/), affiliate (301 -> /my-account/affiliate/,
  private area), esim-for-hotspot (302 -> /local-ip/). Listed locs must
  be canonical direct-200, so --live asserts nofollow 200 per loc.
- Main plugin file requires includes/sitemap.php; version bumped.
- README/CHANGELOG record ALP-87; this test is wired in tests/run.py.

Static checks run in CI. Live chain check (acceptance: GET /sitemap.xml
follow == 200 XML with >=1 child loc; children 200 valid XML; listed URLs
200; robots keeps Disallow) runs with --live against staging only.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
PLUGIN = ROOT / "wp-content/plugins/chilly-premium-ui"
fails = []


def check(cond, label):
    if not cond:
        fails.append(label)


def read(p):
    return p.read_text() if p.exists() else ""


sitemap_php = read(PLUGIN / "includes/sitemap.php")
main_php = read(PLUGIN / "chilly-premium-ui.php")
readme = read(ROOT / "README.md")
changelog = read(ROOT / "CHANGELOG.md")
run_py = read(ROOT / "tests/run.py")

check(bool(sitemap_php), "includes/sitemap.php missing")
check("wp_sitemaps_enabled" in sitemap_php, "wp_sitemaps_enabled filter missing")
check("__return_true" in sitemap_php, "sitemaps not forced enabled")
check("blog_public" not in re.sub(r"/\*.*?\*/|//[^\n]*", "", sitemap_php, flags=re.S)
      or "update_option" not in sitemap_php,
      "must not change blog_public/noindex setting")
check("update_option" not in sitemap_php, "sitemap.php must not write options")
check("wp_sitemaps_add_provider" in sitemap_php and "'users'" in sitemap_php,
      "users sitemap provider not removed")
check("wp_sitemaps_post_types" in sitemap_php and "attachment" in sitemap_php,
      "attachment post type not excluded")
check("wp_sitemaps_posts_query_args" in sitemap_php,
      "page exclusion query-args filter missing")
for slug in ("cart", "checkout", "my-account", "admin-analytics",
             "my-esims", "supplier-ops", "cpui-test-plan-terms",
             "shop", "affiliate", "esim-for-hotspot"):
    check(slug in sitemap_php, f"transactional/private slug not excluded: {slug}")
check("cpui_sitemap_duplicate_page_ids" in sitemap_php,
      "duplicate -2 page exclusion missing")
check("wp_sitemaps_posts_entry" in sitemap_php,
      "duplicate loc dedupe filter missing")
check("includes/sitemap.php" in main_php, "main plugin does not require sitemap.php")
m = re.search(r"Version:\s*([0-9.]+)", main_php)
check(bool(m) and tuple(int(x) for x in m.group(1).split(".")) >= (1, 1, 28),
      f"plugin version not bumped >=1.1.28 (got {m.group(1) if m else 'none'})")
check("ALP-87" in readme, "README missing ALP-87 entry")
check("ALP-87" in changelog, "CHANGELOG missing ALP-87 entry")
check("test_alp87_sitemap_chain" in run_py, "test not wired in tests/run.py")
for alias in ("sitemap_index.xml", "page-sitemap.xml", "post-sitemap.xml", "product-sitemap.xml"):
    check(alias in sitemap_php, f"sitemap alias not handled: {alias}")


def live(base="https://test.blackbyte.net"):
    import subprocess
    import xml.etree.ElementTree as ET

    def get(url):
        # curl CLI (honours proxy env; urllib redirect handling breaks here)
        p = subprocess.run(
            ["curl", "-sS", "-L", "--max-time", "30",
             "-A", "alp87-smoke", "-w", "\n%{http_code} %{content_type}", url],
            capture_output=True, timeout=40)
        body, _, meta = p.stdout.rpartition(b"\n")
        code, _, ctype = meta.decode(errors="replace").partition(" ")
        return int(code or 0), ctype.split(";")[0].strip(), body

    def get_nofollow(url):
        # No -L: a listed loc must be canonical direct-200, not a redirect
        # (following masked shop/affiliate/esim-for-hotspot in QV 09:20).
        p = subprocess.run(
            ["curl", "-sS", "-o", "/dev/null", "--max-time", "30",
             "-A", "alp87-smoke",
             "-w", "%{http_code} %{redirect_url}", url],
            capture_output=True, timeout=40)
        code, _, redir = p.stdout.decode(errors="replace").partition(" ")
        return int(code or 0), redir.strip()

    def locs(body):
        root = ET.fromstring(body)
        return [e.text.strip() for e in root.iter() if e.tag.endswith("}loc") and e.text]

    status, ctype, body = get(base + "/sitemap.xml")
    print(f"sitemap.xml follow: {status} {ctype} {len(body)}B")
    assert status == 200 and "xml" in ctype, "sitemap.xml not 200 XML"
    children = locs(body)
    print(f"children: {len(children)}")
    assert len(children) >= 1, "no child sitemaps"
    listed = []
    for child in children:
        s, c, b = get(child)
        urls = locs(b)
        print(f"child {child}: {s} {c} urls={len(urls)}")
        assert s == 200 and "xml" in c, f"child not 200 XML: {child}"
        listed += urls
    # Check every non-product URL plus a deterministic product sample
    # (full product catalogue would be thousands of staging requests).
    non_product = [u for u in listed if "/product/" not in u]
    product = [u for u in listed if "/product/" in u]
    sample = product[:: max(1, len(product) // 60)][:60] if product else []
    to_check = non_product + sample
    from urllib.parse import urlparse
    excluded_paths = {"/shop/", "/affiliate/", "/esim-for-hotspot/"}
    leaked = [u for u in listed if urlparse(u).path in excluded_paths]
    print(f"redirect-loc leaks: {leaked}")
    assert not leaked, f"redirect-only locs still listed: {leaked}"
    bad = []
    for url in to_check:
        try:
            s, redir = get_nofollow(url)
        except Exception as exc:  # noqa: BLE001
            bad.append((url, str(exc)))
            continue
        if s != 200:
            bad.append((url, s, redir))
    print(f"listed={len(listed)} checked-nofollow={len(to_check)} "
          f"(non-product={len(non_product)} product-sample={len(sample)}/{len(product)}) bad={bad[:10]}")
    assert not bad, f"listed URLs not direct (nofollow) 200: {bad[:10]}"
    s, _, b = get(base + "/robots.txt")
    print(f"robots.txt: {s} {b.decode(errors='replace').strip()!r}")
    assert s == 200 and b"Disallow: /" in b, "robots Disallow lost"
    print("ALP-87 live chain PASS")


if __name__ == "__main__":
    if "--live" in sys.argv:
        live()
    if fails:
        print("ALP-87 FAIL:", fails)
        sys.exit(1)
    print("ALP-87 sitemap static checks pass")
