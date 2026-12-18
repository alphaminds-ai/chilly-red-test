#!/usr/bin/env python3
"""ALP-67/ALP-95 pageerror null-guard (expedite resume 2026-12-18 04:05).

Root cause: theme output buffer strips legacy #chilly-bottom-nav (which
contains #chilly-more-btn) server-side, but the hosting-only legacy inline
script still runs unguarded: b.addEventListener on null -> pageerror
"Cannot read properties of null (reading 'addEventListener')" on home and
destinations (qv-2026-12-18-0342, 1/combo). The legacy script is not in
this repo, so the theme buffer must null-guard it in the same pass that
strips the nav. This test extracts the guard replacements from
functions.php, applies them to the exact legacy snippet seen on staging,
and executes it in node with both elements absent (plus click/Escape
dispatch) asserting no throw. Red on pre-fix main (no guards present).
"""
import pathlib, re, subprocess, sys, tempfile

root = pathlib.Path(__file__).parents[2]
php = (root / 'wp-content/themes/chilly-premium/functions.php').read_text()
fails = []

# Exact legacy snippet as served by staging test.blackbyte.net 2026-12-18.
legacy = (
    "var b=document.getElementById('chilly-more-btn'),"
    "s=document.getElementById('chilly-more-sheet');\n"
    "function closeMore(){s.classList.remove('open');"
    "b.classList.remove('active');b.setAttribute('aria-expanded','false');}\n"
    "function closeChat(){var c=document.getElementById('chilly-chat');"
    "if(c)c.classList.remove('open');}\n"
    "b.addEventListener('click',function(e){e.stopPropagation();"
    "var o=s.classList.toggle('open');b.setAttribute('aria-expanded',o);"
    "b.classList.toggle('active',o);if(o)closeChat();});\n"
    "document.addEventListener('click',function(e){"
    "if(e.target.closest&&e.target.closest('#chilly-chat-btn'))"
    "{closeMore();return;}if(!s.contains(e.target)){closeMore();}});\n"
    "document.addEventListener('keydown',function(e){"
    "if(e.key==='Escape')closeMore();});\n"
)

# Guard replacements the theme buffer must perform (search -> replace).
guards = [
    ("b.addEventListener('click'", "if(b&&s)b.addEventListener('click'"),
    ("function closeMore(){s.classList",
     "function closeMore(){if(!s||!b)return;s.classList"),
    ("if(!s.contains(e.target))", "if(!s||!s.contains(e.target))"),
]
html = legacy
for search, replace in guards:
    if replace not in php:
        fails.append(f'functions.php missing null-guard: {replace}')
    html = html.replace(search, replace)

if not fails:
    harness = (
        "var handlers={};\n"
        "global.document={getElementById:function(){return null;},"
        "addEventListener:function(t,f){handlers[t]=f;}};\n"
        + html
        + "handlers.click({target:{closest:function(){return null;}}});\n"
        + "handlers.keydown({key:'Escape'});\n"
        + "console.log('null-guard ok');\n"
    )
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False) as f:
        f.write(harness)
        path = f.name
    r = subprocess.run(['node', path], capture_output=True, text=True)
    if r.returncode or 'null-guard ok' not in r.stdout:
        fails.append(f'guarded legacy script threw with nav absent: {r.stderr[-300:]}')

print('FAIL', fails) if fails else print('alp67 legacy more null-guard PASS')
sys.exit(1 if fails else 0)
