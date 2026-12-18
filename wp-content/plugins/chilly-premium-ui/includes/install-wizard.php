<?php
/**
 * ALP-105 / US-007 — QR + manual SM-DP+ code, iOS/Android install wizard.
 *
 * Native WooCommerce first: a My Account endpoint (esim-install) plus a
 * shortcode for the My eSIMs page. The install payload is read ONLY from
 * server-side order meta (_chilly_esim_install, written by the supplier
 * adapter when provisioning completes) after an ownership check. It is
 * never taken from request parameters, never logged, and the QR is
 * rendered locally in the browser (cpui.js) — no external QR service
 * ever receives the activation code.
 *
 * Dry-run ON: with no provisioned payload the wizard shows an honest
 * unavailable state. A clearly labelled DEMO payload (demo.invalid)
 * is shown only to a signed-in user who asks for ?demo=1 while the
 * cpui_dry_run option is on, so the wizard can be QA-tested without a
 * paid order. No supplier call, no provisioning, no spend.
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/** Register the native WooCommerce My Account endpoint. */
function cpui_install_query_vars( $vars ) {
	$vars['esim-install'] = 'esim-install';
	return $vars;
}
add_filter( 'woocommerce_get_query_vars', 'cpui_install_query_vars' );

/** Add "Install eSIM" to the My Account menu, before Logout. */
function cpui_install_menu_items( $items ) {
	$logout = isset( $items['customer-logout'] ) ? $items['customer-logout'] : null;
	unset( $items['customer-logout'] );
	$items['esim-install'] = __( 'Install eSIM', 'chilly-premium-ui' );
	if ( null !== $logout ) {
		$items['customer-logout'] = $logout;
	}
	return $items;
}
add_filter( 'woocommerce_account_menu_items', 'cpui_install_menu_items' );

/** Endpoint content: same renderer as the shortcode. */
function cpui_install_endpoint() {
	echo cpui_render_install_wizard(); // phpcs:ignore WordPress.Security.EscapeOutput -- renderer escapes.
}
add_action( 'woocommerce_account_esim-install_endpoint', 'cpui_install_endpoint' );

/**
 * Validate a server-side install payload. Returns a clean array or null.
 * Expected keys: smdp_address, activation_code, iccid_last4 (optional),
 * destination, plan_name, status ('ready' required).
 */
function cpui_install_valid_payload( $raw ) {
	if ( ! is_array( $raw ) || ! isset( $raw['status'] ) || 'ready' !== $raw['status'] ) {
		return null;
	}
	$smdp = isset( $raw['smdp_address'] ) ? trim( (string) $raw['smdp_address'] ) : '';
	$code = isset( $raw['activation_code'] ) ? trim( (string) $raw['activation_code'] ) : '';
	// SM-DP+ address must be a plain hostname; code is an opaque token.
	if ( ! preg_match( '/^[a-z0-9]([a-z0-9-]*[a-z0-9])?(\.[a-z0-9]([a-z0-9-]*[a-z0-9])?)+$/i', $smdp ) ) {
		return null;
	}
	if ( ! preg_match( '/^[A-Za-z0-9][A-Za-z0-9-]{3,63}$/', $code ) ) {
		return null;
	}
	$last4 = isset( $raw['iccid_last4'] ) ? preg_replace( '/\D/', '', (string) $raw['iccid_last4'] ) : '';
	return array(
		'smdp_address'    => strtolower( $smdp ),
		'activation_code' => $code,
		'iccid_last4'     => ( 4 === strlen( $last4 ) ) ? $last4 : '',
		'destination'     => isset( $raw['destination'] ) ? sanitize_text_field( (string) $raw['destination'] ) : '',
		'plan_name'       => isset( $raw['plan_name'] ) ? sanitize_text_field( (string) $raw['plan_name'] ) : '',
		'demo'            => ! empty( $raw['demo'] ),
	);
}

/** Honest unavailable state: no fabricated QR or code, support path shown. */
function cpui_install_unavailable( $message ) {
	ob_start();
	?>
	<div class="cpui cpui-install">
		<div class="cpui-card">
			<h2><?php esc_html_e( 'Install your eSIM', 'chilly-premium-ui' ); ?></h2>
			<p role="status"><?php echo esc_html( $message ); ?></p>
			<p class="cpui-muted"><?php esc_html_e( 'No QR code or activation code is shown until your eSIM is provisioned — we never display a placeholder code.', 'chilly-premium-ui' ); ?></p>
			<p>
				<a class="cpui-btn cpui-btn-ghost" href="<?php echo esc_url( cpui_my_account_url() ); ?>"><?php esc_html_e( 'Back to My Account', 'chilly-premium-ui' ); ?></a>
				<a class="cpui-btn cpui-btn-ghost" href="mailto:<?php echo esc_attr( CPUI_SUPPORT_EMAIL ); ?>"><?php esc_html_e( 'Contact support', 'chilly-premium-ui' ); ?></a>
			</p>
		</div>
	</div>
	<?php
	return ob_get_clean();
}

/**
 * Resolve the payload for the current user.
 * Returns array(payload|null, error_message). Ownership is checked
 * before any order meta is read; a non-owner gets the same generic
 * message as a missing order, so nothing about the order leaks.
 */
function cpui_install_resolve_payload() {
	if ( ! is_user_logged_in() ) {
		return array( null, __( 'Sign in to see your eSIM install details.', 'chilly-premium-ui' ) );
	}

	// phpcs:ignore WordPress.Security.NonceVerification.Recommended -- read-only view, ownership-checked below.
	$order_id = isset( $_GET['order_id'] ) ? absint( $_GET['order_id'] ) : 0; // phpcs:ignore WordPress.Security.NonceVerification.Recommended
	if ( $order_id > 0 ) {
		if ( ! function_exists( 'wc_get_order' ) ) {
			return array( null, __( 'Install details are not available yet.', 'chilly-premium-ui' ) );
		}
		$order = wc_get_order( $order_id );
		$owns  = $order && ( (int) $order->get_customer_id() === get_current_user_id()
			|| current_user_can( 'manage_woocommerce' ) );
		if ( ! $owns ) {
			return array( null, __( 'Install details are not available for this order.', 'chilly-premium-ui' ) );
		}
		$payload = cpui_install_valid_payload( $order->get_meta( '_chilly_esim_install' ) );
		if ( null === $payload ) {
			return array( null, __( 'Your eSIM is not provisioned yet. The QR code and manual activation code will appear here once provisioning completes.', 'chilly-premium-ui' ) );
		}
		return array( $payload, '' );
	}

	// Dry-run DEMO only: signed-in, explicitly requested, dry-run option on.
	// phpcs:ignore WordPress.Security.NonceVerification.Recommended -- demo flag only, no state change.
	if ( isset( $_GET['demo'] ) && get_option( 'cpui_dry_run', 1 ) ) { // phpcs:ignore WordPress.Security.NonceVerification.Recommended
		$payload = cpui_install_valid_payload( array(
			'status'          => 'ready',
			'smdp_address'    => 'demo.invalid',
			'activation_code' => 'DEMO-ALP105-0001',
			'iccid_last4'     => '0000',
			'destination'     => __( 'Demo destination', 'chilly-premium-ui' ),
			'plan_name'       => __( 'DEMO plan — not a real eSIM', 'chilly-premium-ui' ),
			'demo'            => true,
		) );
		return array( $payload, '' );
	}

	return array( null, __( 'Open the install link from your order to see your QR code and manual activation code.', 'chilly-premium-ui' ) );
}

/** Render QR + manual SM-DP+ code + iOS/Android step wizard. */
function cpui_render_install_wizard() {
	nocache_headers();
	list( $payload, $error ) = cpui_install_resolve_payload();
	if ( null === $payload ) {
		if ( ! is_user_logged_in() ) {
			return '<div class="cpui">' . cpui_notice(
				__( 'Sign in to see your eSIM install details.', 'chilly-premium-ui' ),
				cpui_my_account_url(),
				__( 'Sign in', 'chilly-premium-ui' )
			) . '</div>';
		}
		return cpui_install_unavailable( $error );
	}

	$lpa = 'LPA:1$' . $payload['smdp_address'] . '$' . $payload['activation_code'];
	ob_start();
	?>
	<div class="cpui cpui-install" data-cpui-install>
		<div class="cpui-card">
			<h2><?php esc_html_e( 'Install your eSIM', 'chilly-premium-ui' ); ?>
				<?php if ( $payload['demo'] ) { echo cpui_demo_badge(); } // phpcs:ignore WordPress.Security.EscapeOutput ?>
			</h2>
			<?php if ( $payload['destination'] || $payload['plan_name'] ) : ?>
				<p class="cpui-muted">
					<?php echo esc_html( trim( $payload['destination'] . ' · ' . $payload['plan_name'], ' ·' ) ); ?>
					<?php if ( $payload['iccid_last4'] ) : ?>
						· <?php esc_html_e( 'ICCID ending', 'chilly-premium-ui' ); ?> <?php echo esc_html( $payload['iccid_last4'] ); ?>
					<?php endif; ?>
				</p>
			<?php endif; ?>
			<?php if ( $payload['demo'] ) : ?>
				<p class="cpui-muted" role="status"><?php esc_html_e( 'DEMO only: this QR code and activation code are samples on demo.invalid and will not install a real eSIM.', 'chilly-premium-ui' ); ?></p>
			<?php endif; ?>

			<div class="cpui-install-grid">
				<div class="cpui-install-qr">
					<div class="cpui-qr-box" data-cpui-qr="<?php echo esc_attr( $lpa ); ?>" role="img"
						aria-label="<?php esc_attr_e( 'eSIM installation QR code', 'chilly-premium-ui' ); ?>"></div>
					<p class="cpui-muted"><?php esc_html_e( 'Scan with your phone camera, or use the manual details.', 'chilly-premium-ui' ); ?></p>
				</div>
				<div class="cpui-install-manual">
					<h3><?php esc_html_e( 'Manual entry', 'chilly-premium-ui' ); ?></h3>
					<p>
						<span class="cpui-install-label"><?php esc_html_e( 'SM-DP+ address', 'chilly-premium-ui' ); ?></span>
						<code class="cpui-install-code"><?php echo esc_html( $payload['smdp_address'] ); ?></code>
						<button type="button" class="cpui-btn cpui-btn-ghost cpui-install-copy"
							data-cpui-copy="<?php echo esc_attr( $payload['smdp_address'] ); ?>"><?php esc_html_e( 'Copy', 'chilly-premium-ui' ); ?></button>
					</p>
					<p>
						<span class="cpui-install-label"><?php esc_html_e( 'Activation code', 'chilly-premium-ui' ); ?></span>
						<code class="cpui-install-code"><?php echo esc_html( $payload['activation_code'] ); ?></code>
						<button type="button" class="cpui-btn cpui-btn-ghost cpui-install-copy"
							data-cpui-copy="<?php echo esc_attr( $payload['activation_code'] ); ?>"><?php esc_html_e( 'Copy', 'chilly-premium-ui' ); ?></button>
					</p>
					<p class="cpui-muted" data-cpui-copy-status role="status" aria-live="polite"></p>
				</div>
			</div>

			<div class="cpui-install-tabs" role="tablist" aria-label="<?php esc_attr_e( 'Install steps by phone type', 'chilly-premium-ui' ); ?>">
				<button type="button" role="tab" id="cpui-tab-ios" aria-controls="cpui-panel-ios" aria-selected="true"
					data-cpui-install-tab="ios">iOS</button>
				<button type="button" role="tab" id="cpui-tab-android" aria-controls="cpui-panel-android" aria-selected="false"
					data-cpui-install-tab="android">Android</button>
			</div>
			<div role="tabpanel" id="cpui-panel-ios" aria-labelledby="cpui-tab-ios" data-cpui-install-panel="ios">
				<ol class="cpui-steps">
					<li><?php esc_html_e( 'Connect to Wi-Fi. Open Settings → Mobile Service (or Cellular) → Add eSIM.', 'chilly-premium-ui' ); ?></li>
					<li><?php esc_html_e( 'Tap “Use QR Code” and scan the QR code above, or tap “Enter Details Manually” and paste the SM-DP+ address and activation code.', 'chilly-premium-ui' ); ?></li>
					<li><?php esc_html_e( 'Label the line (for example “Chilly travel”) and choose it for mobile data when you arrive.', 'chilly-premium-ui' ); ?></li>
					<li><?php esc_html_e( 'Turn on Data Roaming for this eSIM line under Settings → Mobile Service.', 'chilly-premium-ui' ); ?></li>
				</ol>
			</div>
			<div role="tabpanel" id="cpui-panel-android" aria-labelledby="cpui-tab-android" data-cpui-install-panel="android" hidden>
				<ol class="cpui-steps">
					<li><?php esc_html_e( 'Connect to Wi-Fi. Open Settings → Network & internet → SIMs → Add SIM (wording varies by brand).', 'chilly-premium-ui' ); ?></li>
					<li><?php esc_html_e( 'Choose “Download a SIM instead?” and scan the QR code above, or enter the SM-DP+ address and activation code manually.', 'chilly-premium-ui' ); ?></li>
					<li><?php esc_html_e( 'Name the eSIM (for example “Chilly travel”) and set it as the mobile-data SIM when you arrive.', 'chilly-premium-ui' ); ?></li>
					<li><?php esc_html_e( 'Turn on Roaming for this eSIM in its SIM settings.', 'chilly-premium-ui' ); ?></li>
				</ol>
			</div>
			<p class="cpui-muted"><?php esc_html_e( 'Stuck?', 'chilly-premium-ui' ); ?>
				<a href="mailto:<?php echo esc_attr( CPUI_SUPPORT_EMAIL ); ?>"><?php echo esc_html( CPUI_SUPPORT_EMAIL ); ?></a></p>
		</div>
	</div>
	<?php
	return ob_get_clean();
}
add_shortcode( 'chilly_esim_install', 'cpui_render_install_wizard' );
