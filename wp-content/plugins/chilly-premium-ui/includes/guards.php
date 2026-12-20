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
	// ALP-84: verbose page rules are per-page; newly created landing
	// pages 404 on pretty permalinks (pagename=200, blog body class)
	// until rewrites flush. Version-gated, so flush unconditionally.
	flush_rewrite_rules( false );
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
/**
 * Issue #177 unique-prefix resolution: "United Arab" or "Jap" resolves to
 * the one non-empty destination whose name/slug starts with the query.
 * An ambiguous prefix ("United") matches several and returns null, so the
 * filtered grid stays the disambiguation step; never silently pick one.
 */
function cpui_search_unique_prefix_term( $key ) {
	if ( strlen( $key ) < 3 ) {
		return null;
	}
	$terms = get_terms(
		array(
			'taxonomy'   => 'product_cat',
			'hide_empty' => true,
		)
	);
	if ( ! is_array( $terms ) ) {
		return null;
	}
	$slug_key = sanitize_title( $key );
	$matches  = array();
	foreach ( $terms as $candidate ) {
		if ( 0 === strpos( strtolower( $candidate->name ), $key )
			|| 0 === strpos( $candidate->slug, $slug_key ) ) {
			$matches[] = $candidate;
		}
	}
	return ( 1 === count( $matches ) ) ? $matches[0] : null;
}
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
	if ( ! $found ) {
		$found = cpui_search_unique_prefix_term( $key );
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
/* #219/#223 P1 cache/session containment (staging): personalised     */
/* responses must never enter the shared LiteSpeed page cache.        */
/* #219: session API GETs served as cache hits despite no-store, so   */
/* a fresh client received another session's cart. #223: cached       */
/* added-to-cart notices on a product page served to fresh anonymous  */
/* visitors. Marking nocache here prevents future stores; the         */
/* version-bump repair purge (cpui_guard_repair_once) clears entries  */
/* already poisoned. Server-side LiteSpeed "Do Not Cache URIs"        */
/* exclusion for the API paths remains the belt-and-braces hosting    */
/* step queued on #219, because a cache hit bypasses PHP entirely.    */
/* ------------------------------------------------------------------ */

function cpui_guard_session_api_paths() {
	return array(
		'/wp-json/wc/store',
		'/wp-json/chilly/v1/affiliate-share-context',
	);
}

/**
 * Exact-or-slash-boundary prefix match (#231): the bare path
 * /wp-json/wc/store must match its prefix even without a trailing
 * slash, while lookalikes such as /wp-json/wc/storefront must not.
 */
function cpui_guard_path_matches_prefix( $path, $prefix ) {
	return $path === $prefix || 0 === strpos( $path, $prefix . '/' );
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
		if ( cpui_guard_path_matches_prefix( $path, $prefix )
			|| cpui_guard_path_matches_prefix( '/wp-json' . $route, $prefix ) ) {
			return true;
		}
	}
	return false;
}

/**
 * True when this request can render session-personalised HTML (cart
 * notices, counts, account state): a WooCommerce or logged-in session
 * cookie is present, or this is an add-to-cart action. Such responses
 * must not be stored in the shared cache (#223); anonymous requests
 * without these cookies stay cacheable.
 */
function cpui_guard_has_session_context() {
	// phpcs:disable WordPress.Security.NonceVerification.Recommended -- read-only presence check.
	if ( isset( $_REQUEST['add-to-cart'] ) ) {
		return true;
	}
	// phpcs:enable
	$prefixes = array(
		'wp_woocommerce_session_',
		'woocommerce_items_in_cart',
		'woocommerce_cart_hash',
		'wordpress_logged_in_',
	);
	foreach ( array_keys( isset( $_COOKIE ) && is_array( $_COOKIE ) ? $_COOKIE : array() ) as $name ) {
		foreach ( $prefixes as $prefix ) {
			if ( 0 === strpos( (string) $name, $prefix ) ) {
				return true;
			}
		}
	}
	return false;
}

function cpui_guard_session_api_nocache() {
	if ( ! cpui_guard_is_session_api_request()
		&& ! cpui_guard_has_session_context() ) {
		return;
	}
	if ( ! defined( 'DONOTCACHEPAGE' ) ) {
		define( 'DONOTCACHEPAGE', true );
	}
	// LiteSpeed Cache listens for this; harmless when it is inactive.
	do_action( 'litespeed_control_set_nocache', 'chilly session containment #219 #223' );
}

// Late plugins_loaded: LiteSpeed's listener must already be registered.
add_action( 'plugins_loaded', 'cpui_guard_session_api_nocache', 999 );
// Re-assert at dispatch / template time in case anything reset it.
add_filter(
	'rest_pre_dispatch',
	function ( $result ) {
		cpui_guard_session_api_nocache();
		return $result;
	}
);
add_action( 'template_redirect', 'cpui_guard_session_api_nocache', 0 );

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
/* #221 cart hydration: server-rendered Proceed gate                  */
/* ------------------------------------------------------------------ */

/**
 * Woo block cart server-renders Proceed to Checkout as an enabled link
 * while items/total are still skeletons. CSS :has(skeleton) blocks the
 * pointer pre-JS, but cannot stop Tab+Enter or set the accessible
 * state. When the rendered cart HTML contains a skeleton, pre-gate
 * the Proceed link in the HTML itself (aria-disabled + tabindex=-1 +
 * data-chilly-hydrating); theme JS (issue221 block in main.js) clears
 * all three when totals hydrate, re-gates later skeleton episodes,
 * and safety-releases after 15s. No href, price or cart data touched.
 */
add_action( 'template_redirect', 'cpui_guard_221_cart_hydration_gate', 3 );
function cpui_guard_221_cart_hydration_gate() {
	if ( is_admin() || wp_doing_ajax()
		|| ( defined( 'REST_REQUEST' ) && REST_REQUEST )
		|| ! function_exists( 'is_cart' ) || ! is_cart() ) {
		return;
	}
	ob_start(
		function ( $html ) {
			if ( ! is_string( $html )
				|| false === strpos( $html, 'wc-block-components-skeleton__element' )
				|| false === strpos( $html, 'wc-block-cart__submit-button' ) ) {
				return $html;
			}
			return preg_replace_callback(
				'#<a\b([^>]*\bwc-block-cart__submit-button\b[^>]*)>#i',
				function ( $m ) {
					$attrs = $m[1];
					if ( false === stripos( $attrs, 'aria-disabled=' ) ) {
						$attrs .= ' aria-disabled="true"';
					}
					if ( false === stripos( $attrs, 'tabindex=' ) ) {
						$attrs .= ' tabindex="-1"';
					}
					if ( false === stripos( $attrs, 'data-chilly-hydrating=' ) ) {
						$attrs .= ' data-chilly-hydrating="true"';
					}
					return '<a' . $attrs . '>';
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
	// #244: cart and checkout keep the same universal header as product.
	// Legacy CSS hides header cart/account anchors; restore them here.
	$css .= 'html body:is(.woocommerce-cart,.woocommerce-checkout) header .chilly-header__actions{display:flex!important;visibility:visible!important;opacity:1!important}'
		. 'html body:is(.woocommerce-cart,.woocommerce-checkout) header .chilly-header__actions>a,'
		. 'html body:is(.woocommerce-cart,.woocommerce-checkout) header .chilly-header__actions>button,'
		. 'html body:is(.woocommerce-cart,.woocommerce-checkout) header .chilly-header__actions .chilly-pill,'
		. 'html body:is(.woocommerce-cart,.woocommerce-checkout) header .chilly-header__actions .chilly-icon-btn,'
		. 'html body:is(.woocommerce-cart,.woocommerce-checkout) header .chilly-header__actions a.chilly-cart-link,'
		. 'html body:is(.woocommerce-cart,.woocommerce-checkout) header .chilly-header__actions a.chilly-login-btn{display:inline-flex!important;visibility:visible!important;opacity:1!important}';
	$css .= '@media(max-width:560px){html body.chilly-premium header.chilly-header .chilly-header__inner{gap:4px!important;padding-inline:8px!important}html body.chilly-premium header.chilly-header .chilly-logo__img{height:28px!important;max-height:28px!important;width:auto!important;max-width:84px!important}html body.chilly-premium header.chilly-header .chilly-header__actions{gap:3px!important;margin-left:auto!important;flex:0 1 auto!important}html body.chilly-premium header.chilly-header .chilly-header__actions .chilly-pill{padding:6px 7px!important}html body.chilly-premium header.chilly-header .chilly-header__actions .chilly-lang-pill span{display:inline!important}html body.chilly-premium header select{display:none!important}html body header .chilly-header__actions a.chilly-login-btn,html body header .chilly-header__actions a.chilly-cart-link{display:inline-flex!important;visibility:visible!important;opacity:1!important}html body.chilly-premium header.chilly-header .chilly-header__actions a.chilly-login-btn{padding:6px 8px!important;font-size:.82rem!important;white-space:nowrap!important}}';
	// ALP-99: Woo block cart swaps Estimated-total value for a textless
	// skeleton while Store API update-item is in flight (empty grey box).
	// Show a visible Updating label instead; never a stale price.
	$css .= 'html body.woocommerce-cart .wc-block-components-totals-footer-item .wc-block-components-skeleton__element{width:auto!important;min-width:0!important;max-width:100%!important;box-sizing:border-box;height:auto!important;min-height:1.2em!important;overflow:visible!important;background:transparent!important;animation:none!important;text-align:right;line-height:1.2}'
		. 'html body.woocommerce-cart .wc-block-components-totals-footer-item .wc-block-components-skeleton__element::after{content:"Updating…";position:static!important;transform:none!important;animation:none!important;background:none!important;width:auto!important;height:auto!important;white-space:nowrap;color:var(--muted,#6b7280);font-weight:600}';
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

/* ------------------------------------------------------------------ */
/* ALP-100 checkout Step 2/2: honest payment gate, no dead end        */
/* ------------------------------------------------------------------ */

/**
 * Legacy custom checkout (#chilly-pay-wrap) replaces the WooCommerce
 * checkout entirely: no Woo form, no payment-method selector and no
 * place-order control reach the DOM, while the terms banner still
 * says "By placing this order..." (QV FAIL 0/4, 2026-12-18). No
 * gateway is enabled yet (dry-run ON; enabling one is Sohail's
 * decision), so Step 2/2 must say so plainly and offer working
 * routes back instead of a silent dead end. The gate stands down
 * the moment a real payment control exists, never submits an order,
 * and never renders a dummy/no-effect control (SPEC-034/037).
 */
add_action( 'wp_footer', 'cpui_guard_checkout_payment_gate', 9999 );
function cpui_guard_checkout_payment_gate() {
	if ( is_admin() ) {
		return;
	}
	$is_checkout = function_exists( 'is_checkout' ) && is_checkout();
	if ( ! $is_checkout ) {
		$path        = isset( $_SERVER['REQUEST_URI'] )
			? trim( (string) parse_url( sanitize_text_field( wp_unslash( $_SERVER['REQUEST_URI'] ) ), PHP_URL_PATH ), '/' )
			: '';
		$is_checkout = ( 'checkout' === $path );
	}
	if ( ! $is_checkout
		|| ( function_exists( 'is_checkout_pay_page' ) && is_checkout_pay_page() )
		|| ( function_exists( 'is_order_received_page' ) && is_order_received_page() ) ) {
		return;
	}
	$cart_url = function_exists( 'wc_get_cart_url' ) ? wc_get_cart_url() : home_url( '/cart/' );
	$shop_url = home_url( '/destinations/' );
	?>
	<style id="cpui-alp100-checkout-gate-css">
	#cpui-checkout-gate{box-sizing:border-box;max-width:640px;margin:16px auto;padding:20px;border:1px solid var(--border,#e5e7eb);border-radius:16px;background:var(--surface,#fff);color:var(--ink,#111827);text-align:left}
	#cpui-checkout-gate h2{margin:0 0 8px;font-size:1.15rem;line-height:1.3}
	#cpui-checkout-gate p{margin:0 0 16px;color:var(--muted,#4b5563);line-height:1.5}
	#cpui-checkout-gate .cpui-gate-actions{display:flex;flex-wrap:wrap;gap:10px}
	#cpui-checkout-gate a{display:inline-flex;align-items:center;min-height:44px;padding:10px 18px;border-radius:999px;border:1px solid var(--border,#e5e7eb);background:var(--surface-2,#f3f4f6);color:var(--ink,#111827);font-weight:700;text-decoration:none}
	</style>
	<script id="cpui-alp100-checkout-gate-js">
	(function(){
		if (/order-pay|order-received/.test(window.location.pathname)) return;
		function hasPaymentControl(){
			var sel='input[name="payment_method"],#payment,.woocommerce-checkout-payment,.wc-block-components-checkout-step--payment-method';
			var els=document.querySelectorAll(sel);
			for(var i=0;i<els.length;i++){var r=els[i].getBoundingClientRect();
				if(r.width>0&&r.height>0&&getComputedStyle(els[i]).display!=='none') return true;}
			var btns=document.querySelectorAll('button,a,input[type="submit"]');
			for(var j=0;j<btns.length;j++){var t=(btns[j].textContent||btns[j].value||'').trim().toLowerCase();
				if((t.indexOf('place order')===0||t.indexOf('pay now')===0)&&btns[j].getBoundingClientRect().height>0) return true;}
			return false;
		}
		function reconcile(){
			var gate=document.getElementById('cpui-checkout-gate');
			var legal=document.querySelectorAll('#chilly-checkout-legal');
			// ALP-58: plan data terms are honest pre-checkout disclosure
			// and stay visible while gated; only the "By placing this
			// order..." legal banner is reconciled below.
			document.querySelectorAll('.cpui-checkout-terms').forEach(function(t){t.style.removeProperty('display');});
			if(hasPaymentControl()){
				if(gate) gate.remove();
				legal.forEach(function(t){t.style.removeProperty('display');});
				return true;
			}
			if(gate) return false;
			var wrap=document.getElementById('chilly-pay-wrap')||document.querySelector('main');
			if(!wrap) return false;
			gate=document.createElement('section');
			gate.id='cpui-checkout-gate';
			gate.setAttribute('role','status');
			gate.setAttribute('aria-live','polite');
			var h=document.createElement('h2'); h.textContent='Payments are not enabled yet';
			var p=document.createElement('p');
			p.textContent='Online payment is not available on this store yet, so orders cannot be placed right now. Your cart is saved and no payment has been taken.';
			var actions=document.createElement('div'); actions.className='cpui-gate-actions';
			var cart=document.createElement('a'); cart.href=<?php echo wp_json_encode( $cart_url ); ?>; cart.textContent='Back to cart';
			var shop=document.createElement('a'); shop.href=<?php echo wp_json_encode( $shop_url ); ?>; shop.textContent='Continue shopping';
			actions.appendChild(cart); actions.appendChild(shop);
			gate.appendChild(h); gate.appendChild(p); gate.appendChild(actions);
			wrap.appendChild(gate);
			// Reconcile the "By placing this order..." banner: no order
			// can be placed while gated, so it must not imply one can.
			legal.forEach(function(t){t.style.display='none';});
			return false;
		}
		if(!reconcile()){
			var tries=0;
			var timer=setInterval(function(){ if(reconcile()||++tries>20) clearInterval(timer); },250);
			if(window.MutationObserver){
				var obs=new MutationObserver(function(){ reconcile(); });
				obs.observe(document.body,{childList:true,subtree:true});
				setTimeout(function(){obs.disconnect();},6000);
			}
		}
	})();
	</script>
	<?php
}

/* ------------------------------------------------------------------ */
/* ALP-84 named destination paths: redirect, never 404                 */
/* ------------------------------------------------------------------ */

/**
 * Legacy/bookmarked nested destination URLs with no page/category
 * behind them 302 to the live equivalent: India has no published
 * category yet (destinations grid, filtered), japan and
 * united-kingdom categories exist. Top-level ALP-84 landing slugs are
 * real companion pages (cpui_page_definitions), not redirects.
 */
add_action( 'template_redirect', 'cpui_guard_named_404_redirect', 1 );
function cpui_guard_named_404_redirect() {
	if ( is_admin() || wp_doing_ajax() || is_feed() ) {
		return;
	}
	$path = isset( $_SERVER['REQUEST_URI'] )
		? trim( (string) wp_parse_url( sanitize_text_field( wp_unslash( $_SERVER['REQUEST_URI'] ) ), PHP_URL_PATH ), '/' )
		: '';
	$map = array(
		'destination/india'          => add_query_arg( 'cpui_q', 'india', home_url( '/destinations/' ) ),
		'destination/japan/28-days'  => home_url( '/destination/japan/' ),
		'destination/uk/28-days'     => home_url( '/destination/united-kingdom/' ),
		// Legacy root rule shadows this slug even with a top rewrite
		// rule (8/9 landing pages resolve, hotspot blog-404); the
		// existing Local IP & Hotspot page is the live equivalent.
		'esim-for-hotspot'           => home_url( '/local-ip/' ),
	);
	if ( isset( $map[ $path ] ) ) {
		wp_safe_redirect( $map[ $path ], 302 );
		exit;
	}
}

/* ------------------------------------------------------------------ */
/* ALP-86 legacy SEO pages: uniform shell                              */
/* ------------------------------------------------------------------ */

/**
 * /esim-deals/ /regional-esim/ /cheap-unlimited-esim/ /local-ip-esim/
 * (plus locale-prefixed variants) are standalone legacy documents
 * (header.top, no data-theme, legacy footer policy slugs, missing or
 * legacy bottom nav, broken empty-src logo) emitted before
 * template_redirect, so the theme output buffer never sees them
 * (QV 2026-12-18 05:42 FAIL 4/4 combos). Buffer from plugins_loaded,
 * scoped to those slugs only, and rewrite just the shell to the
 * uniform header/footer/bottom-nav. Round 2 (QV 2026-12-18 07:42):
 * the visible header is the one universal component (currency pill,
 * theme toggle, language pill, cart, Log in — same set/order as home);
 * legacy currency/language <select>s stay only as hidden functional
 * sources the picker menus drive, and /local-ip-esim/ (no language
 * select) gets a synthesised hidden source. Theme toggle, pickers
 * and More drawer are real controls, never dummy.
 * Content, prices and plan markup are untouched. Stands down when
 * the legacy header is absent (page already uniform / changed).
 */
function cpui_guard_seo_slugs() {
	return array( 'esim-deals', 'regional-esim', 'cheap-unlimited-esim', 'local-ip-esim' );
}

add_action( 'plugins_loaded', 'cpui_guard_seo_uniform_shell', 0 );
function cpui_guard_seo_uniform_shell() {
	if ( ! isset( $_SERVER['REQUEST_METHOD'] ) || 'GET' !== $_SERVER['REQUEST_METHOD'] ) {
		return;
	}
	$path = isset( $_SERVER['REQUEST_URI'] )
		? trim( (string) parse_url( sanitize_text_field( wp_unslash( $_SERVER['REQUEST_URI'] ) ), PHP_URL_PATH ), '/' )
		: '';
	$stripped = preg_replace( '#^(?:fil|[a-z]{2}(?:-[a-z]{2})?)(/|$)#', '', $path );
	// ALP-86 round 3 sibling: locale home (/es/, /fr/, ...) is the same
	// legacy shell (no data-theme/universal controls); uniformise it too.
	// Plain home (no locale prefix) is the premium theme, never buffered.
	$is_locale_home = '' === $path || ( '' === $stripped && $stripped !== $path );
	// Issue #198 sibling: guide articles (/guides/<slug>/, locale prefix
	// allowed) are the same legacy standalone document and bypassed the
	// universal shell. Article only: the /guides/ index is issue #199.
	$is_guide_article = (bool) preg_match( '#^guides/[^/]+$#', $stripped );
	if ( ! $is_locale_home && ! $is_guide_article && ! in_array( $stripped, cpui_guard_seo_slugs(), true ) ) {
		return;
	}
	if ( '' === $path ) {
		return; // plain home: premium theme owns it
	}
	ob_start( 'cpui_guard_seo_uniform_shell_transform' );
}


/**
 * Issue #350: shell UI labels per locale. The universal shell header
 * and the locale-home section below render server-side, so Google
 * Translate never sees them as English source on a locale document;
 * known locales get real labels, unknown locales keep English.
 */
function cpui_guard_locale_ui_labels( $locale_code ) {
	$labels = array(
		'de'    => array( 'destinations' => 'Reiseziele', 'guides' => 'Ratgeber', 'support' => 'Support', 'login' => 'Anmelden', 'search_label' => 'Reiseziele suchen', 'search_placeholder' => 'Wohin reisen Sie?', 'search_button' => 'eSIMs suchen', 'heading' => 'Alle Reiseziele', 'plan' => '1 Tarif', 'plans' => '%d Tarife', 'from' => 'ab %s' ),
		'es'    => array( 'destinations' => 'Destinos', 'guides' => 'Guías', 'support' => 'Soporte', 'login' => 'Iniciar sesión', 'search_label' => 'Buscar destinos', 'search_placeholder' => '¿Adónde viajas?', 'search_button' => 'Buscar eSIM', 'heading' => 'Todos los destinos', 'plan' => '1 plan', 'plans' => '%d planes', 'from' => 'desde %s' ),
		'fr'    => array( 'destinations' => 'Destinations', 'guides' => 'Guides', 'support' => 'Assistance', 'login' => 'Se connecter', 'search_label' => 'Rechercher des destinations', 'search_placeholder' => 'Où voyagez-vous ?', 'search_button' => 'Rechercher des eSIM', 'heading' => 'Toutes les destinations', 'plan' => '1 forfait', 'plans' => '%d forfaits', 'from' => 'à partir de %s' ),
		'pt'    => array( 'destinations' => 'Destinos', 'guides' => 'Guias', 'support' => 'Suporte', 'login' => 'Entrar', 'search_label' => 'Pesquisar destinos', 'search_placeholder' => 'Para onde você viaja?', 'search_button' => 'Pesquisar eSIMs', 'heading' => 'Todos os destinos', 'plan' => '1 plano', 'plans' => '%d planos', 'from' => 'a partir de %s' ),
		'it'    => array( 'destinations' => 'Destinazioni', 'guides' => 'Guide', 'support' => 'Supporto', 'login' => 'Accedi', 'search_label' => 'Cerca destinazioni', 'search_placeholder' => 'Dove viaggi?', 'search_button' => 'Cerca eSIM', 'heading' => 'Tutte le destinazioni', 'plan' => '1 piano', 'plans' => '%d piani', 'from' => 'da %s' ),
		'nl'    => array( 'destinations' => 'Bestemmingen', 'guides' => 'Gidsen', 'support' => 'Ondersteuning', 'login' => 'Inloggen', 'search_label' => 'Bestemmingen zoeken', 'search_placeholder' => 'Waar reis je naartoe?', 'search_button' => 'eSIMs zoeken', 'heading' => 'Alle bestemmingen', 'plan' => '1 abonnement', 'plans' => '%d abonnementen', 'from' => 'vanaf %s' ),
		'pl'    => array( 'destinations' => 'Kierunki', 'guides' => 'Poradniki', 'support' => 'Pomoc', 'login' => 'Zaloguj się', 'search_label' => 'Szukaj kierunków', 'search_placeholder' => 'Dokąd podróżujesz?', 'search_button' => 'Szukaj eSIM', 'heading' => 'Wszystkie kierunki', 'plan' => '1 plan', 'plans' => '%d planów', 'from' => 'od %s' ),
		'ru'    => array( 'destinations' => 'Направления', 'guides' => 'Гиды', 'support' => 'Поддержка', 'login' => 'Войти', 'search_label' => 'Поиск направлений', 'search_placeholder' => 'Куда вы едете?', 'search_button' => 'Найти eSIM', 'heading' => 'Все направления', 'plan' => '1 тариф', 'plans' => '%d тарифов', 'from' => 'от %s' ),
		'ar'    => array( 'destinations' => 'الوجهات', 'guides' => 'الأدلة', 'support' => 'الدعم', 'login' => 'تسجيل الدخول', 'search_label' => 'ابحث عن الوجهات', 'search_placeholder' => 'إلى أين تسافر؟', 'search_button' => 'ابحث عن eSIM', 'heading' => 'جميع الوجهات', 'plan' => 'باقة واحدة', 'plans' => '%d باقات', 'from' => 'ابتداءً من %s' ),
		'hi'    => array( 'destinations' => 'गंतव्य', 'guides' => 'गाइड', 'support' => 'सहायता', 'login' => 'लॉग इन करें', 'search_label' => 'गंतव्य खोजें', 'search_placeholder' => 'आप कहाँ यात्रा कर रहे हैं?', 'search_button' => 'eSIM खोजें', 'heading' => 'सभी गंतव्य', 'plan' => '1 प्लान', 'plans' => '%d प्लान', 'from' => '%s से' ),
		'ur'    => array( 'destinations' => 'منزلیں', 'guides' => 'رہنما', 'support' => 'معاونت', 'login' => 'لاگ ان کریں', 'search_label' => 'منزلیں تلاش کریں', 'search_placeholder' => 'آپ کہاں سفر کر رہے ہیں؟', 'search_button' => 'eSIM تلاش کریں', 'heading' => 'تمام منزلیں', 'plan' => '1 پلان', 'plans' => '%d پلان', 'from' => '%s سے' ),
		'ja'    => array( 'destinations' => '目的地', 'guides' => 'ガイド', 'support' => 'サポート', 'login' => 'ログイン', 'search_label' => '目的地を検索', 'search_placeholder' => 'どこへ旅行しますか？', 'search_button' => 'eSIMを検索', 'heading' => 'すべての目的地', 'plan' => '1プラン', 'plans' => '%dプラン', 'from' => '%sから' ),
		'ko'    => array( 'destinations' => '목적지', 'guides' => '가이드', 'support' => '지원', 'login' => '로그인', 'search_label' => '목적지 검색', 'search_placeholder' => '어디로 여행하시나요?', 'search_button' => 'eSIM 검색', 'heading' => '모든 목적지', 'plan' => '요금제 1개', 'plans' => '요금제 %d개', 'from' => '%s부터' ),
		'zh-cn' => array( 'destinations' => '目的地', 'guides' => '指南', 'support' => '支持', 'login' => '登录', 'search_label' => '搜索目的地', 'search_placeholder' => '您要去哪里旅行？', 'search_button' => '搜索 eSIM', 'heading' => '所有目的地', 'plan' => '1 个套餐', 'plans' => '%d 个套餐', 'from' => '%s 起' ),
		'zh-tw' => array( 'destinations' => '目的地', 'guides' => '指南', 'support' => '支援', 'login' => '登入', 'search_label' => '搜尋目的地', 'search_placeholder' => '您要去哪裡旅行？', 'search_button' => '搜尋 eSIM', 'heading' => '所有目的地', 'plan' => '1 個方案', 'plans' => '%d 個方案', 'from' => '%s 起' ),
		'th'    => array( 'destinations' => 'จุดหมาย', 'guides' => 'คู่มือ', 'support' => 'ฝ่ายสนับสนุน', 'login' => 'เข้าสู่ระบบ', 'search_label' => 'ค้นหาจุดหมาย', 'search_placeholder' => 'คุณเดินทางไปไหน?', 'search_button' => 'ค้นหา eSIM', 'heading' => 'จุดหมายทั้งหมด', 'plan' => '1 แพ็กเกจ', 'plans' => '%d แพ็กเกจ', 'from' => 'เริ่มต้น %s' ),
		'vi'    => array( 'destinations' => 'Điểm đến', 'guides' => 'Hướng dẫn', 'support' => 'Hỗ trợ', 'login' => 'Đăng nhập', 'search_label' => 'Tìm điểm đến', 'search_placeholder' => 'Bạn đi du lịch ở đâu?', 'search_button' => 'Tìm eSIM', 'heading' => 'Tất cả điểm đến', 'plan' => '1 gói', 'plans' => '%d gói', 'from' => 'từ %s' ),
		'id'    => array( 'destinations' => 'Destinasi', 'guides' => 'Panduan', 'support' => 'Dukungan', 'login' => 'Masuk', 'search_label' => 'Cari destinasi', 'search_placeholder' => 'Anda bepergian ke mana?', 'search_button' => 'Cari eSIM', 'heading' => 'Semua destinasi', 'plan' => '1 paket', 'plans' => '%d paket', 'from' => 'mulai %s' ),
		'ms'    => array( 'destinations' => 'Destinasi', 'guides' => 'Panduan', 'support' => 'Sokongan', 'login' => 'Log masuk', 'search_label' => 'Cari destinasi', 'search_placeholder' => 'Anda melancong ke mana?', 'search_button' => 'Cari eSIM', 'heading' => 'Semua destinasi', 'plan' => '1 pelan', 'plans' => '%d pelan', 'from' => 'dari %s' ),
		'tl'    => array( 'destinations' => 'Mga destinasyon', 'guides' => 'Mga gabay', 'support' => 'Suporta', 'login' => 'Mag-log in', 'search_label' => 'Maghanap ng destinasyon', 'search_placeholder' => 'Saan ka maglalakbay?', 'search_button' => 'Maghanap ng eSIM', 'heading' => 'Lahat ng destinasyon', 'plan' => '1 plano', 'plans' => '%d plano', 'from' => 'mula %s' ),
		'fil'   => array( 'destinations' => 'Mga destinasyon', 'guides' => 'Mga gabay', 'support' => 'Suporta', 'login' => 'Mag-log in', 'search_label' => 'Maghanap ng destinasyon', 'search_placeholder' => 'Saan ka maglalakbay?', 'search_button' => 'Maghanap ng eSIM', 'heading' => 'Lahat ng destinasyon', 'plan' => '1 plano', 'plans' => '%d plano', 'from' => 'mula %s' ),
	);
	$english = array( 'destinations' => 'Destinations', 'guides' => 'Guides', 'support' => 'Support', 'login' => 'Log in', 'search_label' => 'Search destinations', 'search_placeholder' => 'Where are you travelling?', 'search_button' => 'Search eSIMs', 'heading' => 'All destinations', 'plan' => '1 plan', 'plans' => '%d plans', 'from' => 'from %s' );
	return $labels[ strtolower( (string) $locale_code ) ] ?? $english;
}

/**
 * Issue #350: locale home (/de/, /es/, ...) is a legacy SEO document
 * with hero text and destination links only -- no destination cards,
 * prices or search, unlike the English home. Derive the section live
 * from published product categories and their from-prices (same
 * helpers the English home cards use); nothing product-related is
 * hardcoded. Card links prefer the locale destination page when one
 * exists, else the live product-category archive.
 */
function cpui_guard_locale_home_section( $locale_code ) {
	if ( ! function_exists( 'cpui_destination_categories' ) || ! function_exists( 'cpui_category_from_prices' ) ) {
		return '';
	}
	$categories = cpui_destination_categories( 8 );
	if ( ! $categories ) {
		return '';
	}
	$ui          = cpui_guard_locale_ui_labels( $locale_code );
	$from_prices = cpui_category_from_prices();
	$cards       = '';
	foreach ( $categories as $term ) {
		$locale_page = function_exists( 'get_page_by_path' )
			? get_page_by_path( $locale_code . '/destination/' . $term->slug )
			: null;
		if ( $locale_page ) {
			$href = home_url( '/' . $locale_code . '/destination/' . $term->slug . '/' );
		} else {
			$term_link = function_exists( 'get_term_link' ) ? get_term_link( $term ) : '';
			$href      = ( $term_link && ! is_wp_error( $term_link ) )
				? $term_link
				: home_url( '/product-category/' . $term->slug . '/' );
		}
		$meta = sprintf( 1 === (int) $term->count ? $ui['plan'] : $ui['plans'], (int) $term->count );
		if ( isset( $from_prices[ (int) $term->term_id ] ) && $from_prices[ (int) $term->term_id ] > 0 ) {
			$price = function_exists( 'wc_price' )
				? wp_strip_all_tags( wc_price( $from_prices[ (int) $term->term_id ] ) )
				: number_format_i18n( $from_prices[ (int) $term->term_id ], 2 );
			$meta .= ' · ' . sprintf( $ui['from'], $price );
		}
		$initial = function_exists( 'mb_substr' ) ? mb_substr( $term->name, 0, 1 ) : substr( $term->name, 0, 1 );
		$cards  .= '<article class="cpui-card cpui-dest-card"><a class="cpui-dest-link" href="' . esc_url( $href ) . '">'
			. '<span class="cpui-dest-initial" aria-hidden="true">' . esc_html( $initial ) . '</span>'
			. '<span class="cpui-dest-name">' . esc_html( $term->name ) . '</span>'
			. '<span class="cpui-dest-meta">' . esc_html( $meta ) . '</span></a></article>';
	}
	return '<section class="cpui-locale-home" data-cpui-locale-home="">'
		. '<form class="chilly-search chilly-locale-search" role="search" method="get" action="' . esc_url( home_url( '/shop/' ) ) . '">'
		. '<label class="screen-reader-text" for="cpui-locale-search">' . esc_html( $ui['search_label'] ) . '</label>'
		. '<input id="cpui-locale-search" type="search" name="s" placeholder="' . esc_attr( $ui['search_placeholder'] ) . '" autocomplete="off">'
		. '<input type="hidden" name="post_type" value="product">'
		. '<button type="submit" class="chilly-btn chilly-btn--primary">' . esc_html( $ui['search_button'] ) . '</button></form>'
		. '<h2>' . esc_html( $ui['heading'] ) . '</h2>'
		. '<div class="cpui-grid cpui-grid-dest">' . $cards . '</div></section>';
}

function cpui_guard_seo_uniform_shell_transform( $html ) {
	// Legacy shells: SEO <header class="top">, locale home chilly-loc-header.
	if ( ! is_string( $html )
		|| ( false === strpos( $html, '<header class="top">' )
			&& false === strpos( $html, '<header class="chilly-loc-header">' ) ) ) {
		return $html;
	}
	$home      = home_url( '/' );
	$theme_uri = get_template_directory_uri();
	$logo      = $theme_uri . '/assets/img/chilly-red-logo-light.svg';
	$logo_dark = $theme_uri . '/assets/img/chilly-red-logo-dark.svg';
	$cart_n    = function_exists( 'chilly_premium_cart_count' ) ? chilly_premium_cart_count() : 0;
	// ALP-86 round 3: language pill reflects the chosen language, never a
	// stale EN/US default. Locale comes from the URL prefix (/es/...);
	// shell JS re-syncs from select/googtrans/storage after a choice.
	$locale_code  = 'en';
	$req_path     = isset( $_SERVER['REQUEST_URI'] )
		? trim( (string) parse_url( sanitize_text_field( wp_unslash( $_SERVER['REQUEST_URI'] ) ), PHP_URL_PATH ), '/' )
		: '';
	if ( preg_match( '#^((?:fil|[a-z]{2}(?:-[a-z]{2})?))(/|$)#', $req_path, $lm )
		&& ! in_array( $lm[1], cpui_guard_seo_slugs(), true ) ) {
		$locale_code = $lm[1];
	}
	$locale_flags  = array(
		'en' => 'us', 'es' => 'es', 'ar' => 'ae', 'hi' => 'in', 'ur' => 'pk',
		'zh-cn' => 'cn', 'zh-tw' => 'tw', 'ko' => 'kr', 'ja' => 'jp',
		'th' => 'th', 'vi' => 'vn', 'id' => 'id', 'ms' => 'my', 'tl' => 'ph', 'fil' => 'ph',
		'my' => 'mm', 'km' => 'kh', 'lo' => 'la', 'bn' => 'bd', 'ta' => 'in',
		'te' => 'in', 'ml' => 'in', 'fr' => 'fr', 'de' => 'de', 'pt' => 'pt',
		'ru' => 'ru',
	);
	$locale_labels = array(
		'en' => 'English, US', 'es' => 'Español', 'ar' => 'العربية',
		'hi' => 'हिन्दी', 'ur' => 'اردو', 'zh-cn' => '简体中文',
		'zh-tw' => '繁體中文', 'ko' => '한국어', 'ja' => '日本語',
		'th' => 'ไทย', 'vi' => 'Tiếng Việt', 'id' => 'Bahasa Indonesia',
		'ms' => 'Bahasa Melayu', 'tl' => 'Filipino', 'fil' => 'Filipino', 'my' => 'မြန်မာ',
		'km' => 'ខ្មែរ', 'lo' => 'ລາວ', 'bn' => 'বাংলা', 'ta' => 'தமிழ்',
		'te' => 'తెలుగు', 'ml' => 'മലയാളം', 'fr' => 'Français',
		'de' => 'Deutsch', 'pt' => 'Português', 'ru' => 'Русский',
	);
	$locale_flag  = $locale_flags[ $locale_code ] ?? 'us';
	$ui_labels    = cpui_guard_locale_ui_labels( $locale_code );
	$locale_label = $locale_labels[ $locale_code ] ?? strtoupper( $locale_code );
	$locale_short = strtoupper( explode( '-', $locale_code )[0] );

	// ALP-86 round 2: legacy currency/language <select>s are functional
	// sources only, hidden exactly like home (visible controls are the
	// universal pills below). Classify, normalise and hide each one;
	// /local-ip-esim/ has no language select, so synthesise a hidden
	// code-valued source the picker drives via lazy Google Translate
	// (the home mechanism) instead of leaving the page languageless.
	$selects       = '';
	$has_currency  = false;
	$has_language  = false;
	$currency_code = 'USD';
	if ( preg_match( '#<header class="(?:top|chilly-loc-header)">.*?</header>#is', $html, $hm )
		&& preg_match_all( '#<select\b.*?</select>#is', $hm[0], $sm ) ) {
		foreach ( $sm[0] as $select ) {
			$is_currency = false !== strpos( $select, 'chilly-currency-select' );
			$select      = preg_replace( '/\sstyle="[^"]*"/i', '', $select, 1 );
			if ( $is_currency ) {
				$has_currency = true;
				if ( preg_match( '#<option[^>]*\bselected\b[^>]*>([^<]+)</option>#i', $select, $om ) ) {
					$currency_code = trim( $om[1] );
				}
				$select = preg_replace( '#<select\b#i', '<select data-cpui-seo-currency="" style="display:none!important" aria-hidden="true" tabindex="-1"', $select, 1 );
			} else {
				$has_language = true;
				if ( false === strpos( $select, 'chilly-language-select' ) ) {
					$select = preg_replace( '#<select\b([^>]*?)class="([^"]*)"#i', '<select$1class="$2 chilly-language-select"', $select, 1 );
					if ( false === strpos( $select, 'chilly-language-select' ) ) {
						$select = preg_replace( '#<select\b#i', '<select class="chilly-language-select"', $select, 1 );
					}
				}
				$select = preg_replace( '#<select\b#i', '<select data-cpui-seo-language="" style="display:none!important" aria-hidden="true" tabindex="-1"', $select, 1 );
			}
			$selects .= $select;
		}
	}
	if ( ! $has_language ) {
		// Issue #350: selected = actual page locale, never stale English.
		$lang_options = array(
			'en' => 'English', 'ar' => 'العربية', 'es' => 'Español',
			'hi' => 'हिन्दी', 'ur' => 'اردو', 'zh-CN' => '简体中文',
			'zh-TW' => '繁體中文', 'fr' => 'Français', 'de' => 'Deutsch',
			'pt' => 'Português', 'ru' => 'Русский', 'ja' => '日本語',
			'ko' => '한국어',
		);
		$selects     .= '<select class="chilly-language-select" data-cpui-seo-language="" style="display:none!important" aria-hidden="true" tabindex="-1" aria-label="Language">';
		foreach ( $lang_options as $code => $label ) {
			$selects .= '<option value="' . esc_attr( $code ) . '"'
				. ( strtolower( $code ) === strtolower( $locale_code ) ? ' selected' : '' )
				. '>' . esc_html( $label ) . '</option>';
		}
		$selects .= '</select>';
	}
	if ( ! $has_currency ) {
		$selects .= '<select class="chilly-currency-select" data-cpui-seo-currency="" style="display:none!important" aria-hidden="true" tabindex="-1" aria-label="Currency">'
			. '<option value="USD" selected>USD</option><option value="AED">AED</option>'
			. '<option value="EUR">EUR</option><option value="GBP">GBP</option>'
			. '<option value="INR">INR</option><option value="SAR">SAR</option></select>';
	}

	// One universal header component: identical markup, control set and
	// order to patterns/header.php (home): logo, primary nav, currency
	// pill, theme toggle, language pill, cart, Log in.
	$header = '<header class="chilly-header" data-chilly-header="">'
		. '<div class="chilly-header__inner">'
		. '<a class="chilly-logo" href="' . esc_url( $home ) . '" rel="home" aria-label="Chilly — home">'
		. '<img decoding="async" class="chilly-logo__img" data-chilly-logo="" data-logo-light="' . esc_url( $logo ) . '" data-logo-dark="' . esc_url( $logo_dark ) . '" src="' . esc_url( $logo ) . '" alt="Chilly.RED" width="196" height="44"></a>'
		. '<nav class="chilly-nav" aria-label="Primary"><ul class="chilly-nav__list">'
		. '<li><a href="' . esc_url( home_url( '/destinations/' ) ) . '">' . esc_html( $ui_labels['destinations'] ) . '</a></li>'
		. '<li><a href="' . esc_url( home_url( '/guides/' ) ) . '">' . esc_html( $ui_labels['guides'] ) . '</a></li>'
		. '<li><a href="' . esc_url( home_url( '/support/' ) ) . '">' . esc_html( $ui_labels['support'] ) . '</a></li>'
		. '</ul></nav>'
		. '<div class="chilly-header__actions">' . $selects
		. '<button class="chilly-pill chilly-currency-pill" type="button" data-chilly-currency="" aria-haspopup="menu" aria-expanded="false" aria-label="Change currency">'
		. '<span class="chilly-currency-code">' . esc_html( $currency_code ) . '</span></button>'
		. '<button class="chilly-icon-btn chilly-theme-toggle" type="button" data-theme-toggle="" aria-pressed="false" aria-label="Switch to dark mode">'
		. '<svg class="chilly-icon-moon" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3 7 7 0 0 0 21 12.8z"/></svg>'
		. '<svg class="chilly-icon-sun" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M4.9 4.9l1.4 1.4m11.4 11.4 1.4 1.4M2 12h2m16 0h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg></button>'
		. '<button class="chilly-pill chilly-lang-pill" type="button" data-chilly-language="" aria-haspopup="menu" aria-expanded="false" aria-label="' . esc_attr( 'Change language (' . $locale_label . ')' ) . '">'
		. '<img src="' . esc_url( $theme_uri . '/assets/flags/' . $locale_flag . '.svg' ) . '" alt="" width="20" height="15" loading="lazy"><span>' . esc_html( $locale_short ) . '</span></button>'
		. '<a class="chilly-icon-btn chilly-cart-link" href="' . esc_url( home_url( '/cart/' ) ) . '" aria-label="Cart">'
		. '<svg viewBox="0 0 24 24" width="21" height="21" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="9" cy="20" r="1.6"/><circle cx="17" cy="20" r="1.6"/><path d="M3 3h2l2.4 12.4a1 1 0 0 0 1 .6h8.9a1 1 0 0 0 1-.8L20 7H6"/></svg>'
		. '<span class="chilly-cart-count"' . ( $cart_n ? '' : ' hidden' ) . '>' . esc_html( $cart_n ) . '</span></a>'
		. '<a class="chilly-btn chilly-btn--primary chilly-login-btn" href="' . esc_url( home_url( '/my-account/' ) ) . '">' . esc_html( $ui_labels['login'] ) . '</a>'
		. '</div></div></header>';
	$html = preg_replace( '#<header class="(?:top|chilly-loc-header)">.*?</header>#is', $header, $html, 1 );

	$footer = '<footer class="chilly-site-footer"><div class="chilly-footer-inner">'
		. '<p class="chilly-footer-copy">© ' . esc_html( gmdate( 'Y' ) ) . ' Chilly. All rights reserved.</p>'
		. '<nav class="chilly-footer-legal" aria-label="Legal">'
		. '<a href="' . esc_url( home_url( '/terms-and-conditions/' ) ) . '">Terms</a>'
		. '<a href="' . esc_url( home_url( '/refund-and-returns-policy/' ) ) . '">Refund Policy</a>'
		. '<a href="' . esc_url( home_url( '/privacy-policy/' ) ) . '">Privacy Policy</a>'
		. '<a href="' . esc_url( home_url( '/acceptable-use-policy/' ) ) . '">Acceptable Use</a>'
		. '<a href="' . esc_url( home_url( '/affiliate/' ) ) . '">Affiliate</a>'
		. '</nav></div></footer>';
	// Locale home footer carries a class (chilly-loc-footer); SEO footer is bare.
	$html = preg_replace( '#<footer\b[^>]*>.*?</footer>#is', $footer, $html, 1 );

	// Drop legacy bottom nav; uniform one is inserted below.
	$html = preg_replace( '#<nav\b[^>]*\bid=["\']chilly-bottom-nav["\'][^>]*>.*?</nav>#is', '', $html );

	// Bottom nav identical to patterns/header.php (icons + labels);
	// no item is active on SEO slugs, exactly as home marks only Home.
	$bottom = '<nav class="chilly-bottom-nav" aria-label="Quick navigation">'
		. '<a class="chilly-bottom-nav__item" href="' . esc_url( $home ) . '">'
		. '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 10.5 12 3l9 7.5"/><path d="M5 9.5V21h14V9.5"/></svg><span>Home</span></a>'
		. '<a class="chilly-bottom-nav__item" href="' . esc_url( home_url( '/destinations/' ) ) . '">'
		. '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="7" y="2.5" width="10" height="19" rx="2"/><path d="M11 18.5h2"/></svg><span>eSIM</span></a>'
		. '<a class="chilly-bottom-nav__item" href="' . esc_url( home_url( '/my-account/' ) ) . '">'
		. '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 3.6-6.5 8-6.5s8 2.5 8 6.5"/></svg><span>Login</span></a>'
		. '<button class="chilly-bottom-nav__item" type="button" data-chilly-menu-toggle="" aria-expanded="false" aria-controls="chilly-more-drawer">'
		. '<svg viewBox="0 0 24 24" width="22" height="22" fill="currentColor" aria-hidden="true"><circle cx="5" cy="12" r="1.8"/><circle cx="12" cy="12" r="1.8"/><circle cx="19" cy="12" r="1.8"/></svg><span>More</span></button>'
		. '</nav>'
		. '<div id="chilly-more-drawer" class="chilly-more-drawer" hidden><nav aria-label="Mobile">'
		. '<ul class="chilly-more-drawer__list">'
		. '<li><a href="' . esc_url( home_url( '/destinations/' ) ) . '">Destinations</a></li>'
		. '<li><a href="' . esc_url( home_url( '/guides/' ) ) . '">Guides</a></li>'
		. '<li><a href="' . esc_url( home_url( '/support/' ) ) . '">Support</a></li>'
		. '<li><a href="' . esc_url( home_url( '/affiliate/' ) ) . '">Affiliate</a></li>'
		. '</ul><ul class="chilly-more-drawer__list chilly-more-drawer__list--secondary">'
		. '<li><a href="' . esc_url( home_url( '/my-account/' ) ) . '">Log in / Register</a></li>'
		. '<li><a href="' . esc_url( home_url( '/cart/' ) ) . '">Cart</a></li>'
		. '</ul></nav></div>'
		. '<script id="cpui-seo-shell-js">(function(){'
		. 'var t=document.querySelector("[data-theme-toggle]");'
		. 'function sync(){var d=document.documentElement.getAttribute("data-theme")==="dark";'
		. 'if(t){t.setAttribute("aria-pressed",d?"true":"false");t.setAttribute("aria-label",d?"Switch to light mode":"Switch to dark mode");}'
		. 'var img=document.querySelector("[data-chilly-logo]");'
		. 'if(img){img.src=d?img.getAttribute("data-logo-dark"):img.getAttribute("data-logo-light");}}'
		. 'sync();'
		. 'if(t){t.addEventListener("click",function(){'
		. 'var v=document.documentElement.getAttribute("data-theme")==="dark"?"light":"dark";'
		. 'document.documentElement.setAttribute("data-theme",v);'
		. 'document.documentElement.setAttribute("data-chilly-theme",v);'
		. 'try{localStorage.setItem("chilly-theme",v);localStorage.setItem("chilly_theme_manual",v);}catch(e){}'
		. 'sync();});}'
		// Picker menus (home pattern): pills open a real menu built from
		// the hidden legacy select; choosing drives that select + change
		// event so its legacy handler (currency cookie/redirect, locale
		// navigation) runs unchanged. Code-valued language options (the
		// synthesised /local-ip-esim/ source) use lazy Google Translate.
		. 'function closeMenus(){document.querySelectorAll(".chilly-picker-menu").forEach(function(m){m.remove();});'
		. 'document.querySelectorAll("[data-chilly-currency],[data-chilly-language]").forEach(function(b){b.setAttribute("aria-expanded","false");});}'
		. 'function loadTranslate(){if(window.__cpuiSeoTranslate)return;window.__cpuiSeoTranslate=true;'
		. 'window.googleTranslateElementInit=function(){try{new google.translate.TranslateElement({pageLanguage:"en",autoDisplay:false},"cpui-seo-translate");}catch(e){}};'
		. 'var d=document.createElement("div");d.hidden=true;d.id="cpui-seo-translate";d.setAttribute("aria-hidden","true");'
		. 'd.style.cssText="position:absolute;left:-9999px;top:-9999px;width:1px;height:1px;overflow:hidden";document.body.appendChild(d);'
		. 'var s=document.createElement("script");s.src="https://translate.google.com/translate_a/element.js?cb=googleTranslateElementInit";s.async=true;document.head.appendChild(s);}'
		. 'try{var gt=document.cookie.match(/(?:^|; )googtrans=([^;]*)/);if(gt&&decodeURIComponent(gt[1])!=="/en/en")loadTranslate();}catch(e){}'
		// ALP-86 round 3: pill must reflect chosen language (code, flag,
		// aria) from URL locale, hidden-select selection, googtrans
		// cookie or storage -- never stale EN/US after Espanol.
		. 'var LANG_FLAGS={en:"us",es:"es",ar:"ae",hi:"in",ur:"pk","zh-cn":"cn","zh-tw":"tw",ko:"kr",ja:"jp",th:"th",vi:"vn",id:"id",ms:"my",tl:"ph",my:"mm",km:"kh",lo:"la",bn:"bd",ta:"in",te:"in",ml:"in",fr:"fr",de:"de",pt:"pt",ru:"ru"};'
		. 'function syncLangPill(code,label){var btn=document.querySelector("[data-chilly-language]");if(!btn||!code)return;'
		. 'code=String(code).toLowerCase();var span=btn.querySelector("span");if(span)span.textContent=code.split("-")[0].toUpperCase();'
		. 'var img=btn.querySelector("img"),flag=LANG_FLAGS[code];if(img&&flag)img.src=img.src.replace(/\/[a-z]{2}\.svg(\?.*)?$/,"/"+flag+".svg");'
		. 'if(label)btn.setAttribute("aria-label","Change language ("+label+")");}'
		. 'function syncLangPillFromState(){var code=null,label=null;'
		. 'var m=location.pathname.match(/^\/([a-z]{2}(?:-[a-z]{2})?)(\/|$)/);'
		. 'if(m&&LANG_FLAGS[m[1]])code=m[1];'
		. 'var sel=document.querySelector("[data-cpui-seo-language]");'
		. 'if(sel){var o=sel.options[sel.selectedIndex];'
		. 'if(o){var um=String(o.value).match(/\/([a-z]{2}(?:-[a-z]{2})?)\//);'
		. 'if(um&&LANG_FLAGS[um[1]]){code=um[1];label=o.textContent.trim();}'
		. 'else if(/^[a-z]{2,3}(-[A-Za-z]{2})?$/.test(o.value)&&o.value!=="en"){code=o.value;label=o.textContent.trim();}}}'
		. 'if(!code){var gt=document.cookie.match(/(?:^|; )googtrans=\/en\/([a-zA-Z-]{2,5})/);if(gt&&gt[1]!=="en")code=gt[1];}'
		. 'if(!code){try{var st=localStorage.getItem("chilly_language");if(st&&st!=="en")code=st;}catch(e){}}'
		. 'if(code&&!label&&sel){Array.prototype.forEach.call(sel.options,function(o){'
		. 'if(String(o.value).toLowerCase()===String(code).toLowerCase())label=o.textContent.trim();});}'
		. 'if(code)syncLangPill(code,label);}'
		// Issue #350: code-valued choice on a locale path must navigate
		// (English strips the prefix, another locale swaps it); reload
		// kept the German document forever. Non-locale paths return
		// null and keep the googtrans+reload behaviour below.
		. 'function cpuiLocaleTarget(path,value){var LOC={ar:1,es:1,hi:1,"zh-cn":1,"zh-tw":1,th:1,ms:1,ja:1,ko:1,vi:1,id:1,tl:1,fil:1,fr:1,de:1,pt:1,it:1,nl:1,pl:1,ru:1,uk:1,tr:1,el:1,cs:1,hu:1,ro:1,bg:1,hr:1,sr:1,da:1,sv:1,no:1,fi:1,fa:1,ur:1,he:1,az:1,ka:1,hy:1,kk:1,uz:1,mn:1,ne:1,si:1,bn:1,ta:1,te:1,mr:1,gu:1,pa:1,kn:1,ml:1,my:1,km:1,lo:1,sw:1,ha:1,yo:1,ig:1,am:1,af:1,so:1,zu:1,ht:1,qu:1};'
		. 'var m=String(path||"").match(/^\/(fil|[a-z]{2}(?:-[a-z]{2})?)(\/.*)?$/);if(!m||!LOC[m[1]])return null;'
		. 'var rest=(m[2]||"/").replace(/^[\\\\/]+/,"/");if(value==="en")return rest;'
		. 'var nl=String(value||"").toLowerCase();if(nl==="tl")nl="fil";'
		. 'if(LOC[nl]&&nl!==m[1])return "/"+nl+rest;return null;}'
		. 'function openMenu(btn,sel){var was=btn.getAttribute("aria-expanded")==="true";closeMenus();if(was||!sel)return;'
		. 'var menu=document.createElement("div");menu.className="chilly-picker-menu";menu.setAttribute("role","menu");'
		. 'Array.prototype.forEach.call(sel.options,function(o){var item=document.createElement("button");item.type="button";'
		. 'item.className="chilly-picker-menu__item";item.setAttribute("role","menuitemradio");'
		. 'item.setAttribute("aria-checked",o.selected?"true":"false");item.textContent=o.textContent.trim();'
		. 'item.addEventListener("click",function(){closeMenus();'
		. 'if(sel.hasAttribute("data-cpui-seo-language")){var um=String(o.value).match(/\/([a-z]{2}(?:-[a-z]{2})?)\//);syncLangPill(um?um[1]:o.value,o.textContent.trim());}'
		. 'if(/^https?:\/\//.test(o.value)){location.href=o.value;return;}'
		. 'if(sel.hasAttribute("data-cpui-seo-language")&&/^[a-z]{2,3}(-[A-Za-z]{2})?$/.test(o.value)){'
		. 'document.cookie="googtrans="+(o.value==="en"?"/en/en":"/en/"+o.value)+";path=/;max-age=31536000;SameSite=Lax";'
		. 'try{localStorage.setItem("chilly_language",o.value);}catch(e){}'
		. 'var target=cpuiLocaleTarget(location.pathname,o.value);'
		. 'if(target){location.href=target;return;}location.reload();return;}'
		. 'sel.value=o.value;sel.dispatchEvent(new Event("change",{bubbles:true}));});'
		. 'menu.appendChild(item);});'
		. 'document.body.appendChild(menu);var r=btn.getBoundingClientRect();'
		. 'menu.style.top=(r.bottom+8)+"px";menu.style.left=Math.max(8,Math.min(r.left,window.innerWidth-208))+"px";'
		. 'btn.setAttribute("aria-expanded","true");}'
		. 'var curBtn=document.querySelector("[data-chilly-currency]"),curSel=document.querySelector("[data-cpui-seo-currency]");'
		. 'try{var saved=localStorage.getItem("chilly_currency_manual");'
		. 'if(curBtn&&saved&&/^[A-Z]{3}$/.test(saved))curBtn.querySelector(".chilly-currency-code").textContent=saved;}catch(e){}'
		. 'if(curBtn)curBtn.addEventListener("click",function(e){e.stopPropagation();openMenu(curBtn,curSel);});'
		. 'var langBtn=document.querySelector("[data-chilly-language]"),langSel=document.querySelector("[data-cpui-seo-language]");'
		. 'syncLangPillFromState();'
		. 'if(langBtn)langBtn.addEventListener("click",function(e){e.stopPropagation();'
		. 'if(langSel&&langSel.options.length&&!/^https?:\/\//.test(langSel.options[0].value))loadTranslate();'
		. 'openMenu(langBtn,langSel);});'
		. 'document.addEventListener("click",function(e){if(!e.target.closest(".chilly-picker-menu"))closeMenus();});'
		. 'document.addEventListener("keydown",function(e){if(e.key==="Escape")closeMenus();});'
		. 'var ln=document.getElementById("chilly-bottom-nav");if(ln){ln.remove();}new MutationObserver(function(){var x=document.getElementById("chilly-bottom-nav");if(x){x.remove();}}).observe(document.body,{childList:true});var b=document.querySelector("[data-chilly-menu-toggle]"),dr=document.getElementById("chilly-more-drawer");'
		. 'if(b&&dr){b.addEventListener("click",function(){'
		. 'var open=dr.hidden;dr.hidden=!open;b.setAttribute("aria-expanded",open?"true":"false");});}'
		. '})();</script>';
	// Issue #350: locale home gains live destination cards/prices/search.
	if ( $req_path === $locale_code && 'en' !== $locale_code
		&& false === strpos( $html, 'data-cpui-locale-home' )
		&& false === strpos( $html, 'cpui-dest-card' ) ) {
		$locale_section = cpui_guard_locale_home_section( $locale_code );
		if ( '' !== $locale_section && false !== strpos( $html, '</main>' ) ) {
			// Callback return is literal: a replacement string would
			// eat $3 in "ab $3.50" as a backreference.
			$html = preg_replace_callback( '#</main>#i', function () use ( $locale_section ) { return $locale_section . '</main>'; }, $html, 1 );
		}
	}
	$html = str_replace( '</body>', $bottom . '</body>', $html );

	// Shell CSS mirrors theme main.css universal header / floating
	// bottom-nav values (these legacy documents load no theme assets).
	$head = '<script id="cpui-seo-theme-bootstrap">(function(){try{'
		. 'var t=window.localStorage.getItem("chilly-theme")||window.localStorage.getItem("chilly_theme_manual");'
		. 'var v=t==="dark"?"dark":"light";'
		. 'document.documentElement.setAttribute("data-theme",v);'
		. 'document.documentElement.setAttribute("data-chilly-theme",v);'
		. '}catch(e){document.documentElement.setAttribute("data-theme","light");'
		. 'document.documentElement.setAttribute("data-chilly-theme","light");}})();</script>'
		. '<style id="cpui-seo-shell">'
		// ALP-86 fix5: legacy documents load no theme assets, so the theme
		// global *{box-sizing:border-box} is absent and anchor controls
		// (Log in, cart) computed content-box (66px/40px vs universal
		// 44px/38px, header taller on /es/). Scope border-box to the
		// injected shell only; page content is untouched.
		. '.chilly-header,.chilly-header *,.chilly-bottom-nav,.chilly-bottom-nav *,#chilly-more-drawer,#chilly-more-drawer *,.chilly-picker-menu,.chilly-picker-menu *,.chilly-site-footer,.chilly-site-footer *{box-sizing:border-box}'
		. '.chilly-header,.chilly-bottom-nav,#chilly-more-drawer,.chilly-picker-menu{--chilly-red:#E30613;--chilly-red-dark:#B90510;--ink:#0B1526;--muted:#52637A;--surface:#FFFFFF;--surface-2:#EEF3F9;--border:#E8EDF4;--header-bg:rgba(251,252,254,.92);font-family:"Inter",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}'
		. 'html[data-theme="dark"] .chilly-header,html[data-theme="dark"] .chilly-bottom-nav,html[data-theme="dark"] #chilly-more-drawer,html[data-theme="dark"] .chilly-picker-menu{--ink:#F2F6FC;--muted:#B3C2D6;--surface:#0D213E;--surface-2:#102845;--border:#1C3557;--header-bg:rgba(7,20,38,.92)}'
		. '.chilly-header{display:block;position:sticky;top:0;z-index:200;background:var(--header-bg);-webkit-backdrop-filter:blur(14px);backdrop-filter:blur(14px);border-bottom:1px solid var(--border)}'
		. '.chilly-header__inner{display:flex;align-items:center;gap:clamp(8px,2vw,24px);width:min(100%,1240px);margin-inline:auto;padding:0 clamp(16px,4vw,32px);min-height:68px;box-sizing:border-box}'
		. '.chilly-logo{display:inline-flex;align-items:center;flex:0 0 auto;line-height:0;text-decoration:none}'
		. '.chilly-logo__img{display:block;width:auto;height:40px;max-height:40px;max-width:196px;aspect-ratio:871/196;object-fit:contain;flex:0 0 auto}'
		. '.chilly-nav{margin-inline:auto;min-width:0}'
		. '.chilly-nav__list{display:flex;gap:4px;list-style:none;margin:0;padding:0}'
		. '.chilly-nav__list a{display:inline-flex;align-items:center;min-height:44px;padding:8px 14px;border-radius:999px;color:var(--ink);font-weight:600;white-space:nowrap;text-decoration:none}'
		. '.chilly-nav__list a:hover{background:var(--surface-2)}'
		. '.chilly-header__actions{display:flex;align-items:center;gap:6px;margin-left:auto;flex:0 0 auto}'
		. '.chilly-header__actions select{display:none!important}'
		. '.chilly-pill{display:inline-flex;align-items:center;gap:6px;flex:0 0 auto;min-height:38px;padding:6px 10px;border:1px solid var(--border);border-radius:999px;background:var(--surface-2);color:var(--ink);font:600 .875rem/1 "Inter",system-ui,sans-serif;cursor:pointer;white-space:nowrap}'
		. '.chilly-pill:hover{border-color:var(--muted)}'
		. '.chilly-icon-btn{display:inline-flex;align-items:center;justify-content:center;flex:0 0 auto;width:38px;height:38px;padding:0;border:1px solid var(--border);border-radius:50%;background:var(--surface-2);color:var(--ink);cursor:pointer;position:relative;text-decoration:none}'
		. '.chilly-icon-btn:hover{background:var(--surface-2)}'
		. '.chilly-theme-toggle .chilly-icon-sun{display:none}'
		. 'html[data-theme="dark"] .chilly-theme-toggle .chilly-icon-sun{display:block}'
		. 'html[data-theme="dark"] .chilly-theme-toggle .chilly-icon-moon{display:none}'
		. '.chilly-lang-pill img{width:20px;height:15px;object-fit:cover;border-radius:3px;border:1px solid var(--border);flex:0 0 auto}'
		. '.chilly-cart-count{position:absolute;top:3px;right:3px;min-width:19px;height:19px;padding:0 5px;border-radius:999px;background:var(--chilly-red);color:#fff;font:700 .7rem/19px "Inter",system-ui,sans-serif;text-align:center}'
		. '.chilly-btn{display:inline-flex;align-items:center;justify-content:center;min-height:44px;padding:10px 18px;border-radius:999px;font-weight:700;text-decoration:none;white-space:nowrap}'
		. '.chilly-btn--primary{background:var(--chilly-red);color:#fff;border:1px solid var(--chilly-red)}'
		. '.chilly-btn--primary:hover{background:var(--chilly-red-dark)}'
		. '.chilly-login-btn{white-space:nowrap}'
		. '.chilly-picker-menu{position:fixed;z-index:9999;min-width:180px;max-width:200px;max-height:min(60vh,420px);overflow:auto;background:var(--surface);color:var(--ink);border:1px solid var(--border);border-radius:14px;padding:6px;box-shadow:0 18px 40px rgba(0,0,0,.18)}'
		. '.chilly-picker-menu__item{display:flex;width:100%;align-items:center;min-height:44px;padding:8px 12px;border:0;border-radius:10px;background:transparent;color:inherit;font:inherit;text-align:left;cursor:pointer;box-sizing:border-box}'
		. '.chilly-picker-menu__item:hover,.chilly-picker-menu__item:focus-visible{background:var(--surface-2);outline:none}'
		. '.chilly-picker-menu__item[aria-checked="true"]{background:var(--chilly-red);color:#fff;font-weight:700}'
		. '.chilly-site-footer{text-align:center;padding:24px 16px 8px}'
		. '.chilly-footer-legal{display:flex;gap:16px;justify-content:center;flex-wrap:wrap}'
		. '.chilly-footer-legal a{color:inherit}'
		. '.chilly-bottom-nav{display:none}'
		. '#chilly-more-drawer{position:fixed;left:12px;right:12px;bottom:calc(68px + 18px);z-index:230;max-height:60dvh;overflow-y:auto;border-radius:18px;border:1px solid var(--border);background:var(--surface);color:var(--ink);padding:8px 16px 16px;box-shadow:0 18px 40px rgba(0,0,0,.18)}'
		. '.chilly-more-drawer__list{list-style:none;margin:0;padding:0}'
		. '.chilly-more-drawer__list a{display:flex;align-items:center;min-height:52px;padding:10px 6px;color:var(--ink);font-weight:600;border-bottom:1px solid var(--border);text-decoration:none}'
		. '.chilly-more-drawer__list a:hover{color:var(--chilly-red)}'
		. '.chilly-more-drawer__list--secondary a{font-weight:500;color:var(--muted)}'
		. '@media(max-width:1024px){body{padding-bottom:calc(68px + 28px + env(safe-area-inset-bottom))}'
		. '.chilly-bottom-nav{position:fixed;left:12px;right:12px;bottom:calc(10px + env(safe-area-inset-bottom));z-index:210;display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:2px;padding:6px;border:1px solid var(--border);border-radius:22px;background:var(--header-bg);-webkit-backdrop-filter:blur(14px);backdrop-filter:blur(14px);box-shadow:0 18px 40px rgba(0,0,0,.18)}'
		. '.chilly-bottom-nav__item{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;min-height:52px;padding:6px 2px;border:0;border-radius:16px;background:transparent;color:var(--ink);font:600 .72rem/1.1 "Inter",system-ui,sans-serif;cursor:pointer;text-decoration:none;min-width:0}'
		. '.chilly-bottom-nav__item:hover,.chilly-bottom-nav__item[aria-expanded="true"]{background:var(--surface-2);text-decoration:none}'
		. '.chilly-bottom-nav__item.is-active{background:var(--chilly-red);color:#fff}'
		. '.chilly-bottom-nav__item.is-active:hover{background:var(--chilly-red-dark)}}'
		. '@media(max-width:860px){.chilly-nav{display:none}.chilly-header__inner{gap:6px;padding:8px 10px;min-height:60px}.chilly-logo__img{max-width:104px;height:32px;max-height:32px}.chilly-header__actions{gap:5px}.chilly-login-btn{padding:7px 10px;font-size:.84rem}}'
		. '@media(max-width:480px){.chilly-lang-pill span{display:none!important}.chilly-logo__img{height:32px!important;max-height:32px!important;max-width:150px!important}.chilly-header__actions{gap:5px!important}.chilly-currency-pill{padding:6px 9px;font-size:.82rem}.chilly-lang-pill{padding:6px 9px}.chilly-bottom-nav{left:8px;right:8px}}'
		. '@media(max-width:412px){.chilly-logo__img{height:32px!important}.chilly-login-btn{display:none!important}}'
		. 'html[data-theme="dark"] body{background:#0b1220!important;color:#e5e7eb}'
		. 'html[data-theme="dark"] main section,html[data-theme="dark"] main article{background:#111c30!important;color:#e5e7eb;border-color:#24344d!important}'
		. 'html[data-theme="dark"] main a{color:#93c5fd}html[data-theme="dark"] main p{color:#cbd5e1}'
		// Issue #198: dark guide headings/list text were near-invisible
		// (legacy dark ink on the dark shell background).
		. 'html[data-theme="dark"] main h1,html[data-theme="dark"] main h2,html[data-theme="dark"] main h3,html[data-theme="dark"] main h4{color:#F2F6FC}'
		. 'html[data-theme="dark"] main li,html[data-theme="dark"] main td,html[data-theme="dark"] main th{color:#cbd5e1}'
		// Issue #350: locale-home search + destination cards.
		. '.cpui-locale-home,.cpui-locale-home *{box-sizing:border-box}'
		. '.cpui-locale-home{max-width:900px;margin:0 auto;padding:8px 16px 32px;font-family:"Inter",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}'
		. '.chilly-locale-search{display:flex;gap:8px;flex-wrap:wrap;margin:16px 0 24px}'
		. '.chilly-locale-search input[type="search"]{flex:1 1 220px;min-height:44px;padding:10px 16px;border:1px solid #E8EDF4;border-radius:999px;font:inherit;min-width:0}'
		. '.cpui-locale-home .cpui-grid-dest{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:12px}'
		. '.cpui-locale-home .cpui-dest-card{border:1px solid #E8EDF4;border-radius:16px;background:#fff}'
		. '.cpui-locale-home .cpui-dest-link{display:flex;flex-direction:column;gap:4px;padding:16px;text-decoration:none;color:#0B1526;min-height:44px}'
		. '.cpui-locale-home .cpui-dest-initial{display:inline-flex;align-items:center;justify-content:center;width:36px;height:36px;border-radius:50%;background:#EEF3F9;font-weight:800}'
		. '.cpui-locale-home .cpui-dest-name{font-weight:700}'
		. '.cpui-locale-home .cpui-dest-meta{color:#52637A;font-size:.9rem}'
		. 'html[data-theme="dark"] .cpui-locale-home .cpui-dest-card{background:#111c30;border-color:#24344d}'
		. 'html[data-theme="dark"] .cpui-locale-home .cpui-dest-link{color:#F2F6FC}'
		. 'html[data-theme="dark"] .cpui-locale-home .cpui-dest-meta{color:#B3C2D6}'
		. 'html[data-theme="dark"] .chilly-locale-search input[type="search"]{background:#111c30;color:#F2F6FC;border-color:#24344d}'
		. '</style>';
	// Issue #198: legacy documents never fire wp_head, so the ALP-89
	// og:image never emits. Inject the theme logo only when absent;
	// an existing og:image is left untouched (never duplicate).
	if ( false === strpos( $html, 'property="og:image"' ) ) {
		$head .= '<meta property="og:image" content="' . esc_url( $logo ) . '">';
	}
	$html = preg_replace( '#</head>#i', $head . '</head>', $html, 1 );

	return $html;
}

/**
 * ALP-84: explicit top rewrite rules for the landing pages. They are
 * published (REST + ?pagename= 200) but pretty permalinks still 404
 * after a version-gated flush, so do not rely on verbose page rules.
 */
add_action( 'init', 'cpui_guard_landing_rewrite_rules', 5 );
function cpui_guard_landing_rewrite_rules() {
	$slugs = array(
		'esim-for-5g', 'esim-for-whatsapp', 'esim-for-business',
		'esim-for-hajj-umrah', 'esim-for-hotspot', 'esim-for-remote-work',
		'europe-esim', 'asia-esim', 'africa-esim',
	);
	foreach ( $slugs as $slug ) {
		add_rewrite_rule( '^' . $slug . '/?$', 'index.php?pagename=' . $slug, 'top' );
	}
}

/* ------------------------------------------------------------------ */
/* #201 coupon entry: cart block + custom-checkout Store API form     */
/* ------------------------------------------------------------------ */

/**
 * Affiliate coupons must be redeemable (defect-hunter #201, QA FAIL
 * 7861722844 on PR #321). Cart: native coupon-form block inside the
 * cart totals template. Checkout: the legacy custom checkout
 * (#chilly-pay-wrap) replaces the WooCommerce checkout block, so the
 * native order-summary coupon form can never render there; this guard
 * renders an equivalent entry form in the custom checkout (and as a
 * cart fallback only if the native block is absent) that applies the
 * code through the native WooCommerce Store API
 * cart/apply-coupon route. Validation stays server-side native:
 * a valid code applies to the session cart, an invalid code returns
 * WooCommerce's clear error, shown via textContent. The Store API
 * nonce is read from the cart response header, as the block checkout
 * does. Stands down when a native coupon block/toggle container exists
 * (cart/native checkout; custom checkout always builds, inserted before
 * the payment card/gate), respects the admin coupons kill-switch, never
 * places an order or takes payment; dry-run untouched.
 * Rollback: remove this section and the cart template coupon block.
 */
add_filter( 'woocommerce_coupons_enabled', 'cpui_guard_coupons_enabled' );
function cpui_guard_coupons_enabled( $enabled ) {
	// Retry 2/3 (pentest 7863155833): respect an explicit admin disable
	// (WooCommerce > Settings > General > Enable coupons). Only an
	// unset/default-on option keeps coupons enabled; never force true
	// over the kill-switch.
	if ( 'no' === get_option( 'woocommerce_enable_coupons', 'yes' ) ) {
		return false;
	}
	return $enabled;
}

add_action( 'wp_footer', 'cpui_guard_coupon_entry_ui', 9999 );
function cpui_guard_coupon_entry_ui() {
	if ( is_admin() ) {
		return;
	}
	$is_checkout = function_exists( 'is_checkout' ) && is_checkout();
	$is_cart     = function_exists( 'is_cart' ) && is_cart();
	if ( ! $is_checkout && ! $is_cart ) {
		$path        = isset( $_SERVER['REQUEST_URI'] )
			? trim( (string) parse_url( sanitize_text_field( wp_unslash( $_SERVER['REQUEST_URI'] ) ), PHP_URL_PATH ), '/' )
			: '';
		$is_checkout = ( 'checkout' === $path );
		$is_cart     = ( 'cart' === $path );
	}
	if ( ! $is_checkout && ! $is_cart ) {
		return;
	}
	if ( ( function_exists( 'is_checkout_pay_page' ) && is_checkout_pay_page() )
		|| ( function_exists( 'is_order_received_page' ) && is_order_received_page() ) ) {
		return;
	}
	if ( function_exists( 'woocommerce_coupons_enabled' ) && ! woocommerce_coupons_enabled() ) {
		return;
	}
	$cart_api  = rest_url( 'wc/store/v1/cart' );
	$apply_api = rest_url( 'wc/store/v1/cart/apply-coupon' );
	?>
	<style id="cpui-201-coupon-css">
	#cpui-coupon-form{box-sizing:border-box;max-width:640px;margin:16px auto;padding:16px;border:1px solid var(--border,#e5e7eb);border-radius:16px;background:var(--surface,#fff);color:var(--ink,#111827);text-align:left}
	#cpui-coupon-form label{display:block;margin:0 0 8px;font-weight:700}
	#cpui-coupon-form .cpui-coupon-row{display:flex;flex-wrap:wrap;gap:10px}
	#cpui-coupon-code{flex:1 1 200px;min-height:44px;padding:10px 14px;border:1px solid var(--border,#e5e7eb);border-radius:999px;background:var(--surface-2,#f3f4f6);color:var(--ink,#111827);box-sizing:border-box}
	#cpui-coupon-form button{min-height:44px;padding:10px 18px;border-radius:999px;border:1px solid var(--border,#e5e7eb);background:var(--surface-2,#f3f4f6);color:var(--ink,#111827);font-weight:700;cursor:pointer}
	#cpui-coupon-form button[disabled]{opacity:.6;cursor:wait}
	#cpui-coupon-status{margin:10px 0 0;line-height:1.5}
	#cpui-coupon-status:empty{display:none}
	</style>
	<script id="cpui-201-coupon-js">
	(function(){
		if (/order-pay|order-received/.test(window.location.pathname)) return;
		var cartApi=<?php echo wp_json_encode( $cart_api ); ?>;
		var applyApi=<?php echo wp_json_encode( $apply_api ); ?>;
		function nativeCoupon(){
			// Retry 2/3 (defect 7863168779, ui-ux 7863186576): the native
			// coupon block first renders an "Add coupons" toggle with no
			// visible input, so visibility-gated detection appended a
			// second entry on cart. Match the native block/toggle
			// container itself, regardless of input visibility.
			return document.querySelector(
				'.wp-block-woocommerce-cart-order-summary-coupon-form-block,'+
				'.wp-block-woocommerce-checkout-order-summary-coupon-form-block,'+
				'.wc-block-components-totals-coupon,'+
				'input[name="coupon_code"],#coupon_code');
		}
		var customCheckout=!!document.getElementById('chilly-pay-wrap');
		function build(){
			customCheckout=customCheckout||!!document.getElementById('chilly-pay-wrap');
			if(document.getElementById('cpui-coupon-form')) return true;
			// Custom checkout replaces/hides the native checkout block, so
			// a native container elsewhere in the DOM is not usable there;
			// on cart / native checkout it is the one coupon entry.
			if(!customCheckout&&nativeCoupon()) return true;
			var wrap=document.getElementById('chilly-pay-wrap')||
				document.querySelector('.wp-block-woocommerce-cart-totals-block')||
				document.querySelector('main');
			if(!wrap) return false;
			var form=document.createElement('form');
			form.id='cpui-coupon-form';
			var label=document.createElement('label');
			label.htmlFor='cpui-coupon-code';
			label.textContent='Have a coupon code?';
			var row=document.createElement('div'); row.className='cpui-coupon-row';
			var input=document.createElement('input');
			input.id='cpui-coupon-code'; input.name='cpui_coupon_code';
			input.type='text'; input.maxLength=64; input.required=false; // #201: coupon is optional (7868629544)
			input.autocomplete='off'; input.placeholder='Coupon code';
			var btn=document.createElement('button');
			btn.type='submit'; btn.textContent='Apply coupon';
			var status=document.createElement('p');
			status.id='cpui-coupon-status';
			status.setAttribute('role','status');
			status.setAttribute('aria-live','polite');
			row.appendChild(input); row.appendChild(btn);
			form.appendChild(label); form.appendChild(row); form.appendChild(status);
			// Retry 2/3 (ui-ux 7863186576): discount entry must precede the
			// payment card (plan/subtotal/total) and payment gate, not sit
			// below the total as the wrap's last child.
			var anchor=wrap.querySelector('.chilly-pay-card,#cpui-checkout-gate');
			if(anchor&&anchor.parentNode===wrap){ wrap.insertBefore(form,anchor); }
			else if(anchor){ anchor.parentNode.insertBefore(form,anchor); }
			else{ wrap.appendChild(form); }
			try{
				var saved=window.sessionStorage.getItem('cpuiCouponApplied');
				if(saved){ status.textContent='Coupon applied: '+saved;
					window.sessionStorage.removeItem('cpuiCouponApplied'); }
			}catch(e){}
			form.addEventListener('submit',function(ev){
				ev.preventDefault();
				var code=input.value.trim();
				if(!code){ status.textContent='Enter a coupon code first.'; return; }
				btn.disabled=true;
				status.textContent='Applying coupon...';
				fetch(cartApi,{credentials:'same-origin'})
				.then(function(r){
					var nonce=r.headers.get('Nonce')||r.headers.get('nonce')||'';
					return fetch(applyApi,{
						method:'POST', credentials:'same-origin',
						headers:{'Content-Type':'application/json',
							'X-WC-Store-API-Nonce':nonce,'Nonce':nonce},
						body:JSON.stringify({code:code})
					});
				})
				.then(function(r){
					return r.json().catch(function(){return {};})
						.then(function(data){ return {ok:r.ok,data:data}; });
				})
				.then(function(res){
					btn.disabled=false;
					if(res.ok&&res.data&&Array.isArray(res.data.coupons)&&
						res.data.coupons.length){
						var applied=res.data.coupons.map(function(c){return c.code;})
							.join(', ');
						status.textContent='Coupon applied: '+applied;
						try{window.sessionStorage.setItem(
							'cpuiCouponApplied',applied);}catch(e){}
						window.setTimeout(function(){window.location.reload();},900);
					}else{
						var msg=(res.data&&res.data.message)||
							'That coupon code could not be applied.';
						status.textContent=String(msg).replace(/<[^>]*>/g,'')
							.replace(/&quot;/g,'"').replace(/&#0?39;/g,"'")
							.replace(/&lt;/g,'<').replace(/&gt;/g,'>')
							.replace(/&amp;/g,'&');
					}
				})
				.catch(function(){
					btn.disabled=false;
					status.textContent='Coupon could not be applied right now. Please try again.';
				});
			});
			return true;
		}
		if(customCheckout){ build(); return; }
		var tries=0;
		var timer=setInterval(function(){
			if(document.getElementById('chilly-pay-wrap')){ clearInterval(timer); build(); return; }
			if(nativeCoupon()){ clearInterval(timer); return; }
			if(++tries>=20){ clearInterval(timer); build(); }
		},250);
	})();
	</script>
	<?php
}

/* ------------------------------------------------------------------ */
/* Issue #218: security headers on wp-login.php                        */
/* ------------------------------------------------------------------ */

/**
 * Emit the staging security header set on the login screen itself.
 *
 * send_headers never fires on wp-login.php and the frontend CSP
 * tightening stands down in admin context, so the login screen
 * depended solely on host/edge configuration (fp:230a607457c3).
 * Values mirror the host set exactly, including captcha/translate
 * CSP allowances, so an identical host header intersecting this one
 * changes nothing. A header PHP already sent is never duplicated.
 * Note: the LiteSpeed reCAPTCHA bot-verification interstitial that
 * intercepts browser user agents before WordPress is hosting-level
 * and cannot be fixed here; see issue #218.
 */
add_action( 'login_init', 'cpui_guard_login_security_headers', 1 );
function cpui_guard_login_security_headers() {
	if ( headers_sent() ) {
		return;
	}
	$sent = array();
	foreach ( headers_list() as $line ) {
		$sent[ strtolower( trim( strtok( $line, ':' ) ) ) ] = true;
	}
	$headers = array(
		'Content-Security-Policy' => "default-src 'self'; script-src 'self' 'unsafe-inline' https://challenges.cloudflare.com https://hcaptcha.com https://*.hcaptcha.com https://www.google.com https://www.gstatic.com https://translate.googleapis.com https://translate.google.com https://static.cloudflareinsights.com; worker-src 'self' blob:; style-src 'self' 'unsafe-inline' https://hcaptcha.com https://*.hcaptcha.com https://fonts.googleapis.com https://www.gstatic.com; img-src 'self' data: https:; font-src 'self' data: https:; connect-src 'self' https:; frame-src 'self' https:; frame-ancestors 'self'; base-uri 'self'; form-action 'self' https:; object-src 'none'",
		'X-Content-Type-Options'  => 'nosniff',
		'Referrer-Policy'         => 'strict-origin-when-cross-origin',
		'Permissions-Policy'      => 'camera=(), microphone=(), geolocation=(), payment=(self), usb=(), interest-cohort=()',
	);
	if ( is_ssl() ) {
		$headers = array_merge(
			array( 'Strict-Transport-Security' => 'max-age=31536000; includeSubDomains' ),
			$headers
		);
	}
	foreach ( $headers as $name => $value ) {
		if ( ! isset( $sent[ strtolower( $name ) ] ) ) {
			header( $name . ': ' . $value );
		}
	}
}
