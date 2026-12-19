import pathlib,sys
r=pathlib.Path(__file__).resolve().parents[2]
g=(r/'wp-content/plugins/chilly-premium-ui/includes/guards.php').read_text()
h=(r/'wp-content/plugins/chilly-premium-ui/includes/helpers.php').read_text()
s=(r/'wp-content/plugins/chilly-premium-ui/includes/shortcodes.php').read_text()
q=(r/'scripts/qa_gate.mjs').read_text()
fails=[]
for x in ['cpui_search_destination_term','cpui_guard_search_destination_route','united-arab-emirates','united-states','united-kingdom',"'india'"]:
    if x not in g: fails.append('guards missing '+x)
if 'cpui_destination_aliases' not in h: fails.append('helpers aliases missing')
for x in ['search-journey','India','UAE','United']:
    if x not in q: fails.append('qa_gate missing '+x)
# Issue #177: hero autocomplete must suggest aliases (UAE/UK/USA), not only
# full destination names, derived live from the destination categories.
if 'cpui_destination_aliases( $term )' not in s: fails.append('hero datalist missing alias options (#177)')
if 'label="<?php echo esc_attr( $term->name ); ?>"' not in s: fails.append('hero datalist alias options missing destination label (#177)')
# Issue #177: a unique name prefix (United Arab, Jap) must resolve to that
# destination; an ambiguous prefix (United) must not silently pick one.
if 'cpui_search_unique_prefix_term' not in g: fails.append('guards missing unique-prefix resolution (#177)')
if '1 === count( $matches )' not in g: fails.append('guards unique-prefix must require exactly one match (#177)')
print('FAIL',fails) if fails else print('search routing PASS')
sys.exit(1 if fails else 0)
