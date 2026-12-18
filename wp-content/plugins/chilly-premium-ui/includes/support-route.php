<?php
/**
 * ALP-88 support route (staging first, live parked, dry-run ON).
 *
 * The staging /support/ page body is legacy text claiming a support
 * chat that does not exist, with no form and no FAQ, and /contact/
 * 404s. The real FAQ + mailto ticket form already exists as
 * [chilly_premium_support]; this module guarantees it renders on the
 * support/contact pages whatever the stored page body says, strips
 * the unbacked chat claim, and resolves /contact/ to /support/ if
 * the companion contact page has not been created yet.
 * Rollback: remove the require in chilly-premium-ui.php.
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

add_filter( 'the_content', 'cpui_support_route_content', 99 );
function cpui_support_route_content( $content ) {
	if ( is_admin() || ! is_page( array( 'support', 'contact' ) ) ) {
		return $content;
	}
	// No chat widget is rendered on this page, so never claim one.
	$content = preg_replace(
		'#<p[^>]*>[^<]*support chat[^<]*</p>#i',
		'',
		(string) $content
	);
	if ( false === strpos( (string) $content, 'cpui-support' )
		&& function_exists( 'cpui_sc_support' ) ) {
		$content .= cpui_sc_support( array() );
	}
	return $content;
}

/** /contact/ must never 404: companion page if present, else support. */
add_action( 'template_redirect', 'cpui_contact_route', 1 );
function cpui_contact_route() {
	if ( is_admin() ) {
		return;
	}
	$path = isset( $_SERVER['REQUEST_URI'] )
		? trim( (string) parse_url( sanitize_text_field( wp_unslash( $_SERVER['REQUEST_URI'] ) ), PHP_URL_PATH ), '/' )
		: '';
	if ( 'contact' === $path && ! get_page_by_path( 'contact', OBJECT, 'page' ) ) {
		wp_safe_redirect( home_url( '/support/' ), 302 );
		exit;
	}
}
