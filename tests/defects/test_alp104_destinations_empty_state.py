#!/usr/bin/env python3
"""ALP-104: /all-destinations/ chips/filter zero-result empty-state + count.
Legacy .chilly-destinations markup is page content (not in repo); cpui.js
(which loads there) must inject/toggle an empty-state with a way back,
make the chip row wrap (Fixed Data clipped at 390), and keep the
/destinations/ header count in sync with the filtered grid.
"""
import pathlib, sys
root = pathlib.Path(__file__).resolve().parents[2]
js = (root/'wp-content/plugins/chilly-premium-ui/assets/js/cpui.js').read_text()
checks = {
 'legacy root selector': ".chilly-destinations" in js,
 'empty-state element': 'data-alp104-empty' in js and 'No destinations match your search.' in js,
 'empty-state role=status': "setAttribute('role', 'status')" in js or 'role="status"' in js,
 'way back button': 'View all destinations' in js,
 'way back resets chip+search': "data-filter=\"all\"" in js or "data-filter='all'" in js or '[data-filter="all"]' in js,
 'sync on chip click': 'chilly-dest-tabs' in js,
 'sync on search input': 'chilly-dest-search' in js,
 'visible-card counting': 'chilly-dest-card' in js,
 'chip row wraps': "flexWrap = 'wrap'" in js or 'flexWrap="wrap"' in js or "flex-wrap:wrap" in js,
 'destinations count sync': 'cpui-section-head' in js and "destination" in js and 'visible' in js,
}
fails=[k for k,v in checks.items() if not v]
print('FAIL ALP-104:',fails) if fails else print('PASS ALP-104 destinations empty-state')
sys.exit(1 if fails else 0)
