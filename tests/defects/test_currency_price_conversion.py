#!/usr/bin/env python3
"""ALP-67: currency selection must convert NUMBERS, not only symbols.

Staging QA 2026-12-18 02:00: EUR pill -> destination cards 3.50$/12.08$
became 3.50EUR/12.08EUR (symbol-only) while Woo plan prices converted
12.08$->11.30EUR. Root cause: cpui_from_price_label formatted the raw
DB _price via wc_price(), bypassing the product-price conversion path.
Numeric harness: stub product get_price() applies EUR rate 11.30/12.08;
category from-price + label must show converted 11.30 / 3.27, never raw.
Also: legacy .chilly-currency-select removed (not hidden), picker
navigates server conversion params, invalid codes allowlist-rejected.
"""
import pathlib, subprocess, sys, tempfile
root = pathlib.Path(__file__).parents[2]
fails = []
harness = r'''<?php
define('ABSPATH','/tmp/');
function taxonomy_exists($t){return true;}
function __($s,$d=null){return $s;}
function esc_html__($s,$d=null){return $s;}
function esc_html($s){return $s;}
function esc_url($s){return $s;}
function wp_strip_all_tags($s){return strip_tags($s);}
function number_format_i18n($n,$d=0){return number_format($n,$d);}
function wc_price($n){return number_format((float)$n,2).' EUR';} // symbol only, like staging
class P{private $raw;function __construct($r){$this->raw=$r;}
 function get_price($ctx='view'){return $ctx==='edit'?$this->raw:round($this->raw*11.30/12.08,2);}} // converted path
function wc_get_product($id){return new P($id==38?12.08:3.50);}
class DB{public $term_taxonomy='tt',$term_relationships='tr',$posts='p',$postmeta='pm';
 function get_results($q){return [(object)['term_id'=>7,'min_price'=>'12.08','product_id'=>38],
                                 (object)['term_id'=>8,'min_price'=>'3.50','product_id'=>30]];}}
$GLOBALS['wpdb']=new DB();
require $argv[1];
$prices=cpui_category_from_prices();
echo json_encode(['p7'=>$prices[7]??null,'p8'=>$prices[8]??null,
 'label'=>cpui_from_price_label(7,$prices)]),"\n";
'''
with tempfile.NamedTemporaryFile('w',suffix='.php',delete=False) as f:
    f.write(harness); hp=f.name
r=subprocess.run(['php',hp,str(root/'wp-content/plugins/chilly-premium-ui/includes/helpers.php')],
                 capture_output=True,text=True)
import json
try: out=json.loads(r.stdout.strip().splitlines()[-1])
except Exception: out={}; fails.append(f'php harness failed: {r.stdout} {r.stderr}')
if abs((out.get('p7') or 0)-11.30)>0.001: fails.append(f"from-price numeric not converted: {out.get('p7')} != 11.30 EUR")
if abs((out.get('p8') or 0)-3.27)>0.001: fails.append(f"from-price numeric not converted: {out.get('p8')} != 3.27 EUR")
if '11.30' not in str(out.get('label')): fails.append(f"label symbol-only/raw: {out.get('label')}")
js=(root/'wp-content/themes/chilly-premium/assets/js/main.js').read_text()
php=(root/'wp-content/themes/chilly-premium/functions.php').read_text()
if "searchParams.set('chilly_currency'" not in js: fails.append('picker does not navigate ?chilly_currency= server conversion')
if "querySelectorAll('select.chilly-currency-select')" not in js or '.remove()' not in js.split("querySelectorAll('select.chilly-currency-select')")[1][:200]:
    fails.append('legacy currency select not removed in guard')
if 'chilly_premium_valid_currency' not in php: fails.append('no server allowlist for currency params')
else:
    h2="<?php define('ABSPATH','/tmp/');function add_action(){}function add_filter(){}function __($s,$d=null){return $s;}require $argv[1];"
    h2+="echo json_encode([chilly_premium_valid_currency('EUR'),chilly_premium_valid_currency('ZZQ9'),chilly_premium_valid_currency('eur'),chilly_premium_valid_currency('<x>')]);"
    with tempfile.NamedTemporaryFile('w',suffix='.php',delete=False) as f: f.write(h2); hp2=f.name
    r2=subprocess.run(['php',hp2,str(root/'wp-content/themes/chilly-premium/functions.php')],capture_output=True,text=True)
    try: v=json.loads(r2.stdout.strip().splitlines()[-1])
    except Exception: v=None; fails.append(f'allowlist harness failed {r2.stdout} {r2.stderr}')
    if v!=[True,False,False,False]: fails.append(f'allowlist verdict wrong: {v}')
print('FAIL',fails) if fails else print('currency price conversion PASS (12.08->11.30, 3.50->3.27 numeric)')
sys.exit(1 if fails else 0)
