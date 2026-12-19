#!/usr/bin/env python3
"""Issue #198: guide articles must render the universal shell.

Root cause: cpui_guard_seo_uniform_shell (ALP-86) rewrites the legacy
standalone document (header.top, no data-theme, broken empty-src logo,
non-uniform footer) to the one universal header/footer/bottom-nav, but
its scope is only the four SEO slugs + locale home. Guide articles
(/guides/<slug>/) are the same legacy document outside that scope:
0 currency/language/theme controls, dark renders light with
near-invisible headings, og:image missing (ALP-89 emits on wp_head,
which legacy documents never fire).

Fix contract: extend scope to guide articles only (one path segment
after guides/, locale prefix allowed; the /guides/ index is #199),
keep the legacy-header stand-down, inject og:image only when absent
(escaped absolute logo URL, never duplicate), dark heading/list ink.
"""
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
guards = (ROOT / "wp-content/plugins/chilly-premium-ui/includes/guards.php").read_text()
plugin = (ROOT / "wp-content/plugins/chilly-premium-ui/chilly-premium-ui.php").read_text()
run = (ROOT / "tests/run.py").read_text()
readme = (ROOT / "README.md").read_text()
changelog = (ROOT / "CHANGELOG.md").read_text()

fails = []

def check(cond, label):
    if not cond:
        fails.append(label)

# T-198-1/4: scope is guide articles only, stand-down preserved.
check("preg_match( '#^guides/[^/]+$#', $stripped )" in guards,
      "guide-article scope (guides/<one-segment>) missing from shell guard")
check("cpui_guard_seo_slugs()" in guards, "existing SEO slug scope removed")
check('<header class="top">' in guards,
      "must stand down unless legacy header.top present (no double-wrap)")
for token in ("data-chilly-currency", "data-theme-toggle",
              "data-chilly-language", "chilly-logo__img",
              "chilly-site-footer", 'class="chilly-bottom-nav"'):
    check(token in guards, f"universal shell control missing: {token}")

# T-198-2: data-theme bootstrap + readable dark article text.
check("cpui-seo-theme-bootstrap" in guards, "data-theme bootstrap missing")
check('html[data-theme="dark"] main h1' in guards,
      "dark guide heading ink missing (near-invisible headings)")
check('html[data-theme="dark"] main li' in guards,
      "dark guide list ink missing")

# T-198-3: og:image injected only when absent, escaped absolute URL.
check("false === strpos( $html, 'property=\"og:image\"' )" in guards,
      "og:image must be injected only when absent (never duplicate)")
check('<meta property="og:image" content="' in guards,
      "og:image meta emission missing")
check("esc_url( $logo )" in guards, "og:image URL must be escaped")

# Release bookkeeping.
import re as _re
_vm = _re.search(r"Version:\s+(\d+)\.(\d+)\.(\d+)", plugin)
_cm = _re.search(r"define\( 'CPUI_VERSION', '(\d+)\.(\d+)\.(\d+)' \)", plugin)
check(bool(_vm) and tuple(map(int, _vm.groups())) >= (1, 1, 41),
      "plugin version not bumped to at least 1.1.41")
check(bool(_cm) and tuple(map(int, _cm.groups())) >= (1, 1, 41),
      "CPUI_VERSION not bumped to at least 1.1.41")
check(bool(_vm and _cm) and _vm.groups() == _cm.groups(),
      "plugin header and CPUI_VERSION disagree")
check("#198" in changelog, "CHANGELOG missing #198")
check("#198" in readme, "README missing #198")
check("test_issue198_guide_uniform_shell" in run,
      "test not wired into tests/run.py")

print("FAIL #198: " + "; ".join(fails)) if fails else print("#198 guide shell checks pass")
sys.exit(1 if fails else 0)
