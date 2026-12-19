<?php
/**
 * Plugin Name: Chilly Payments — NOWPayments guard (US-005)
 * Description: Fail-closed visibility + failed/expired payment recovery guard.
 *              Does not charge, provision, or read/print gateway keys.
 *              Dry-run stays ON; no live-money claim while eligibility is
 *              unresolved. Spec: specs/payments-us005-recovery.md (#145).
 */
if (!defined('ABSPATH')) {
    exit;
}

/** AC1: the option exists only when enabled AND configured. */
function chilly_payments_gateway_visible($enabled, $configured) {
    return (bool) $enabled && (bool) $configured;
}

/** Remove NOWPayments gateway ids unless configured (Woo already hides disabled). */
function chilly_payments_filter_gateways($gateways, $configured) {
    if ($configured) {
        return $gateways;
    }
    foreach (array_keys($gateways) as $id) {
        if (stripos($id, 'nowpayments') !== false) {
            unset($gateways[$id]);
        }
    }
    return $gateways;
}

/**
 * AC2: recovery decision. Paid-ish order states are never retryable, so a
 * retry can never double-charge or double-provision.
 */
function chilly_payments_recovery($order_status, $payment_status) {
    $order_status = strtolower((string) $order_status);
    $payment_status = strtolower((string) $payment_status);
    if (in_array($order_status, array('processing', 'completed', 'on-hold', 'refunded'), true)) {
        return array('state' => 'none', 'retryable' => false);
    }
    if ($payment_status === 'expired' || $order_status === 'expired') {
        return array('state' => 'expired', 'retryable' => true);
    }
    if ($payment_status === 'failed' || $order_status === 'failed') {
        return array('state' => 'failed', 'retryable' => true);
    }
    return array('state' => 'none', 'retryable' => false);
}

/** AC2: exact plan/days/qty/total shown to the customer on return. */
function chilly_payments_recovery_summary($items, $total, $currency) {
    $parts = array();
    foreach ($items as $item) {
        $days = (int) $item['days'];
        $parts[] = $item['plan'] . ($days > 0 ? ' · ' . $days . ' days' : '') . ' · qty ' . (int) $item['qty'];
    }
    return implode('; ', $parts) . ' · total ' . $total . ' ' . strtoupper((string) $currency);
}

/** AC2: same order+amount+currency reuses the key; any change mints a new one. */
function chilly_payments_idempotency_key($order_id, $total, $currency) {
    return hash('sha256', (int) $order_id . '|' . $total . '|' . strtoupper((string) $currency));
}

/** Canonical IPN signature: HMAC-SHA512 over key-sorted JSON. */
function chilly_payments_ipn_signature($payload, $ipn_key) {
    $sorted = $payload;
    ksort($sorted);
    return hash_hmac('sha512', json_encode($sorted), (string) $ipn_key);
}

/**
 * AC3: accept an IPN only when signature, amount, currency and payment-id all
 * match expectation and the payment-id was not already processed. Any doubt
 * rejects (fail-closed) and the caller must not change order state.
 */
function chilly_payments_ipn_accept($payload, $signature, $ipn_key, $expect, $seen_payment_ids) {
    if ($ipn_key === '' || $ipn_key === null || !is_array($payload)) {
        return false;
    }
    if (!hash_equals(chilly_payments_ipn_signature($payload, $ipn_key), (string) $signature)) {
        return false;
    }
    if (!isset($payload['payment_id'], $payload['pay_amount'], $payload['pay_currency'])) {
        return false;
    }
    if ((string) $payload['payment_id'] !== (string) $expect['payment_id']) {
        return false;
    }
    if (in_array((string) $payload['payment_id'], array_map('strval', $seen_payment_ids), true)) {
        return false;
    }
    if (number_format((float) $payload['pay_amount'], 2, '.', '') !== number_format((float) $expect['amount'], 2, '.', '')) {
        return false;
    }
    return strtoupper((string) $payload['pay_currency']) === strtoupper((string) $expect['currency']);
}

if (function_exists('add_filter')) {
    // Configured defaults to false: backend flips it via this filter only
    // after Sohail-entered keys exist and eligibility is confirmed.
    add_filter('woocommerce_available_payment_gateways', function ($gateways) {
        $configured = apply_filters('chilly_payments_nowpayments_configured', false);
        return chilly_payments_filter_gateways($gateways, $configured);
    });
}
if (function_exists('add_action')) {
    add_action('woocommerce_order_details_after_order_table', function ($order) {
        $recovery = chilly_payments_recovery($order->get_status(), $order->get_meta('_chilly_payment_status'));
        if (!$recovery['retryable']) {
            return;
        }
        $items = array();
        foreach ($order->get_items() as $item) {
            $items[] = array(
                'plan' => $item->get_name(),
                'days' => (int) $item->get_meta('_chilly_validity_days'),
                'qty' => $item->get_quantity(),
            );
        }
        $summary = chilly_payments_recovery_summary($items, $order->get_total(), $order->get_currency());
        echo '<div class="chilly-payment-recovery" role="alert"><p>'
            . esc_html(sprintf(__('Your payment %s. No charge was completed and nothing was provisioned.', 'chilly-payments'), $recovery['state']))
            . '</p><p>' . esc_html($summary) . '</p><p><a class="button" href="'
            . esc_url($order->get_checkout_payment_url()) . '">'
            . esc_html__('Retry payment', 'chilly-payments') . '</a></p></div>';
    });
}
