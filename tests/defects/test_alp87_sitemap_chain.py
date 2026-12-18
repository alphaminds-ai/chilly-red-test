#!/usr/bin/env python3
"""ALP-87 sitemap chain dead: index+children must serve valid XML from
native published content, admin/private pages excluded. Static gate;
staging smoke verifies live 200/XML/loc."""
import pathlib, sys
root = pathlib.Path(__file__).resolve().parents[2]
fails = []
def read(p):
    f = root / p
    return f.read_text() if f.exists() else ""
sm = read("wp-content/plugins/chilly-premium-ui/includes/sitemap.php")
main = read("wp-content/plugins/chilly-premium-ui/chilly-premium-ui.php")
for token, why in [
    ("sitemap.php", "sitemap module required by plugin"),
    ("template_redirect", "sitemap route hooked"),
    ("sitemap.xml", "index alias handled"),
    ("wp-sitemap.xml", "core index name handled"),
    ("sitemap_index.xml", "SEO-plugin index name handled"),
    ("page-sitemap.xml", "page child handled"),
    ("product-sitemap.xml", "product child handled"),
    ("application/xml", "XML content type"),
    ("<sitemapindex", "index XML emitted"),
    ("<urlset", "urlset XML emitted"),
    ("<loc>", "loc entries emitted"),
    ("get_posts", "native WP data, nothing hardcoded"),
    ("post_status", "published only"),
    ("admin-analytics", "admin page excluded from sitemap"),
    ("supplier-ops", "supplier ops excluded from sitemap"),
    ("esc_url", "URLs escaped"),
    ("status_header( 200 )", "explicit 200"),
]:
    hay = main if token == "sitemap.php" else sm
    if token not in hay:
        fails.append(f"missing {token!r}: {why}")
if "chilly.red" in sm and "test.blackbyte" in sm:
    fails.append("hardcoded hosts in sitemap module")
print("FAIL", fails) if fails else print("alp87 sitemap chain PASS")
sys.exit(1 if fails else 0)
