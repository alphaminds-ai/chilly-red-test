<?php
/**
 * Issue #216 guest reseller landing (staging first, live parked).
 *
 * Guests on /reseller/ previously saw only a "Reseller Dashboard"
 * heading, a dry-run banner, a DEMO notice and a Sign in button: no
 * program, pricing or margin information and no join/apply path, and
 * nothing explaining /reseller/ (this program page) versus
 * /my-account/reseller/ (signed-in reseller tools). Guests and
 * signed-in non-resellers now get the program explanation and apply
 * path here; signed-in resellers keep their dashboard shortcode.
 * No wholesale rate is stated: pricing is shared after approval.
 * Dry-run ON: no supplier calls, no orders, no provisioning, and
 * applying by email creates no account or credit.
 * Rollback: remove the require in chilly-premium-ui.php and restore
 * the guest notice in cpui_sc_reseller_dashboard().
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/** Guest reseller landing markup (used by the dashboard shortcode). */
function cpui_reseller_landing_html() {
	$apply = esc_url( 'mailto:partners@chilly.red?subject=' . rawurlencode( 'Reseller application' ) );
	$join  = esc_url( home_url( '/my-account/' ) );
	$tools = esc_url( home_url( '/my-account/reseller/' ) );
	ob_start();
	?>
	<div class="cpui cpui-reseller-landing">
		<?php echo cpui_dry_run_banner( __( 'The reseller program is in dry-run preview: applying creates no account or credit and starts no live provisioning yet.', 'chilly-premium-ui' ) ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped -- escaped in helper. ?>
		<div class="cpui-section-head"><h2><?php esc_html_e( 'Reseller program', 'chilly-premium-ui' ); ?></h2></div>
		<p><?php esc_html_e( 'Sell Chilly travel eSIM plans to your own customers under your own storefront, without holding SIM stock. This page is the program entry point: read how it works, then apply. Your reseller tools live inside your account once you are approved.', 'chilly-premium-ui' ); ?></p>
		<h3><?php esc_html_e( 'How it works', 'chilly-premium-ui' ); ?></h3>
		<ol>
			<li><?php esc_html_e( 'Apply by email below and tell us who you sell to; we reply with the current terms.', 'chilly-premium-ui' ); ?></li>
			<li><?php esc_html_e( 'Create your account with an email login code; new accounts are created automatically when you sign in.', 'chilly-premium-ui' ); ?></li>
			<li><?php esc_html_e( 'Once approved, top up your prepaid wallet and provision eSIMs against that credit from your reseller tools.', 'chilly-premium-ui' ); ?></li>
		</ol>
		<h3><?php esc_html_e( 'Pricing and margin', 'chilly-premium-ui' ); ?></h3>
		<p><?php esc_html_e( 'You buy at wholesale pricing shared after approval, set your own markup on top, and keep the margin. There is no published rate card on this page, so no discount or margin figure is promised here. Provisioning runs against your prepaid wallet balance only, so you never sell on credit.', 'chilly-premium-ui' ); ?></p>
		<p>
			<a class="cpui-btn cpui-btn-primary" href="<?php echo $apply; // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped -- esc_url above. ?>"><?php esc_html_e( 'Apply to become a reseller', 'chilly-premium-ui' ); ?></a>
			<a class="cpui-btn" href="<?php echo $join; // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped -- esc_url above. ?>"><?php esc_html_e( 'Create your account / sign in', 'chilly-premium-ui' ); ?></a>
		</p>
		<p class="cpui-muted">
			<?php esc_html_e( 'Already a reseller? Your dashboard and tools are in your account, not on this program page:', 'chilly-premium-ui' ); ?>
			<a href="<?php echo $tools; // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped -- esc_url above. ?>"><?php esc_html_e( 'Open your reseller tools', 'chilly-premium-ui' ); ?></a>
		</p>
		<p class="cpui-muted"><?php esc_html_e( 'Questions? Email partners@chilly.red.', 'chilly-premium-ui' ); ?></p>
	</div>
	<?php
	return ob_get_clean();
}
