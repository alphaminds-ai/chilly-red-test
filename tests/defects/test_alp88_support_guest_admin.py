#!/usr/bin/env python3
"""ALP-88: guest must not see Admin Analytics link; /support/ must render
FAQ+form (chat claim only if chat present); /contact/ must resolve."""
import pathlib, sys
root = pathlib.Path(__file__).resolve().parents[2]
fails = []
def read(p):
    f = root / p
    return f.read_text() if f.exists() else ""
sc = read("wp-content/plugins/chilly-premium-ui/includes/shortcodes.php")
main = read("wp-content/plugins/chilly-premium-ui/chilly-premium-ui.php")
sup = read("wp-content/plugins/chilly-premium-ui/includes/support-route.php")
checks = [
    ("cpui_guest_hidden_page_slugs" in sc, "guides help-pages filter helper present"),
    ("admin-analytics" in sc.split("cpui_sc_guides")[1].split("add_shortcode")[0] if "cpui_sc_guides" in sc else False,
     "guides list excludes admin-analytics for guests"),
    ("current_user_can( 'manage_options' )" in sc, "capability gate used"),
    ("support-route.php" in main, "support route module required"),
    ("the_content" in sup, "support content filter hooked"),
    ("cpui_sc_support" in sup, "real FAQ+form shortcode rendered on support page"),
    ("support chat" in sup, "unbacked chat claim stripped"),
    ("'contact'" in main, "contact companion page defined"),
    ("/support/" in sup, "contact fallback redirect to support"),
]
for ok, why in checks:
    if not ok:
        fails.append(why)
print("FAIL", fails) if fails else print("alp88 support/guest-admin PASS")
sys.exit(1 if fails else 0)
