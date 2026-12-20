<?php
/**
 * Plugin Name:       Chilly Premium UI
 * Description:       Companion UI for the Chilly Premium theme: native WooCommerce data-driven destinations, plans, account, support, guides and demo dashboards. Dry-run only — no supplier calls, no orders, no provisioning.
 * Version:           1.1.57
 * Author:            Chilly
 * Text Domain:       chilly-premium-ui
 * Requires at least: 6.0
 * Requires PHP:      7.4
 * WC requires at least: 7.0
 *
 * Guardrails (by design):
 *  - Dry-run: this plugin never calls a supplier API, never places an
 *    order and never provisions an eSIM. Add-to-cart links are plain
 *    WooCommerce links only.
 *  - Demo data is always labelled DEMO where real data is unavailable.
 *  - Role e-mail addresses only (support@chilly.red). No secrets, no
 *    API keys, no personal e-mail addresses anywhere in this plugin.
 *  - Activation creates NO pages. Pages are created only on demand via
 *    chilly_premium_create_pages() or the nonce/capability-protected
 *    admin button (see includes/admin.php).
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

define( 'CPUI_VERSION', '1.1.57' );
define( 'CPUI_FILE', __FILE__ );
define( 'CPUI_DIR', plugin_dir_path( __FILE__ ) );
define( 'CPUI_URL', plugin_dir_url( __FILE__ ) );
define( 'CPUI_SUPPORT_EMAIL', 'support@chilly.red' );

/**
 * Activation: record version only. Deliberately creates no pages,
 * no options with secrets, and touches no WooCommerce settings.
 */
function cpui_activate() {
	update_option( 'cpui_version', CPUI_VERSION );
	update_option( 'cpui_dry_run', 1 );
}
register_activation_hook( __FILE__, 'cpui_activate' );

function cpui_deactivate() {
	// Nothing persistent to clean up; pages/content are never auto-created.
}
register_deactivation_hook( __FILE__, 'cpui_deactivate' );

require_once CPUI_DIR . 'includes/helpers.php';
require_once CPUI_DIR . 'includes/shortcodes.php';
require_once CPUI_DIR . 'includes/admin.php';
require_once CPUI_DIR . 'includes/guards.php'; // SPEC-009 checkout/routing guards.
require_once CPUI_DIR . 'includes/cart-checkout-budget.php'; // ALP-90 cart/checkout script budget + CSP.
require_once CPUI_DIR . 'includes/sitemap.php'; // ALP-87 XML sitemap chain.
require_once CPUI_DIR . 'includes/support-route.php'; // ALP-88 support/contact route.
require_once CPUI_DIR . 'includes/install-wizard.php'; // ALP-105 US-007 QR + SM-DP+ install wizard.
require_once CPUI_DIR . 'includes/affiliate-landing.php'; // Issue #215 guest affiliate landing.
require_once CPUI_DIR . 'includes/reseller-landing.php'; // Issue #216 guest reseller landing.

/**
 * Enqueue scoped front-end assets. All selectors are prefixed .cpui-
 * (see assets/css/cpui.css) so nothing leaks into the theme.
 */
function cpui_enqueue_assets() {
	$css = CPUI_DIR . 'assets/css/cpui.css';
	$js  = CPUI_DIR . 'assets/js/cpui.js';
	wp_enqueue_style(
		'chilly-premium-ui',
		CPUI_URL . 'assets/css/cpui.css',
		array(),
		file_exists( $css ) ? (string) filemtime( $css ) : CPUI_VERSION
	);
	wp_enqueue_script(
		'chilly-premium-ui',
		CPUI_URL . 'assets/js/cpui.js',
		array(),
		file_exists( $js ) ? (string) filemtime( $js ) : CPUI_VERSION,
		true
	);
	wp_localize_script(
		'chilly-premium-ui',
		'cpuiData',
		array(
			'supportEmail' => CPUI_SUPPORT_EMAIL,
			'dryRun'       => true,
		)
	);
}
add_action( 'wp_enqueue_scripts', 'cpui_enqueue_assets' );

/**
 * Page definitions used by chilly_premium_create_pages().
 * Home is intentionally absent: it is the theme front-page template
 * (the [chilly_premium_home] shortcode can still be placed manually).
 *
 * @return array<string,array{title:string,content:string}>
 */
function cpui_page_definitions() {
	return array(
		'destinations'    => array(
			'title'   => __( 'Destinations', 'chilly-premium-ui' ),
			'content' => '[chilly_premium_destinations]',
		),
		// Issue #111: the SEO landing URL must survive repo-driven page
		// repair. Existing pages are left untouched by create_pages();
		// a missing page is recreated with the live destinations list.
		'all-destinations' => array(
			'title'   => __( 'All Destinations', 'chilly-premium-ui' ),
			'content' => '[chilly_premium_destinations]',
		),
		'my-esims'        => array(
			'title'   => __( 'My eSIMs', 'chilly-premium-ui' ),
			'content' => '[chilly_premium_my_esims]',
		),
		'support'         => array(
			'title'   => __( 'Support', 'chilly-premium-ui' ),
			'content' => '[chilly_premium_support]',
		),
		'contact'         => array(
			'title'   => __( 'Contact', 'chilly-premium-ui' ),
			'content' => '[chilly_premium_support]',
		),
		'guides'          => array(
			'title'   => __( 'Guides', 'chilly-premium-ui' ),
			'content' => '[chilly_premium_guides]',
		),
		'local-ip'        => array(
			'title'   => __( 'Local IP & Hotspot', 'chilly-premium-ui' ),
			'content' => '[chilly_premium_ip_hotspot]',
		),
		'reseller'        => array(
			'title'   => __( 'Reseller Dashboard', 'chilly-premium-ui' ),
			'content' => '[chilly_premium_reseller_dashboard]',
		),
		'affiliate'       => array(
			'title'   => __( 'Affiliate Dashboard', 'chilly-premium-ui' ),
			'content' => '[chilly_premium_affiliate_dashboard]',
		),
		'admin-analytics' => array(
			'title'   => __( 'Admin Analytics', 'chilly-premium-ui' ),
			'content' => '[chilly_premium_admin_analytics]',
		),
		// ALP-84: named landing pages that 404'd on staging. Honest copy
		// only (no invented prices/coverage); live destinations grid below.
		'esim-for-5g' => array(
			'title'   => __( 'eSIM for 5G', 'chilly-premium-ui' ),
			'content' => '<p>Where a plan and local network support 5G, your eSIM can use it; speed and coverage depend on the destination plan and network shown on each plan.</p>[chilly_premium_destinations]',
		),
		'esim-for-whatsapp' => array(
			'title'   => __( 'eSIM for WhatsApp', 'chilly-premium-ui' ),
			'content' => '<p>Stay reachable on WhatsApp while you travel with a data eSIM; your existing number and chats stay on your phone.</p>[chilly_premium_destinations]',
		),
		'esim-for-business' => array(
			'title'   => __( 'eSIM for Business', 'chilly-premium-ui' ),
			'content' => '<p>Data eSIMs for work travel: pick a destination, choose a plan, install by QR code, and land connected.</p>[chilly_premium_destinations]',
		),
		'esim-for-hajj-umrah' => array(
			'title'   => __( 'eSIM for Hajj & Umrah', 'chilly-premium-ui' ),
			'content' => '<p>Stay connected during Hajj and Umrah travel; check the Saudi Arabia destination plans for current data, validity and price.</p>[chilly_premium_destinations]',
		),
		'esim-for-hotspot' => array(
			'title'   => __( 'eSIM for Hotspot', 'chilly-premium-ui' ),
			'content' => '<p>Share your connection where the plan allows hotspot/tethering; each plan states its hotspot terms before you buy.</p>[chilly_premium_destinations]',
		),
		'esim-for-remote-work' => array(
			'title'   => __( 'eSIM for Remote Work', 'chilly-premium-ui' ),
			'content' => '<p>Data eSIMs for working while travelling; compare destination plans by data, validity and price.</p>[chilly_premium_destinations]',
		),
		'europe-esim' => array(
			'title'   => __( 'Europe eSIM', 'chilly-premium-ui' ),
			'content' => '<p>Browse destinations below for current Europe plans, data, validity and prices.</p>[chilly_premium_destinations]',
		),
		'asia-esim' => array(
			'title'   => __( 'Asia eSIM', 'chilly-premium-ui' ),
			'content' => '<p>Browse destinations below for current Asia plans, data, validity and prices.</p>[chilly_premium_destinations]',
		),
		'africa-esim' => array(
			'title'   => __( 'Africa eSIM', 'chilly-premium-ui' ),
			'content' => '<p>Browse destinations below for current Africa plans, data, validity and prices.</p>[chilly_premium_destinations]',
		),
		'supplier-ops'    => array(
			'title'   => __( 'Supplier Operations', 'chilly-premium-ui' ),
			'content' => '[chilly_premium_supplier_ops]',
		),
	);
}

/**
 * Create the companion pages on demand. Idempotent: existing pages
 * (matched by slug, any status except trash) are left untouched.
 * NOT called on activation — call it from WP-CLI/MCP or use the
 * admin button on the Chilly Premium settings screen.
 *
 * @return array<string,array{status:string,id:int,url:string}>
 *               status is one of created|existing|error.
 */
function chilly_premium_create_pages() {
	$results = array();
	foreach ( cpui_page_definitions() as $slug => $def ) {
		$existing = get_page_by_path( $slug, OBJECT, 'page' );
		if ( $existing && 'trash' !== $existing->post_status ) {
			$results[ $slug ] = array(
				'status' => 'existing',
				'id'     => (int) $existing->ID,
				'url'    => (string) get_permalink( $existing ),
			);
			continue;
		}
		$id = wp_insert_post(
			array(
				'post_type'    => 'page',
				'post_status'  => 'publish',
				'post_name'    => $slug,
				'post_title'   => $def['title'],
				'post_content' => $def['content'],
				'post_author'  => get_current_user_id(),
			),
			true
		);
		if ( is_wp_error( $id ) ) {
			$results[ $slug ] = array(
				'status' => 'error',
				'id'     => 0,
				'url'    => '',
			);
		} else {
			$results[ $slug ] = array(
				'status' => 'created',
				'id'     => (int) $id,
				'url'    => (string) get_permalink( $id ),
			);
		}
	}
	return $results;
}
