<?php
// US-005 (#145) pure unit tests: php tests/payments/test_us005_payment_recovery.php
function assert_true($c, $m) { if (!$c) { fwrite(STDERR, "FAIL $m\n"); exit(1); } echo "PASS $m\n"; }
if (!defined('ABSPATH')) define('ABSPATH', __DIR__ . '/');
require __DIR__ . '/../../wp-content/plugins/chilly-payments-nowpayments/chilly-payments-nowpayments.php';

// AC1: visible only when enabled AND configured (fail-closed).
assert_true(chilly_payments_gateway_visible(true, true) === true, 'us005 visible when enabled+configured');
assert_true(chilly_payments_gateway_visible(false, true) === false, 'us005 hidden when disabled');
assert_true(chilly_payments_gateway_visible(true, false) === false, 'us005 hidden when not configured');
assert_true(chilly_payments_gateway_visible(false, false) === false, 'us005 hidden when neither');
$gateways = array('nowpayments' => 'NP', 'cod' => 'COD');
assert_true(chilly_payments_filter_gateways($gateways, false) === array('cod' => 'COD'), 'us005 filter removes gateway when unconfigured');
assert_true(chilly_payments_filter_gateways($gateways, true) === $gateways, 'us005 filter keeps gateway when configured');

// AC2: recovery state; paid-ish orders never retryable (no double-charge).
assert_true(chilly_payments_recovery('failed', '') === array('state' => 'failed', 'retryable' => true), 'us005 failed order retryable');
assert_true(chilly_payments_recovery('pending', 'expired') === array('state' => 'expired', 'retryable' => true), 'us005 expired payment retryable');
assert_true(chilly_payments_recovery('pending', 'failed')['retryable'] === true, 'us005 failed payment retryable');
foreach (array('processing', 'completed', 'on-hold', 'refunded') as $s) {
    assert_true(chilly_payments_recovery($s, 'expired')['retryable'] === false, "us005 $s never retryable");
}
assert_true(chilly_payments_recovery('pending', '')['retryable'] === false, 'us005 pending without failure not retryable');

// AC2: exact summary the customer sees on return.
$summary = chilly_payments_recovery_summary(
    array(array('plan' => 'UAE 10GB', 'days' => 30, 'qty' => 2)),
    '59.40', 'USD'
);
assert_true($summary === 'UAE 10GB · 30 days · qty 2 · total 59.40 USD', 'us005 exact plan/days/qty/total summary');

// AC2: retry idempotency — same order+amount reuses key, changed amount differs.
$k1 = chilly_payments_idempotency_key(123, '59.40', 'USD');
assert_true($k1 === chilly_payments_idempotency_key(123, '59.40', 'usd'), 'us005 retry reuses idempotency key');
assert_true($k1 !== chilly_payments_idempotency_key(123, '60.00', 'USD'), 'us005 changed amount new key');
assert_true($k1 !== chilly_payments_idempotency_key(124, '59.40', 'USD'), 'us005 different order new key');

// AC3: IPN fail-closed on signature/amount/currency/payment-id/replay.
$payload = array('payment_id' => 'sim-1', 'pay_amount' => '59.40', 'pay_currency' => 'usd', 'payment_status' => 'finished');
$sig = chilly_payments_ipn_signature($payload, 'test-ipn-key');
$expect = array('payment_id' => 'sim-1', 'amount' => '59.40', 'currency' => 'USD');
assert_true(chilly_payments_ipn_accept($payload, $sig, 'test-ipn-key', $expect, array()) === true, 'us005 valid simulated IPN accepted');
assert_true(chilly_payments_ipn_accept($payload, 'deadbeef', 'test-ipn-key', $expect, array()) === false, 'us005 bad signature rejected');
$tampered = $payload; $tampered['pay_amount'] = '1.00';
assert_true(chilly_payments_ipn_accept($tampered, chilly_payments_ipn_signature($tampered, 'test-ipn-key'), 'test-ipn-key', $expect, array()) === false, 'us005 amount mismatch rejected');
$wrong_cur = $payload; $wrong_cur['pay_currency'] = 'eur';
assert_true(chilly_payments_ipn_accept($wrong_cur, chilly_payments_ipn_signature($wrong_cur, 'test-ipn-key'), 'test-ipn-key', $expect, array()) === false, 'us005 currency mismatch rejected');
$wrong_id = $payload; $wrong_id['payment_id'] = 'sim-2';
assert_true(chilly_payments_ipn_accept($wrong_id, chilly_payments_ipn_signature($wrong_id, 'test-ipn-key'), 'test-ipn-key', $expect, array()) === false, 'us005 payment-id mismatch rejected');
assert_true(chilly_payments_ipn_accept($payload, $sig, 'test-ipn-key', $expect, array('sim-1')) === false, 'us005 replayed payment-id rejected');
assert_true(chilly_payments_ipn_accept($payload, $sig, '', $expect, array()) === false, 'us005 missing IPN key rejected fail-closed');
echo "us005 payments ok\n";
