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
			// ALP-84: new pages 404'd on pretty permalinks (pagename=200)
			// until rewrites flushed and cached 404s purged below.
			flush_rewrite_rules( false );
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
	// ALP-99: Woo block cart swaps Estimated-total value for a textless
	// skeleton while Store API update-item is in flight (empty grey box).
	// Show a visible Updating label instead; never a stale price.
	$css .= 'html body.woocommerce-cart .wc-block-components-totals-footer-item .wc-block-components-skeleton__element{width:auto!important;min-width:92px;height:auto!important;min-height:1.2em!important;overflow:visible!important;background:transparent!important;animation:none!important;text-align:right;line-height:1.2}'
		. 'html body.woocommerce-cart .wc-block-components-totals-footer-item .wc-block-components-skeleton__element::after{content:"Updating…";position:static!important;transform:none!important;animation:none!important;background:none!important;width:auto!important;height:auto!important;white-space:nowrap;color:var(--muted,#6b7280);font-weight:600}';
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
			var terms=document.querySelectorAll('.cpui-checkout-terms,#chilly-checkout-legal');
			if(hasPaymentControl()){
				if(gate) gate.remove();
				terms.forEach(function(t){t.style.removeProperty('display');});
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
			terms.forEach(function(t){t.style.display='none';});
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
	);
	if ( isset( $map[ $path ] ) ) {
		wp_safe_redirect( $map[ $path ], 302 );
		exit;
	}
}
