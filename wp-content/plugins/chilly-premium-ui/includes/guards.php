<?php
/**
 * SPEC-009 checkout/routing guards (Gemini defects 001-006, staging first).
 *
 * Repo-owned, reversible guards against legacy-plugin side effects.
 * No supplier calls, no orders, no provisioning; dry-run untouched.
 * Rollback: remove the require in chilly-premium-ui.php and flush
 * permalinks; legacy behaviour returns, no content is deleted.
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/* ------------------------------------------------------------------ */
/* 002 P0 soft-404: EP_ROOT endpoints hijack top-level pages          */
/* ------------------------------------------------------------------ */

/**
 * Legacy plugins register Woo account endpoints with EP_ROOT|EP_PAGES
 * (chilly-esimaccess: my-esims; chilly-platform: reseller, affiliate).
 * EP_ROOT adds ^slug/?$ rules that shadow the real companion pages, so
 * /my-esims/ and /reseller/ render the blog index ("Nothing found").
 * The account endpoints live under /my-account/<slug>/ and keep working
 * via EP_PAGES; only the root rules are removed here.
 */
function cpui_guard_root_endpoint_slugs() {
	return array( 'my-esims', 'reseller', 'affiliate' );
}

add_filter( 'rewrite_rules_array', 'cpui_guard_strip_root_endpoint_rules' );
function cpui_guard_strip_root_endpoint_rules( $rules ) {
	if ( ! is_array( $rules ) ) {
		return $rules;
	}
	foreach ( cpui_guard_root_endpoint_slugs() as $slug ) {
		unset( $rules[ '^' . $slug . '/?$' ] );
		unset( $rules[ '^' . $slug . '/(.+?)/?$' ] );
	}
	return $rules;
}

/**
 * One-time repair per guard version: ensure companion pages exist and
 * flush rewrite rules if the stored rules still contain a hijack.
 */
add_action( 'init', 'cpui_guard_repair_once', 20 );
function cpui_guard_repair_once() {
	if ( get_option( 'cpui_guard_version' ) === CPUI_VERSION ) {
		return;
	}
	if ( function_exists( 'chilly_premium_create_pages' )
		&& function_exists( 'cpui_page_definitions' ) ) {
		$missing = false;
		foreach ( array_keys( cpui_page_definitions() ) as $slug ) {
			if ( ! get_page_by_path( $slug, OBJECT, 'page' ) ) {
				$missing = true;
				break;
			}
		}
		if ( $missing ) {
			chilly_premium_create_pages();
		}
	}
	$stored = get_option( 'rewrite_rules' );
	$hijack = false;
	if ( is_array( $stored ) ) {
		foreach ( cpui_guard_root_endpoint_slugs() as $slug ) {
			if ( isset( $stored[ '^' . $slug . '/?$' ] ) ) {
				$hijack = true;
				break;
			}
		}
	}
	if ( $hijack || ! is_array( $stored ) ) {
		flush_rewrite_rules( false );
	}
	// Drop cached soft-404/search-redirect HTML once per guard version.
	do_action( 'litespeed_purge_all' );
	update_option( 'cpui_guard_version', CPUI_VERSION );
}

/* ------------------------------------------------------------------ */
/* 004 P1 search: one contract, query preserved                       */
/* ------------------------------------------------------------------ */

/**
 * Destination search contract: /destinations/?cpui_q=<term> (filtered
 * grid). Legacy handling turned /?s=uae into /all-destinations/ and
 * dropped the query. Run before legacy template_redirect handlers.
 */
/** SPEC-041 exact/alias destination resolution; ambiguous stays filtered. */
function cpui_search_destination_term( $term ) {
	$key = strtolower( trim( (string) $term ) );
	$aliases = array(
		'uae' => 'united-arab-emirates', 'emirates' => 'united-arab-emirates',
		'usa' => 'united-states', 'us' => 'united-states', 'america' => 'united-states',
		'uk' => 'united-kingdom', 'britain' => 'united-kingdom', 'england' => 'united-kingdom',
		'india' => 'india',
	);
	$slug = $aliases[ $key ] ?? sanitize_title( $key );
	$found = get_term_by( 'slug', $slug, 'product_cat' );
	if ( ! $found ) {
		$found = get_term_by( 'name', $term, 'product_cat' );
	}
	return ( $found && ! is_wp_error( $found ) && (int) $found->count > 0 ) ? $found : null;
}
add_action( 'template_redirect', 'cpui_guard_search_destination_route', 1 );
function cpui_guard_search_destination_route() {
	if ( is_admin() || wp_doing_ajax() || is_feed() ) {
		return;
	}
	// phpcs:disable WordPress.Security.NonceVerification.Recommended -- read-only search.
	$q = '';
	if ( isset( $_GET['cpui_q'] ) && is_scalar( $_GET['cpui_q'] ) ) {
		$q = sanitize_text_field( wp_unslash( $_GET['cpui_q'] ) );
	} elseif ( is_search() ) {
		$q = trim( (string) get_search_query( false ) );
	}
	// phpcs:enable
	if ( '' === $q || 'united' === strtolower( $q ) ) {
		return;
	}
	$term = cpui_search_destination_term( $q );
	if ( $term ) {
		$link = get_term_link( $term );
		if ( ! is_wp_error( $link ) ) {
			wp_safe_redirect( $link, 302 );
			exit;
		}
	}
}
add_action( 'template_redirect', 'cpui_guard_search_redirect', 1 );
function cpui_guard_search_redirect() {
	if ( is_admin() || wp_doing_ajax()
		|| ( defined( 'REST_REQUEST' ) && REST_REQUEST )
		|| is_feed() || ! is_search() ) {
		return;
	}
	if ( isset( $_SERVER['REQUEST_METHOD'] )
		&& 'GET' !== strtoupper( sanitize_text_field( wp_unslash( $_SERVER['REQUEST_METHOD'] ) ) ) ) {
		return;
	}
	$term = trim( (string) get_search_query( false ) );
	if ( '' === $term ) {
		return;
	}
	$args = array( 'cpui_q' => $term );
	// phpcs:ignore WordPress.Security.NonceVerification.Recommended -- read-only search.
	if ( isset( $_GET['store'] ) && is_scalar( $_GET['store'] ) ) {
		$args['store'] = sanitize_title( wp_unslash( $_GET['store'] ) );
	}
	wp_safe_redirect( add_query_arg( $args, home_url( '/destinations/' ) ), 302 );
	exit;
}

/* ------------------------------------------------------------------ */
/* 001 P0 checkout: never serve a cached/empty summary                */
/* ------------------------------------------------------------------ */

add_action( 'template_redirect', 'cpui_guard_checkout_nocache', 1 );
function cpui_guard_checkout_nocache() {
	$is_checkout = function_exists( 'is_checkout' ) && is_checkout();
	$is_cart     = function_exists( 'is_cart' ) && is_cart();
	if ( $is_checkout || $is_cart ) {
		if ( ! defined( 'DONOTCACHEPAGE' ) ) {
			define( 'DONOTCACHEPAGE', true );
		}
		nocache_headers();
	}
}

/* ------------------------------------------------------------------ */
/* 219 P1 LiteSpeed must never store session-personalised API GETs    */
/* ------------------------------------------------------------------ */

/**
 * Session routes whose response depends on the caller's cookies/login.
 * LiteSpeed page cache served a hit for these despite no-store/private,
 * so a fresh client received another session's cart (staging, #219).
 * Marking nocache here prevents future stores; the version-bump repair
 * purge (cpui_guard_repair_once) clears entries already poisoned.
 * Server-side LiteSpeed "Do Not Cache URIs" exclusion for the same
 * paths remains the belt-and-braces hosting step (queued on #219).
 */
function cpui_guard_session_api_paths() {
	return array(
		'/wp-json/wc/store/',
		'/wp-json/chilly/v1/affiliate-share-context',
	);
}

function cpui_guard_is_session_api_request() {
	// phpcs:disable WordPress.Security.NonceVerification.Recommended -- read-only route match.
	$uri   = isset( $_SERVER['REQUEST_URI'] )
		? sanitize_text_field( wp_unslash( $_SERVER['REQUEST_URI'] ) ) : '';
	$route = isset( $_GET['rest_route'] ) && is_scalar( $_GET['rest_route'] )
		? sanitize_text_field( wp_unslash( $_GET['rest_route'] ) ) : '';
	// phpcs:enable
	$path = (string) wp_parse_url( $uri, PHP_URL_PATH );
	foreach ( cpui_guard_session_api_paths() as $prefix ) {
		if ( 0 === strpos( $path, $prefix )
			|| 0 === strpos( '/wp-json' . $route, $prefix ) ) {
			return true;
		}
	}
	return false;
}

function cpui_guard_session_api_nocache() {
	if ( ! cpui_guard_is_session_api_request() ) {
		return;
	}
	if ( ! defined( 'DONOTCACHEPAGE' ) ) {
		define( 'DONOTCACHEPAGE', true );
	}
	// LiteSpeed Cache listens for this; harmless when it is inactive.
	do_action( 'litespeed_control_set_nocache', 'chilly session api #219' );
}

// Late plugins_loaded: LiteSpeed's listener must already be registered.
add_action( 'plugins_loaded', 'cpui_guard_session_api_nocache', 999 );
// Re-assert at dispatch in case anything reset the nocache state.
add_filter(
	'rest_pre_dispatch',
	function ( $result ) {
		cpui_guard_session_api_nocache();
		return $result;
	}
);

/* ------------------------------------------------------------------ */
/* 005 P1 flag 404: rewrite legacy flag URLs server-side              */
/* ------------------------------------------------------------------ */

/**
 * Legacy JS emits .../chilly-ui/flags/<cc>.svg which is not bundled
 * there (intermittent 404 race). Rewrite in the HTML to the theme's
 * bundled flag, or an inline ISO chip data-URI when not bundled.
 */
add_action( 'template_redirect', 'cpui_guard_flag_rewrite', 2 );
function cpui_guard_flag_rewrite() {
	if ( is_admin() || wp_doing_ajax()
		|| ( defined( 'REST_REQUEST' ) && REST_REQUEST ) ) {
		return;
	}
	ob_start(
		function ( $html ) {
			if ( ! is_string( $html ) || false === strpos( $html, 'chilly-ui/flags/' ) ) {
				return $html;
			}
			return preg_replace_callback(
				'#https?://[^"\']*?/chilly-ui/flags/([a-z]{2})\.svg#i',
				function ( $m ) {
					$code = strtolower( $m[1] );
					$path = get_template_directory() . '/assets/flags/' . $code . '.svg';
					if ( file_exists( $path ) ) {
						return get_template_directory_uri() . '/assets/flags/' . $code . '.svg';
					}
					$iso = strtoupper( $code );
					$svg = '<svg xmlns="http://www.w3.org/2000/svg" width="42" height="32">'
						. '<rect width="42" height="32" rx="9" fill="#0A1628"/>'
						. '<text x="21" y="21" font-family="Arial,sans-serif" font-size="12" '
						. 'font-weight="700" fill="#fff" text-anchor="middle">' . $iso . '</text></svg>';
					return 'data:image/svg+xml;base64,' . base64_encode( $svg );
				},
				$html
			);
		}
	);
}

/* ------------------------------------------------------------------ */
/* 003 duplicate login + 006 cart header                              */
/* ------------------------------------------------------------------ */

add_action( 'wp_head', 'cpui_guard_head_css', 1001 );
function cpui_guard_head_css() {
	$css = '';
	// Guest My Account: exactly one login affordance. The companion
	// My eSIMs guest notice must not stack above the Woo login card
	// (theme template no longer embeds it; this covers DB overrides).
	if ( ! is_user_logged_in() ) {
		$css .= 'body.woocommerce-account .cpui-my-esims{display:none!important}';
	}
	// Cart keeps the full premium header cluster (checkout stays
	// logo-only per standing rule). Legacy CSS hides header cart /
	// account anchors; restore the premium actions on cart only.
	$css .= 'html body.woocommerce-cart header .chilly-header__actions{display:flex!important;visibility:visible!important;opacity:1!important}'
		. 'html body.woocommerce-cart header .chilly-header__actions>a,'
		. 'html body.woocommerce-cart header .chilly-header__actions>button,'
		. 'html body.woocommerce-cart header .chilly-header__actions .chilly-pill,'
		. 'html body.woocommerce-cart header .chilly-header__actions .chilly-icon-btn,'
		. 'html body.woocommerce-cart header .chilly-header__actions a.chilly-cart-link,'
		. 'html body.woocommerce-cart header .chilly-header__actions a.chilly-login-btn{display:inline-flex!important;visibility:visible!important;opacity:1!important}';
	$css .= '@media(max-width:560px){html body.woocommerce-cart header .chilly-header__actions a.chilly-login-btn,html body.woocommerce-cart header .chilly-header__actions a.chilly-cart-link{display:none!important}html body.woocommerce-cart header .chilly-logo__img{height:30px!important;width:auto!important;max-width:132px!important}html body.woocommerce-cart header .chilly-header__inner{gap:6px!important;padding-inline:10px!important}html body.woocommerce-cart header .chilly-header__actions{gap:3px!important;margin-left:auto!important}html body.woocommerce-cart header .chilly-header__actions .chilly-pill{padding:6px 8px!important}}';
	$css .= '.cpui-cart-btn{display:inline-flex!important;align-items:center;justify-content:center;min-height:38px;padding:6px 10px;border-radius:999px;border:1px solid var(--border,#e5e7eb);background:var(--surface-2,#f3f4f6);color:var(--ink,#111827);font-weight:700;cursor:pointer}';
	echo '<style id="cpui-guards-009">' . $css . '</style>'; // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped -- static CSS.
}

/**
 * Belt-and-braces for 002: stored rewrite rules can lag a flush
 * (LiteSpeed/object cache), so force the companion page query for the
 * exact top-level slugs. Account endpoints (/my-account/<slug>/) are
 * different paths and unaffected.
 */
add_filter( 'request', 'cpui_guard_force_companion_page', 999 );
function cpui_guard_force_companion_page( $query_vars ) {
	if ( is_admin() ) {
		return $query_vars;
	}
	$path = isset( $_SERVER['REQUEST_URI'] )
		? trim( (string) parse_url( sanitize_text_field( wp_unslash( $_SERVER['REQUEST_URI'] ) ), PHP_URL_PATH ), '/' )
		: '';
	if ( in_array( $path, cpui_guard_root_endpoint_slugs(), true )
		&& get_page_by_path( $path, OBJECT, 'page' ) ) {
		return array(
			'pagename' => $path,
			'page'     => '',
		);
	}
	return $query_vars;
}

/* ------------------------------------------------------------------ */
/* ALP-72 guest My Account: login form inside main, above footer      */
/* ------------------------------------------------------------------ */

/**
 * Legacy chilly-ui renders the unified email-code login/register panel
 * (.csl-wrap, #csl-email) on wp_footer — after <footer>, outside <main> —
 * and removes the WooCommerce login form, leaving a heading-only
 * "My account / Login" page (Sohail screenshot 2026-12-17, SPEC-035).
 * Relocate the real panel into main .woocommerce, drop the duplicate
 * bare "Login" heading, and unhide the Woo form as fallback if the
 * panel is ever missing. No form action/nonce/field is altered.
 */
add_action( 'wp_footer', 'cpui_guard_login_panel_relocate', 9999 );
function cpui_guard_login_panel_relocate() {
	if ( is_admin() || is_user_logged_in() ) {
		return;
	}
	$is_account = function_exists( 'is_account_page' ) && is_account_page();
	if ( ! $is_account ) {
		$path = isset( $_SERVER['REQUEST_URI'] )
			? trim( (string) parse_url( sanitize_text_field( wp_unslash( $_SERVER['REQUEST_URI'] ) ), PHP_URL_PATH ), '/' )
			: '';
		$is_account = ( 'my-account' === $path );
	}
	if ( ! $is_account ) {
		return;
	}
	?>
	<style id="cpui-alp72-login">
	body.woocommerce-account main .csl-wrap{display:flex!important;visibility:visible!important;opacity:1!important;margin:24px auto!important;max-width:520px!important;width:100%!important;box-sizing:border-box}
	body.woocommerce-account main .cpui-login-duplicate-heading{display:none!important}
	</style>
	<script id="cpui-alp72-login-js">
	(function(){
		function relocate(){
			var main=document.querySelector('main'); if(!main) return false;
			var target=main.querySelector('.woocommerce')||main;
			var panel=document.querySelector('.csl-wrap');
			var email=document.querySelector('#csl-email');
			if(panel&&email){
				if(!main.contains(panel)){
					var parent=panel.parentElement;
					target.appendChild(panel);
					if(parent&&parent!==main&&!parent.children.length) parent.remove();
				}
				// Exactly one heading: panel carries "Login / Register".
				main.querySelectorAll('h2').forEach(function(h){
					if(h.textContent.trim()==='Login'&&!panel.contains(h)){
						h.classList.add('cpui-login-duplicate-heading');
					}
				});
				return true;
			}
			// Fallback: never heading-only — unhide WooCommerce login form.
			var woo=document.querySelector('form.woocommerce-form-login');
			if(woo){
				if(!main.contains(woo)) target.appendChild(woo);
				woo.style.removeProperty('display');
				woo.hidden=false;
				return true;
			}
			return false;
		}
		if(!relocate()){
			var tries=0;
			var timer=setInterval(function(){ if(relocate()||++tries>20) clearInterval(timer); },250);
			if(window.MutationObserver){
				var obs=new MutationObserver(function(){ if(relocate()) obs.disconnect(); });
				obs.observe(document.body,{childList:true,subtree:true});
				setTimeout(function(){obs.disconnect();},6000);
			}
		}
	})();
	</script>
	<?php
}
