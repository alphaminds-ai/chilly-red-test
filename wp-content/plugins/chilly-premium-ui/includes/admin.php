<?php
/**
 * Chilly Premium UI — wp-admin branding, dashboard widgets, menu.
 *
 * All admin CSS is scoped under .cpui-admin-wrap / .cpui-widget /
 * body.cpui-login-screen so nothing leaks into wp-admin or the store.
 * Demo figures are labelled DEMO; no supplier calls are made.
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/* ------------------------------------------------------------------ */
/* Branded admin colour scheme                                         */
/* ------------------------------------------------------------------ */

/**
 * Register "Chilly Premium" in Profile → Admin Color Scheme.
 * wp_admin_css_color() only registers the scheme (users opt in);
 * it does not force it on anyone.
 */
function cpui_register_admin_color_scheme() {
	wp_admin_css_color(
		'chilly-premium',
		__( 'Chilly Premium', 'chilly-premium-ui' ),
		CPUI_URL . 'assets/css/cpui-admin-colors.css',
		array( '#17171c', '#e11d2e', '#ff4d5e', '#ffffff' ),
		array(
			'base'    => '#f3f4f6',
			'focus'   => '#ffffff',
			'current' => '#ffffff',
		)
	);
}
add_action( 'admin_init', 'cpui_register_admin_color_scheme' );

/* ------------------------------------------------------------------ */
/* Login branding (scoped to body.cpui-login-screen)                   */
/* ------------------------------------------------------------------ */

function cpui_login_body_class( $classes ) {
	$classes[] = 'cpui-login-screen';
	return $classes;
}
add_filter( 'login_body_class', 'cpui_login_body_class' );

function cpui_login_enqueue() {
	$logo = cpui_theme_asset_url( 'assets/img/chilly-red-logo-dark.svg' );
	$css  = 'body.cpui-login-screen{background:#17171c;}'
		. 'body.cpui-login-screen #login h1 a{background-size:contain;width:220px;height:64px;}'
		. 'body.cpui-login-screen .button-primary{background:#e11d2e;border-color:#b30f1f;color:#fff;box-shadow:none;text-shadow:none;}'
		. 'body.cpui-login-screen .button-primary:hover,body.cpui-login-screen .button-primary:focus{background:#c21324;border-color:#8f0c19;color:#fff;}'
		. 'body.cpui-login-screen a{color:#ffb3ba;}'
		. 'body.cpui-login-screen a:hover{color:#ffffff;}'
		. 'body.cpui-login-screen #loginform{border-radius:12px;border:0;}';
	if ( '' !== $logo ) {
		$css .= 'body.cpui-login-screen #login h1 a{background-image:url("' . esc_url( $logo ) . '");}';
	}
	wp_register_style( 'chilly-premium-ui-login', false, array(), CPUI_VERSION );
	wp_enqueue_style( 'chilly-premium-ui-login' );
	wp_add_inline_style( 'chilly-premium-ui-login', $css );
}
add_action( 'login_enqueue_scripts', 'cpui_login_enqueue' );

function cpui_login_header_url() {
	return home_url( '/' );
}
add_filter( 'login_headerurl', 'cpui_login_header_url' );

function cpui_login_header_text() {
	return get_bloginfo( 'name' );
}
add_filter( 'login_headertext', 'cpui_login_header_text' );

/* ------------------------------------------------------------------ */
/* Admin assets (plugin page + dashboard widgets only)                 */
/* ------------------------------------------------------------------ */

function cpui_admin_enqueue( $hook ) {
	$is_plugin_page = ( 'toplevel_page_chilly-premium' === $hook );
	$is_dashboard   = ( 'index.php' === $hook );
	if ( ! $is_plugin_page && ! $is_dashboard ) {
		return;
	}
	$css = CPUI_DIR . 'assets/css/cpui.css';
	wp_enqueue_style(
		'chilly-premium-ui-admin',
		CPUI_URL . 'assets/css/cpui.css',
		array(),
		file_exists( $css ) ? (string) filemtime( $css ) : CPUI_VERSION
	);
}
add_action( 'admin_enqueue_scripts', 'cpui_admin_enqueue' );

/* ------------------------------------------------------------------ */
/* Dashboard widgets (DEMO, administrators only)                       */
/* ------------------------------------------------------------------ */

function cpui_register_dashboard_widgets() {
	if ( ! current_user_can( 'manage_options' ) ) {
		return;
	}
	wp_add_dashboard_widget(
		'cpui_widget_kpi',
		__( 'Chilly Premium — KPIs (DEMO)', 'chilly-premium-ui' ),
		'cpui_widget_kpi_render'
	);
	wp_add_dashboard_widget(
		'cpui_widget_supplier',
		__( 'Chilly Premium — Supplier health (DEMO)', 'chilly-premium-ui' ),
		'cpui_widget_supplier_render'
	);
	wp_add_dashboard_widget(
		'cpui_widget_fulfilment',
		__( 'Chilly Premium — Fulfilment (DEMO)', 'chilly-premium-ui' ),
		'cpui_widget_fulfilment_render'
	);
}
add_action( 'wp_dashboard_setup', 'cpui_register_dashboard_widgets' );

function cpui_widget_kpi_render() {
	$dest_count = count( cpui_destination_categories( 0 ) );
	echo '<div class="cpui cpui-widget">';
	echo cpui_dry_run_banner(); // phpcs:ignore WordPress.Security.EscapeOutput -- escaped in helper.
	echo '<div class="cpui-grid cpui-grid-kpi">';
	echo cpui_kpi_card( __( 'Orders (30d)', 'chilly-premium-ui' ), '342', __( 'DEMO sample figure', 'chilly-premium-ui' ) ); // phpcs:ignore WordPress.Security.EscapeOutput
	echo cpui_kpi_card( __( 'Revenue (30d)', 'chilly-premium-ui' ), '$6,915', __( 'DEMO sample figure', 'chilly-premium-ui' ) ); // phpcs:ignore WordPress.Security.EscapeOutput
	echo cpui_kpi_card( __( 'Destinations live', 'chilly-premium-ui' ), (string) $dest_count, __( 'Real catalogue count', 'chilly-premium-ui' ) ); // phpcs:ignore WordPress.Security.EscapeOutput
	echo '</div></div>';
}

function cpui_widget_supplier_render() {
	echo '<div class="cpui cpui-widget">';
	echo '<p>' . cpui_demo_badge() . ' '; // phpcs:ignore WordPress.Security.EscapeOutput
	esc_html_e( 'Supplier health is not checked here — this plugin makes no supplier calls and provisioning stays dry-run.', 'chilly-premium-ui' );
	echo '</p><ul class="cpui-link-list">';
	foreach ( array( 'eSIMAccess', 'Quadcell', 'Multibyte' ) as $name ) {
		echo '<li><strong>' . esc_html( $name ) . '</strong> — '
			. esc_html__( 'Not checked (DEMO)', 'chilly-premium-ui' ) . '</li>';
	}
	echo '</ul></div>';
}

function cpui_widget_fulfilment_render() {
	echo '<div class="cpui cpui-widget">';
	echo '<p>' . cpui_demo_badge() . ' '; // phpcs:ignore WordPress.Security.EscapeOutput
	esc_html_e( 'Fulfilment queue is a DEMO sample. No orders are provisioned from this plugin.', 'chilly-premium-ui' );
	echo '</p>';
	echo cpui_bar_chart( // phpcs:ignore WordPress.Security.EscapeOutput
		__( 'Fulfilment by supplier (DEMO)', 'chilly-premium-ui' ),
		array( 'eSIMAccess' => 62, 'Quadcell' => 28, 'Multibyte' => 10 )
	);
	echo '</div>';
}

/* ------------------------------------------------------------------ */
/* Admin menu page                                                     */
/* ------------------------------------------------------------------ */

function cpui_admin_menu() {
	add_menu_page(
		__( 'Chilly Premium', 'chilly-premium-ui' ),
		__( 'Chilly Premium', 'chilly-premium-ui' ),
		'manage_options',
		'chilly-premium',
		'cpui_admin_page_render',
		'dashicons-smartphone',
		56
	);
}
add_action( 'admin_menu', 'cpui_admin_menu' );

function cpui_admin_page_render() {
	if ( ! current_user_can( 'manage_options' ) ) {
		wp_die( esc_html__( 'You do not have permission to view this page.', 'chilly-premium-ui' ) );
	}

	// phpcs:ignore WordPress.Security.NonceVerification.Recommended -- read-only status flag after redirect.
	$created = isset( $_GET['cpui_pages'] ) ? sanitize_text_field( wp_unslash( $_GET['cpui_pages'] ) ) : '';

	echo '<div class="wrap cpui-admin-wrap"><div class="cpui">';
	echo '<h1>' . esc_html__( 'Chilly Premium UI', 'chilly-premium-ui' ) . '</h1>';
	echo cpui_dry_run_banner( __( 'Analytics and supplier screens below are DEMO previews.', 'chilly-premium-ui' ) ); // phpcs:ignore WordPress.Security.EscapeOutput

	if ( 'done' === $created ) {
		echo '<div class="notice notice-success is-dismissible"><p>'
			. esc_html__( 'Companion pages checked/created. Existing pages were left untouched.', 'chilly-premium-ui' )
			. '</p></div>';
	}

	/* Create-pages panel: nonce + capability protected (handler below). */
	echo '<div class="cpui-card"><h2>' . esc_html__( 'Companion pages', 'chilly-premium-ui' ) . '</h2>';
	echo '<p class="cpui-muted">'
		. esc_html__( 'Pages are never created on activation. Use this button (or call chilly_premium_create_pages() via WP-CLI/MCP) to create any missing pages with their shortcodes. Home is the theme front-page template and is skipped.', 'chilly-premium-ui' )
		. '</p>';
	echo '<table class="cpui-table cpui-table-cards"><thead><tr><th>'
		. esc_html__( 'Page', 'chilly-premium-ui' ) . '</th><th>'
		. esc_html__( 'Slug', 'chilly-premium-ui' ) . '</th><th>'
		. esc_html__( 'Shortcode', 'chilly-premium-ui' ) . '</th><th>'
		. esc_html__( 'Status', 'chilly-premium-ui' ) . '</th></tr></thead><tbody>';
	foreach ( cpui_page_definitions() as $slug => $def ) {
		$page   = get_page_by_path( $slug, OBJECT, 'page' );
		$exists = $page && 'trash' !== $page->post_status;
		echo '<tr>'
			. '<td data-label="' . esc_attr__( 'Page', 'chilly-premium-ui' ) . '">' . esc_html( $def['title'] ) . '</td>'
			. '<td data-label="' . esc_attr__( 'Slug', 'chilly-premium-ui' ) . '"><code>/' . esc_html( $slug ) . '/</code></td>'
			. '<td data-label="' . esc_attr__( 'Shortcode', 'chilly-premium-ui' ) . '"><code>' . esc_html( $def['content'] ) . '</code></td>'
			. '<td data-label="' . esc_attr__( 'Status', 'chilly-premium-ui' ) . '">'
			. ( $exists
				? '<a href="' . esc_url( get_permalink( $page ) ) . '">' . esc_html__( 'Exists — view', 'chilly-premium-ui' ) . '</a>'
				: esc_html__( 'Missing', 'chilly-premium-ui' ) )
			. '</td></tr>';
	}
	echo '</tbody></table>';
	echo '<form method="post" action="' . esc_url( admin_url( 'admin-post.php' ) ) . '">';
	echo '<input type="hidden" name="action" value="cpui_create_pages" />';
	wp_nonce_field( 'cpui_create_pages' );
	submit_button( __( 'Create missing pages', 'chilly-premium-ui' ), 'primary', 'submit', false );
	echo '</form></div>';

	/* Live shortcode renders (capability checks inside each shortcode). */
	echo '<h2>' . esc_html__( 'Analytics', 'chilly-premium-ui' ) . '</h2>';
	echo do_shortcode( '[chilly_premium_admin_analytics]' ); // phpcs:ignore WordPress.Security.EscapeOutput -- shortcode output is escaped internally.
	echo '<h2>' . esc_html__( 'Supplier operations', 'chilly-premium-ui' ) . '</h2>';
	echo do_shortcode( '[chilly_premium_supplier_ops]' ); // phpcs:ignore WordPress.Security.EscapeOutput

	echo '</div></div>';
}

/**
 * Handle the Create Pages button. Capability + nonce required;
 * creates pages only, nothing else.
 */
function cpui_handle_create_pages() {
	if ( ! current_user_can( 'manage_options' ) ) {
		wp_die( esc_html__( 'You do not have permission to create pages.', 'chilly-premium-ui' ) );
	}
	check_admin_referer( 'cpui_create_pages' );
	chilly_premium_create_pages();
	wp_safe_redirect(
		add_query_arg(
			array(
				'page'       => 'chilly-premium',
				'cpui_pages' => 'done',
			),
			admin_url( 'admin.php' )
		)
	);
	exit;
}
add_action( 'admin_post_cpui_create_pages', 'cpui_handle_create_pages' );
