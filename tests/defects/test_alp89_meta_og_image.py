#!/usr/bin/env python3
"""ALP-89: meta description missing 9/20, og/twitter image missing 19/19 (staging).

Root cause (probed 2026-12-18): no repo code emits meta description or
og/twitter image. Host-only legacy chilly-ui emits og:type/site_name/title/
description/url + twitter:card/title/description (no image) and a meta
description only on the front page.

Fix contract (repo code, standalone mu-plugin so ALP-86/102/85 files are
untouched and no activation step is needed on deploy):
- wp-content/mu-plugins/chilly-seo-meta.php hooks wp_head and emits ONLY
  the missing tags: meta description (skipped on front page, where legacy
  already emits one -- no duplicates), og:image(+alt), twitter:image(+alt).
  It must not emit og:title/og:description/twitter:card (legacy owns them).
- Description derived from existing content: post excerpt -> stripped post
  content -> term/archive description -> unique title+site fallback.
  No hardcoded product data (no prices/destinations/plans).
- Image derived: featured image -> custom logo -> site icon; absolute URL.
- Escaped output (esc_attr/esc_url); noindex/robots untouched; admin,
  feed, search and 404 skipped.
- README/CHANGELOG record ALP-89; this test wired in tests/run.py.

Static checks run in CI. Live crawl (--live, staging only) asserts every
listed page has exactly one meta description (unique), og:image and
twitter:image present and fetchable, robots noindex preserved.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
MU = ROOT / "wp-content/mu-plugins/chilly-seo-meta.php"
fails = []


def check(cond, label):
    if not cond:
        fails.append(label)


def read(p):
    return p.read_text() if p.exists() else ""


php = read(MU)
readme = read(ROOT / "README.md")
changelog = read(ROOT / "CHANGELOG.md")
run_py = read(ROOT / "tests/run.py")

check(bool(php), "mu-plugins/chilly-seo-meta.php missing")
check("add_action( 'wp_head'" in php or 'add_action( "wp_head"' in php,
      "wp_head hook missing")
for tag in ('name="description"', 'property="og:image"',
            'property="og:image:alt"', 'name="twitter:image"',
            'name="twitter:image:alt"'):
    check(tag in php, f"missing tag emission {tag}")
for dup in ('property="og:title"', 'property="og:description"',
            'name="twitter:card"', 'name="twitter:title"',
            'name="twitter:description"'):
    check(dup not in php, f"duplicate legacy-owned tag emitted {dup}")
check("is_front_page" in php,
      "front-page description skip missing (legacy already emits one)")
for fn in ("get_the_excerpt", "strip_shortcodes", "get_post_thumbnail_id",
           "get_theme_mod( 'custom_logo'", "get_site_icon_url",
           "esc_attr", "esc_url", "chilly-red-favicon.png", "file_exists"):
    check(fn in php, f"derivation/escaping missing {fn}")
for guard in ("is_admin", "is_feed", "is_search", "is_404"):
    check(guard in php, f"guard missing {guard}")
check("blog_public" not in php and "update_option" not in php
      and "robots" not in php,
      "must not touch noindex/robots/options")
check(not re.search(r"\$\s?\d|USD|AED|from\s+\d", php),
      "hardcoded price/product data in meta derivation")
check("ALP-89" in readme, "README missing ALP-89")
check("ALP-89" in changelog, "CHANGELOG missing ALP-89")
check("test_alp89_meta_og_image" in run_py, "test not wired in tests/run.py")

if "--live" in sys.argv:
    import subprocess
    pages = ["/", "/destinations/", "/support/", "/contact/", "/guides/",
             "/europe-esim/", "/asia-esim/", "/africa-esim/",
             "/esim-for-business/", "/privacy-policy/", "/cart/",
             "/my-account/"]
    descs = {}
    for page in pages:
        html = subprocess.run(
            ["curl", "-s", "--max-time", "30",
             "https://test.blackbyte.net" + page],
            capture_output=True, text=True).stdout
        head = html[:html.lower().find("</head>")] if "</head>" in html.lower() else ""
        found = re.findall(
            r'<meta[^>]+name=["\']description["\'][^>]*content=["\']([^"\']+)',
            head, re.I)
        check(len(found) == 1,
              f"{page} meta description count {len(found)} != 1")
        if found:
            descs.setdefault(found[0], []).append(page)
        for pat, label in (
                (r'property=["\']og:image["\'][^>]*content=["\']([^"\']+)', "og:image"),
                (r'name=["\']twitter:image["\'][^>]*content=["\']([^"\']+)', "twitter:image")):
            m = re.search(pat, head, re.I)
            check(bool(m), f"{page} {label} missing")
            if m:
                code = subprocess.run(
                    ["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}",
                     "--max-time", "20", m.group(1)],
                    capture_output=True, text=True).stdout
                check(code == "200", f"{page} {label} URL HTTP {code}")
        check("noindex" in head, f"{page} staging noindex lost")
    dupes = {d: p for d, p in descs.items() if len(p) > 1}
    check(not dupes, f"duplicate meta descriptions: {dupes}")

print("FAIL", fails) if fails else print("ALP-89 meta/og checks pass")
sys.exit(1 if fails else 0)
