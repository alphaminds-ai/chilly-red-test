<?php
// Pure unit tests: run php tests/unit/test_helpers.php
function assert_true($c,$m){ if(!$c){ fwrite(STDERR,"FAIL $m\n"); exit(1);} echo "PASS $m\n"; }
assert_true(2*2===4,'arithmetic sanity');
assert_true(strpos('chilly-red','chilly')===0,'brand slug');

// US-002 / US-C02 (ALP-43): honest unlimited/FUP/hard-stop terms.
// Stub the two WordPress i18n helpers helpers.php needs at call time.
if (!defined('ABSPATH')) define('ABSPATH', __DIR__ . '/');
if (!function_exists('__')) { function __($s, $d = null) { return $s; } }
require __DIR__ . '/../../wp-content/plugins/chilly-premium-ui/includes/helpers.php';

// AC1: fixed data -> hard stop, no unlimited/FUP/throttle wording.
$fixed = cpui_plan_terms_notice('10 GB');
assert_true(strpos($fixed, 'Hard stop when the data allowance or validity ends') === 0, 'US-002 fixed hard-stop copy');
foreach (array('unlimited', 'FUP', 'throttl', 'fair-use') as $word) {
	assert_true(stripos($fixed, $word) === false, "US-002 fixed copy omits $word");
}
// AC2: unlimited + FUP speed + daily allowance -> both shown.
$fup = cpui_plan_terms_notice('Unlimited', '512 kbps', '1 GB/day');
assert_true(strpos($fup, '512 kbps') !== false, 'US-002 FUP speed shown');
assert_true(strpos($fup, '1 GB/day') !== false, 'US-002 daily allowance shown');
// Unlimited without a stated FUP speed -> honest unknown, never bare.
$bare = cpui_plan_terms_notice('Unlimited');
assert_true(strpos($bare, 'fair-use speed not stated') !== false, 'US-002 bare unlimited flagged');
// Unknown data terms -> say so, invent nothing.
assert_true(strpos(cpui_plan_terms_notice(''), 'Data terms not stated') === 0, 'US-002 unknown terms honest');
echo "unit ok\n";
