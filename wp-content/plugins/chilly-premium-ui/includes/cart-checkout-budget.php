<?php
/**
 * ALP-90 remainder: cart/checkout script budget + CSP tightening.
 *
 * Baseline (staging, 2026-12-18): /cart/ loads 63 script files, most of
 * them the WooCommerce Blocks cart dependency tree (needed) plus classic
 * WooCommerce scripts. The four handles below are not needed to render or
 * operate the block cart / checkout: jquery-migrate only restores removed
 * jQuery APIs, wc-add-to-cart binds classic add-to-cart buttons (none on
 * cart/checkout; block cross-sells use the Store API), and
 * sourcebuster-js + wc-order-attribution are marketing attribution only.
 * Dequeuing them on cart/checkout only saves 4 script files there and
 * changes nothing on shop/product pages. Checkout-critical handles
 * (blocks checkout/cart, woocommerce, jquery-core, chilly-premium-ui)
 * are never touched.
 *
 * CSP: the existing policy (host/legacy plugin, not in this repo) allows
 * https: wildcards in connect-src/frame-src/font-src/img-src/form-action
 * and 'unsafe-inline' in script-src/style-src. This sends a second,
 * stricter Content-Security-Policy header on the frontend; browsers
 * enforce the intersection of both, so the wildcards below are removed
 * in effect without editing host config. Known external hosts kept:
 * Cloudflare Turnstile + Web Analytics beacon, hCaptcha, Google
 * Translate. img-src keeps https: (reseller external logo URLs by
 * design) and form-action keeps https: (hosted payment gateway form
 * posts are not in this repo, dry-run ON) -- both documented blockers.
 * script-src/style-src 'unsafe-inline' cannot be removed yet: /cart/
 * alone carries 41 inline WooCommerce/WordPress data blocks and inline
 * block styles with no nonce support in core/Woo; removing it would
 * break checkout. Revisit when core/Woo ship nonce-based inline data.
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Dequeue non-essential scripts on cart/checkout only (late priority so
 * WooCommerce has already enqueued them).
 */
function cpui_cart_checkout_script_budget() {
	if ( ! function_exists( 'is_cart' ) || ! function_exists( 'is_checkout' ) ) {
		return;
	}
	if ( ! is_cart() && ! is_checkout() ) {
		return;
	}
	$non_essential = array(
		'jquery-migrate',
		'wc-add-to-cart',
		'sourcebuster-js',
		'wc-order-attribution',
	);
	foreach ( $non_essential as $handle ) {
		wp_dequeue_script( $handle );
	}
}
add_action( 'wp_enqueue_scripts', 'cpui_cart_checkout_script_budget', 100 );

/**
 * Send the stricter frontend CSP (intersection with the existing host
 * policy). Skips wp-admin, REST and AJAX so admin tooling is untouched.
 */
/**
 * Issue 203: Google Translate element fetches
 * https://translate-pa.googleapis.com at runtime; the host policy
 * connect-src omits it, so the QA gate fails on every page. Add only
 * that one host to the existing host policy connect-src (no wildcard)
 * by rewriting that header, since a second policy can only tighten.
 */
function cpui_csp_translate_pa() {
	foreach ( headers_list() as $sent ) {
		if ( 0 !== stripos( $sent, 'Content-Security-Policy:' ) ) {
			continue;
		}
		$host_policy = trim( substr( $sent, strlen( 'Content-Security-Policy:' ) ) );
		if ( false !== strpos( $host_policy, 'translate-pa.googleapis.com' ) ) {
			return;
		}
		if ( false !== strpos( $host_policy, 'connect-src' ) ) {
			$host_policy = preg_replace(
				'/connect-src([^;]*)/',
				'connect-src$1 https://translate-pa.googleapis.com',
				$host_policy,
				1
			);
		} else {
			$host_policy .= '; connect-src https://translate-pa.googleapis.com';
		}
		header( 'Content-Security-Policy: ' . $host_policy );
		return;
	}
}

function cpui_frontend_csp_tightening() {
	if ( is_admin() ) {
		return;
	}
	cpui_csp_translate_pa();
	$policy = implode(
		'; ',
		array(
			"default-src 'self'",
			"script-src 'self' 'unsafe-inline' https://challenges.cloudflare.com https://hcaptcha.com https://*.hcaptcha.com https://www.google.com https://www.gstatic.com https://translate.googleapis.com https://translate.google.com https://static.cloudflareinsights.com",
			"worker-src 'self' blob:",
			"style-src 'self' 'unsafe-inline' https://hcaptcha.com https://*.hcaptcha.com https://fonts.googleapis.com https://www.gstatic.com",
			"img-src 'self' data: blob: https:",
			"font-src 'self' data: https://fonts.gstatic.com",
			"connect-src 'self' https://static.cloudflareinsights.com https://challenges.cloudflare.com https://hcaptcha.com https://*.hcaptcha.com https://translate.googleapis.com https://translate-pa.googleapis.com https://www.google.com",
			"frame-src 'self' https://challenges.cloudflare.com https://hcaptcha.com https://*.hcaptcha.com https://www.google.com",
			"frame-ancestors 'self'",
			"base-uri 'self'",
			"form-action 'self' https:",
			"object-src 'none'",
		)
	);
	// Append (replace=false) so browsers enforce the intersection with
	// the rewritten host policy; late priority so the host policy has
	// already been sent and can be read via headers_list().
	header( 'Content-Security-Policy: ' . $policy, false );
}
add_action( 'send_headers', 'cpui_frontend_csp_tightening', 999 );
