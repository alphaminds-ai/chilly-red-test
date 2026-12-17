#!/usr/bin/env python3
"""qa_gate currency sweep + bottom-nav false failures (CI PR20/PR21 2026-12-17).

Currency select change navigates (?chilly_cur_set=AED): exercising selects
inside one page.evaluate died with 'Execution context was destroyed' and the
aborted redirect hop counted as failed request. Bottom nav is mobile-only
(hidden desktop -> bottom-nav-empty) and active state was demanded on pages
that are not nav items (destination/checkout/support). Sweep also ran on the
post-checkout-journey page instead of the intended page.
"""
import pathlib, sys
root = pathlib.Path(__file__).parents[2]
gate = (root / 'scripts/qa_gate.mjs').read_text()
fails = []
for token in ['bottom-nav-missing-mobile', 'bottom-nav-no-active-state',
              'bottom-nav-wrong-active', 'bottom-nav-dummy', 'select-no-effect',
              'toggle-no-effect', 'isNavigationRequest', 'navCount',
              'ERR_ABORTED', 'resourceType']:
    if token not in gate:
        fails.append(f'qa_gate missing {token}')
# Selects must be exercised from Node (navigation-tolerant), not only in-page.
if 'selCount' not in gate:
    fails.append('qa_gate selects not exercised Node-side (selCount)')
print('FAIL', fails) if fails else print('qa_gate currency/bottomnav PASS')
sys.exit(1 if fails else 0)
