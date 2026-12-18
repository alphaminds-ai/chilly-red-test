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

// ALP-58: mislabels both ways + unknown + FUP context (restored).
assert_true(cpui_plan_classify('10 GB') === 'fixed', 'ALP-58 fixed amount');
assert_true(cpui_plan_classify('Unlimited') === 'unlimited', 'ALP-58 unlimited');
assert_true(cpui_plan_classify('Unlimited validity 10 GB') === 'fixed', 'ALP-58 unlimited validity is fixed data');
assert_true(cpui_plan_classify('Not unlimited 10 GB') === 'fixed', 'ALP-58 negated unlimited is fixed');
assert_true(cpui_plan_classify('Unlimited 1 GB/day then 512 kbps') === 'unlimited', 'ALP-58 daily amount beside unlimited');
assert_true(cpui_plan_classify('1 GB/day') === 'unknown', 'ALP-58 daily amount alone unknown');
assert_true(cpui_plan_classify('High speed') === 'unknown', 'ALP-58 garbage label unknown, not hard-stop');
assert_true(cpui_plan_classify('0 GB') === 'unknown', 'ALP-58 zero amount unknown');
assert_true(strpos(cpui_plan_terms_notice('High speed'), 'Data terms not stated') === 0, 'ALP-58 garbage notice honest');
assert_true(cpui_extract_fup_speed('Unlimited 100 Mbps') === '', 'ALP-58 line speed is not FUP cap');
assert_true(cpui_extract_fup_speed('Unlimited then 512 kbps') === '512 kbps', 'ALP-58 throttled speed is FUP cap');
assert_true(cpui_extract_daily_allowance('Unlimited 1 GB/day') === '1 GB/day', 'ALP-58 daily extraction');
$nodaily = cpui_plan_terms_notice('Unlimited', '512 kbps');
assert_true(strpos($nodaily, 'daily allowance not stated') !== false, 'ALP-58 no invented daily allowance');
// ALP-58 fixed allowance + stated reduced speed: disclose, no hard-stop claim.
$throttled = cpui_plan_terms_notice('10 GB', '512 kbps');
assert_true(strpos($throttled, 'then reduced speed 512 kbps') !== false, 'ALP-58 fixed then reduced speed shown');
assert_true(strpos($throttled, 'Hard stop') === false, 'ALP-58 throttled fixed is not hard-stop copy');
echo "unit ok\n";
