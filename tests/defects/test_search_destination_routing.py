import pathlib,sys
r=pathlib.Path(__file__).resolve().parents[2]
g=(r/'wp-content/plugins/chilly-premium-ui/includes/guards.php').read_text()
h=(r/'wp-content/plugins/chilly-premium-ui/includes/helpers.php').read_text()
q=(r/'scripts/qa_gate.mjs').read_text()
fails=[]
for s in ['cpui_search_destination_term','cpui_guard_search_destination_route','united-arab-emirates','united-states','united-kingdom',"'india'"]:
    if s not in g: fails.append('guards missing '+s)
if 'cpui_destination_aliases' not in h: fails.append('helpers aliases missing')
for s in ['search-journey','India','UAE','United']:
    if s not in q: fails.append('qa_gate missing '+s)
print('FAIL',fails) if fails else print('search routing PASS')
sys.exit(1 if fails else 0)
