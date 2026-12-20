<?php
/**
 * Issue #215 guest affiliate landing (staging first, live parked).
 *
 * Legacy chilly-platform 301-redirects guests from /affiliate/ to
 * /my-account/affiliate/, a bare login wall with zero program info.
 * Guests get the program terms and join path here instead; signed-in
 * users are untouched (their account endpoint/dashboard still works).
 * Terms are the recorded program terms (10% commission, 10% customer
 * coupon, 30-day attribution); payouts are managed in the affiliate
 * account and no payout is submitted from this page. Dry-run ON: no
 * supplier calls, no orders, no provisioning.
 * Rollback: remove the require in chilly-premium-ui.php.
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/** Guest affiliate landing markup (also used by the dashboard shortcode). */
function cpui_affiliate_landing_html() {
	$join = esc_url( home_url( '/my-account/' ) );
	$dash = esc_url( home_url( '/my-account/affiliate/' ) );
	ob_start();
	?>
	<div class="cpui cpui-affiliate-landing">
		<div class="cpui-section-head"><h2><?php esc_html_e( 'Affiliate program', 'chilly-premium-ui' ); ?></h2></div>
		<p><?php esc_html_e( 'Earn 10% commission on eSIM plans bought through your affiliate link. Your audience gets a 10% coupon, and sales are attributed to you for 30-day attribution after their click.', 'chilly-premium-ui' ); ?></p>
		<h3><?php esc_html_e( 'How it works', 'chilly-premium-ui' ); ?></h3>
		<ol>
			<li><?php esc_html_e( 'Join free: sign in with your email code and your account is created automatically.', 'chilly-premium-ui' ); ?></li>
			<li><?php esc_html_e( 'Open Affiliate in your account to get your link and coupon.', 'chilly-premium-ui' ); ?></li>
			<li><?php esc_html_e( 'Share your link; commission terms and payouts are managed in your affiliate account. No payout is submitted from this page.', 'chilly-premium-ui' ); ?></li>
		</ol>
		<p>
			<a class="cpui-btn cpui-btn-primary" href="<?php echo $join; // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped -- esc_url above. ?>"><?php esc_html_e( 'Join the affiliate program', 'chilly-premium-ui' ); ?></a>
			<a class="cpui-btn" href="<?php echo $dash; // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped -- esc_url above. ?>"><?php esc_html_e( 'Already an affiliate? Open your dashboard', 'chilly-premium-ui' ); ?></a>
		</p>
		<p class="cpui-muted"><?php esc_html_e( 'Questions? Email partners@chilly.red.', 'chilly-premium-ui' ); ?></p>
	</div>
	<?php
	return ob_get_clean();
}

/** True only for a guest on the exact /affiliate/ path. */
function cpui_is_guest_affiliate_path() {
	if ( is_admin() || is_user_logged_in() ) {
		return false;
	}
	$path = isset( $_SERVER['REQUEST_URI'] )
		? trim( (string) parse_url( sanitize_text_field( wp_unslash( $_SERVER['REQUEST_URI'] ) ), PHP_URL_PATH ), '/' )
		: '';
	return 'affiliate' === $path;
}

/** Render the guest landing and stop; never redirects to the login wall. */
function cpui_affiliate_render_landing() {
	status_header( 200 );
	nocache_headers();
	if ( did_action( 'init' ) && function_exists( 'get_header' ) ) {
		get_header();
		echo '<main id="main" class="cpui-affiliate-main">';
		echo cpui_affiliate_landing_html(); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped -- escaped in builder.
		echo '</main>';
		get_footer();
	} else {
		// Legacy redirect fired before init/theme setup: minimal
		// standalone document with the same escaped landing markup.
		echo '<!DOCTYPE html><html><head><meta charset="utf-8">';
		echo '<meta name="viewport" content="width=device-width, initial-scale=1">';
		echo '<title>' . esc_html__( 'Affiliate program', 'chilly-premium-ui' ) . '</title></head><body>';
		echo '<main id="main" class="cpui-affiliate-main">';
		echo cpui_affiliate_landing_html(); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped -- escaped in builder.
		echo '</main></body></html>';
	}
	exit;
}

/**
 * Guests on the exact /affiliate/ path see the landing, not the login
 * wall. Round 2 (2026-12-20 staging repro): template_redirect priority
 * 0 never won — the legacy 301 to /my-account/affiliate/ still fired
 * (POST/no-cache too, so not LiteSpeed cache; PR #349 assets deployed).
 * Legacy handlers emit before template_redirect (see guards.php ALP-86),
 * so intercept the redirect itself via wp_redirect, with an earliest
 * template_redirect as fallback. Signed-in users and every other
 * path/redirect are untouched.
 */
add_filter( 'wp_redirect', 'cpui_affiliate_intercept_login_wall', -9999 );
function cpui_affiliate_intercept_login_wall( $location ) {
	if ( ! cpui_is_guest_affiliate_path() ) {
		return $location;
	}
	$target = trim( (string) parse_url( (string) $location, PHP_URL_PATH ), '/' );
	if ( 'my-account/affiliate' === $target ) {
		cpui_affiliate_render_landing();
	}
	return $location;
}

add_action( 'template_redirect', 'cpui_affiliate_guest_landing', -9999 );
function cpui_affiliate_guest_landing() {
	if ( cpui_is_guest_affiliate_path() ) {
		cpui_affiliate_render_landing();
	}
}
