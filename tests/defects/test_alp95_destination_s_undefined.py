#!/usr/bin/env python3
"""ALP-95 destination pageerror ReferenceError: s is not defined (2026-12-18).

Root cause: PR #31 (ALP-67/ALP-95 More null-guard) blanket str_replace of
"b.addEventListener('click'" -> "if(b&&s)b.addEventListener('click'" in the
theme output buffer also rewrote the destination plan script's forEach
handlers ([data-step]/[data-qty]/[data-plan-filter]/[data-tab]), where `s`
only exists inside render()/submitPlan() -> ReferenceError x2/combo on
/destination/united-arab-emirates/ and those controls never bind (dummy).
Fix: scope the guard to the More handler's unique context
(stopPropagation + s.classList.toggle). This test asserts the blanket
search is gone, the scoped pair is present, and node-executes the guarded
More snippet (elements absent) + destination forEach snippet asserting no
throw and all 4 plan handlers bind. Red on pre-fix main.
"""
import pathlib, subprocess, sys, tempfile

root = pathlib.Path(__file__).parents[2]
php = (root / 'wp-content/themes/chilly-premium/functions.php').read_text()
fails = []

scoped_search = ("b.addEventListener('click',function(e){e.stopPropagation();"
                 "var o=s.classList.toggle('open')")
scoped_replace = "if(b&&s)" + scoped_search
if scoped_search not in php:
    fails.append('functions.php missing scoped More guard search context')
if scoped_replace not in php:
    fails.append('functions.php missing scoped More guard replacement')
# Blanket search entry (exact quoted string) must not return.
if '"b.addEventListener(\'click\'",' in php or "'b.addEventListener(\\'click\\''," in php:
    fails.append('blanket b.addEventListener guard search still present (rewrites destination plan handlers)')

if not fails:
    guards = [
        (scoped_search, scoped_replace),
        ("function closeMore(){s.classList",
         "function closeMore(){if(!s||!b)return;s.classList"),
        ("if(!s.contains(e.target))", "if(!s||!s.contains(e.target))"),
    ]
    # Exact legacy More snippet + destination plan forEach handlers (staging).
    html = (
        "var b=document.getElementById('chilly-more-btn'),"
        "s=document.getElementById('chilly-more-sheet');\n"
        "function closeMore(){s.classList.remove('open');"
        "b.classList.remove('active');b.setAttribute('aria-expanded','false');}\n"
        "function closeChat(){}\n"
        "b.addEventListener('click',function(e){e.stopPropagation();"
        "var o=s.classList.toggle('open');b.setAttribute('aria-expanded',o);"
        "b.classList.toggle('active',o);if(o)closeChat();});\n"
        "document.addEventListener('click',function(e){"
        "if(!s.contains(e.target)){closeMore();}});\n"
        "(function(){\n"
        "document.querySelectorAll('[data-step]').forEach(function(b){"
        "b.addEventListener('click',function(){});});\n"
        "document.querySelectorAll('[data-qty]').forEach(function(b){"
        "b.addEventListener('click',function(){});});\n"
        "document.querySelectorAll('[data-plan-filter]').forEach(function(b){"
        "b.addEventListener('click',function(){});});\n"
        "document.querySelectorAll('[data-tab]').forEach(function(b){"
        "b.addEventListener('click',function(){});});\n"
        "})();\n"
    )
    for search, replace in guards:
        html = html.replace(search, replace)
    if html.count('if(b&&s)') != 1:
        fails.append(f"guard applied {html.count('if(b&&s)')}x, expected exactly 1 (More only)")
    harness = (
        "var bound=0,handlers={};\n"
        "global.document={getElementById:function(){return null;},"
        "addEventListener:function(t,f){handlers[t]=f;},"
        "querySelectorAll:function(){return [{addEventListener:function(){bound++;}}];}};\n"
        + html
        + "handlers.click({target:{}});\n"
        + "if(bound!==4){console.error('plan handlers bound='+bound);process.exit(2);}\n"
        + "console.log('alp95 scoped guard ok bound=4');\n"
    )
    with tempfile.NamedTemporaryFile('w', suffix='.js', delete=False) as f:
        f.write(harness); path = f.name
    r = subprocess.run(['node', path], capture_output=True, text=True)
    if r.returncode or 'alp95 scoped guard ok' not in r.stdout:
        fails.append(f'guarded snippets threw or handlers unbound: {r.stderr[-300:]} {r.stdout[-200:]}')

print('FAIL', fails) if fails else print('alp95 destination s-undefined scoped guard PASS')
sys.exit(1 if fails else 0)
