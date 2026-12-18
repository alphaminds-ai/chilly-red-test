<?php
/**
 * Chilly Premium — block theme bootstrap.
 *
 * Scope: presentation only. Catalogue, pricing, provisioning, currency,
 * dashboards and supplier logic live in WooCommerce + the Chilly Premium UI
 * companion plugin (exposed to templates as [chilly_premium_*] shortcodes).
 * Every companion touch-point here is guarded so the theme renders cleanly
 * with the companion inactive.
 *
 * @package Chilly_Premium
 */

defined( 'ABSPATH' ) || exit;

define( 'CHILLY_PREMIUM_VERSION', '1.0.0' );

/* ---------------------------------------------------------------- setup */

add_action( 'after_setup_theme', 'chilly_premium_setup' );
function chilly_premium_setup() {
	load_theme_textdomain( 'chilly-premium', get_template_directory() . '/languages' );

	add_theme_support( 'title-tag' );
	add_theme_support( 'post-thumbnails' );
	add_theme_support( 'html5', array( 'search-form', 'comment-form', 'comment-list', 'gallery', 'caption', 'style', 'script', 'navigation-widgets' ) );
	add_theme_support( 'custom-logo', array( 'height' => 44, 'width' => 196, 'flex-height' => true, 'flex-width' => true ) );
	add_theme_support( 'wp-block-styles' );
	add_theme_support( 'responsive-embeds' );
	add_theme_support( 'align-wide' );
	add_theme_support( 'editor-styles' );
	add_editor_style( 'assets/css/main.css' );

	// WooCommerce (block checkout/cart templates ship in /templates).
	add_theme_support( 'woocommerce', array(
		'thumbnail_image_width' => 600,
		'single_image_width'    => 900,
		'product_grid'          => array(
			'default_rows'    => 4,
			'min_rows'        => 1,
			'default_columns' => 4,
			'min_columns'     => 2,
			'max_columns'     => 4,
		),
	) );
	add_theme_support( 'wc-product-gallery-zoom' );
	add_theme_support( 'wc-product-gallery-lightbox' );
	add_theme_support( 'wc-product-gallery-slider' );

	register_nav_menus( array(
		'primary' => __( 'Primary (header)', 'chilly-premium' ),
		'footer'  => __( 'Footer', 'chilly-premium' ),
		'mobile'  => __( 'Mobile drawer', 'chilly-premium' ),
	) );

	register_block_pattern_category( 'chilly-premium', array(
		'label' => __( 'Chilly Premium', 'chilly-premium' ),
	) );
}

/* ------------------------------------------------- dark mode (pre-paint) */

/**
 * Light is the default. A stored preference is applied before first paint
 * to avoid a flash; main.js owns the toggle + persistence afterwards.
 */
add_action( 'wp_head', 'chilly_premium_theme_bootstrap', 0 );
function chilly_premium_theme_bootstrap() {
	?>
	<script id="chilly-premium-theme-bootstrap">
	(function(){try{var t=window.localStorage.getItem('chilly-theme')||window.localStorage.getItem('chilly_theme_manual');
	var v=t==='dark'?'dark':'light';document.documentElement.setAttribute('data-theme',v);document.documentElement.setAttribute('data-chilly-theme',v);try{window.localStorage.setItem('chilly_theme_manual',v);}catch(e){}}
	catch(e){document.documentElement.setAttribute('data-theme','light');document.documentElement.setAttribute('data-chilly-theme','light');}})();
	</script>
	<meta name="theme-color" content="#FBFCFE" media="(prefers-color-scheme: light)">
	<meta name="theme-color" content="#071426" media="(prefers-color-scheme: dark)">
	<?php
}

/* ---------------------------------------------------------------- assets */

add_action( 'wp_enqueue_scripts', 'chilly_premium_assets' );
function chilly_premium_assets() {
	$dir = get_template_directory();
	$uri = get_template_directory_uri();
	$ver = static function ( $rel ) use ( $dir ) {
		$path = $dir . '/' . $rel;
		return file_exists( $path ) ? (string) filemtime( $path ) : CHILLY_PREMIUM_VERSION;
	};

	wp_enqueue_style( 'chilly-premium-main', $uri . '/assets/css/main.css', array(), $ver( 'assets/css/main.css' ) );
	wp_enqueue_script( 'chilly-premium-main', $uri . '/assets/js/main.js', array(), $ver( 'assets/js/main.js' ), array(
		'in_footer' => true,
		'strategy'  => 'defer',
	) );
	wp_localize_script( 'chilly-premium-main', 'ChillyPremium', array(
		'themeUri' => $uri,
		'flagsUri' => $uri . '/assets/flags',
		'homeUrl'  => home_url( '/' ),
		'i18n'     => array(
			'noResults'   => __( 'No destinations match your search.', 'chilly-premium' ),
			'switchDark'  => __( 'Switch to dark mode', 'chilly-premium' ),
			'switchLight' => __( 'Switch to light mode', 'chilly-premium' ),
		),
	) );
	/* ALP-103: visible add-to-cart confirmation. Server POST notice renders
	   via the native store-notices block in single-product.html; this covers
	   the AJAX path (added_to_cart, badge via cart fragments) and stops
	   repeat clicks silently stacking quantity. No checkout/order submit. */
	wp_add_inline_script( 'chilly-premium-main', '(function(){'
		. 'var cartUrl=' . wp_json_encode( chilly_premium_cart_url() ) . ';'
		. 'var addedText=' . wp_json_encode( __( 'Added to cart.', 'chilly-premium' ) ) . ';'
		. 'var viewText=' . wp_json_encode( __( 'View cart', 'chilly-premium' ) ) . ';'
		. 'var addingText=' . wp_json_encode( __( 'Adding…', 'chilly-premium' ) ) . ';'
		. 'function confirmAdded(anchor){var live=document.querySelector(".chilly-added-live");'
		. 'if(!live){live=document.createElement("p");live.className="chilly-added-live";'
		. 'live.setAttribute("role","status");live.setAttribute("aria-live","polite");'
		. 'var host=(anchor&&anchor.closest&&anchor.closest("form.cart"))||document.querySelector("form.cart");'
		. 'if(host&&host.parentNode){host.parentNode.insertBefore(live,host.nextSibling);}'
		. 'else{var main=document.querySelector("main");if(main){main.insertBefore(live,main.firstChild);}}}'
		. 'live.textContent="";var span=document.createElement("span");span.textContent=addedText+" ";'
		. 'var link=document.createElement("a");link.href=cartUrl;link.textContent=viewText;'
		. 'live.appendChild(span);live.appendChild(link);live.hidden=false;}'
		. 'document.addEventListener("submit",function(e){var form=e.target;'
		. 'if(!form.classList||!form.classList.contains("cart")){return;}'
		. 'if(form.dataset.chillyAdding){e.preventDefault();return;}'
		. 'form.dataset.chillyAdding="1";'
		. 'var btn=form.querySelector(".single_add_to_cart_button");'
		. 'if(btn){btn.setAttribute("aria-disabled","true");btn.classList.add("chilly-adding");'
		. 'if(!btn.dataset.chillyLabel){btn.dataset.chillyLabel=btn.textContent;}'
		. 'btn.textContent=addingText;'
		. 'setTimeout(function(){btn.disabled=true;},0);}},true);'
		. 'if(window.jQuery){window.jQuery(document.body).on("added_to_cart",function(e,fragments,hash,button){'
		. 'confirmAdded(button&&button[0]?button[0]:null);});}'
		. 'document.addEventListener("DOMContentLoaded",function(){'
		. 'var notice=document.querySelector(".woocommerce-message,.wc-block-components-notice-banner.is-success");'
		. 'if(notice){notice.scrollIntoView({block:"nearest"});}});'
		. '})();' );
}

/* ------------------------------------------------------------ body class */

add_filter( 'body_class', 'chilly_premium_body_class' );
function chilly_premium_body_class( $classes ) {
	$classes[] = 'chilly-premium';
	if ( function_exists( 'is_woocommerce' ) && is_woocommerce() ) {
		$classes[] = 'chilly-woocommerce';
	}
	if ( is_front_page() ) {
		$classes[] = 'chilly-home';
	}
	if ( is_user_logged_in() ) {
		$classes[] = 'chilly-logged-in';
	}
	// Companion may append dashboard/role classes via this filter.
	return apply_filters( 'chilly_premium_body_classes', $classes );
}

/* ------------------------------------------------- admin colour scheme */

/**
 * Placeholder hook: the companion plugin owns the branded wp-admin colour
 * scheme (design tokens --admin-*). The theme only invites it to register;
 * nothing is registered here, so admin is untouched without the companion.
 */
add_action( 'admin_init', 'chilly_premium_admin_color_scheme' );
function chilly_premium_admin_color_scheme() {
	if ( function_exists( 'chilly_premium_register_admin_color_scheme' ) ) {
		chilly_premium_register_admin_color_scheme();
	}
	do_action( 'chilly_premium_admin_color_scheme' );
}

/* ------------------------------------------- companion shortcode fallbacks */

/**
 * Templates call [chilly_premium_*] shortcodes owned by the companion.
 * If the companion is inactive (or has not registered one yet), register a
 * quiet fallback late on init so visitors never see raw shortcode text and
 * the surrounding WooCommerce blocks still carry the page.
 */
add_action( 'init', 'chilly_premium_shortcode_fallbacks', 1000 );
function chilly_premium_shortcode_fallbacks() {
	$fallbacks = array(
		'chilly_premium_hero_search'      => 'chilly_premium_fallback_search',
		'chilly_premium_destinations'     => 'chilly_premium_fallback_destinations',
		'chilly_premium_featured_plans'   => '__return_empty_string',
		'chilly_premium_destination_plans' => '__return_empty_string',
		'chilly_premium_product_purchase' => '__return_empty_string',
		'chilly_premium_trust_badges'     => '__return_empty_string',
		'chilly_premium_my_esims'         => '__return_empty_string',
		'chilly_premium_support_faq'      => '__return_empty_string',
		'chilly_premium_guides'           => '__return_empty_string',
		'chilly_premium_currency'         => 'chilly_premium_fallback_currency',
		'chilly_premium_chatbot'          => '__return_empty_string',
	);
	foreach ( $fallbacks as $tag => $callback ) {
		if ( ! shortcode_exists( $tag ) ) {
			add_shortcode( $tag, $callback );
		}
	}
}

/** Fallback destination search: plain WooCommerce product search. */
function chilly_premium_fallback_search() {
	$action = function_exists( 'wc_get_page_permalink' ) ? wc_get_page_permalink( 'shop' ) : home_url( '/' );
	ob_start();
	?>
	<form class="chilly-search" role="search" method="get" action="<?php echo esc_url( $action ); ?>">
		<label class="screen-reader-text" for="chilly-hero-search"><?php esc_html_e( 'Search destinations', 'chilly-premium' ); ?></label>
		<input id="chilly-hero-search" type="search" name="s" placeholder="<?php esc_attr_e( 'Where are you travelling?', 'chilly-premium' ); ?>" autocomplete="off">
		<input type="hidden" name="post_type" value="product">
		<button type="submit" class="chilly-btn chilly-btn--primary"><?php esc_html_e( 'Search eSIMs', 'chilly-premium' ); ?></button>
	</form>
	<?php
	return ob_get_clean();
}

/** Fallback destinations: live product categories, nothing hardcoded. */
function chilly_premium_fallback_destinations( $atts ) {
	if ( ! taxonomy_exists( 'product_cat' ) ) {
		return '';
	}
	$atts  = shortcode_atts( array( 'limit' => 24 ), $atts, 'chilly_premium_destinations' );
	$terms = get_terms( array(
		'taxonomy'   => 'product_cat',
		'hide_empty' => true,
		'number'     => max( 1, (int) $atts['limit'] ),
		'orderby'    => 'count',
		'order'      => 'DESC',
	) );
	if ( is_wp_error( $terms ) || ! $terms ) {
		return '';
	}
	ob_start();
	?>
	<div class="chilly-dest-grid" data-chilly-filter-grid>
		<?php foreach ( $terms as $term ) : ?>
			<a class="chilly-dest-card" data-chilly-filter-item data-search="<?php echo esc_attr( strtolower( $term->name ) ); ?>" href="<?php echo esc_url( get_term_link( $term ) ); ?>">
				<span class="chilly-dest-card__name"><?php echo esc_html( $term->name ); ?></span>
				<span class="chilly-dest-card__meta"><?php echo esc_html( sprintf( _n( '%s plan', '%s plans', $term->count, 'chilly-premium' ), number_format_i18n( $term->count ) ) ); ?></span>
			</a>
		<?php endforeach; ?>
	</div>
	<p class="chilly-empty" data-chilly-empty hidden><?php esc_html_e( 'No destinations match your search.', 'chilly-premium' ); ?></p>
	<?php
	return ob_get_clean();
}

/* ------------------------------------------------- currency (ALP-67) */

/** Allowlisted currency codes (picker fallback list; server is authority). */
function chilly_premium_currency_codes() {
	return array( 'USD', 'AED', 'EUR', 'GBP', 'INR', 'SAR', 'PKR', 'PHP', 'THB', 'JPY', 'KRW', 'SGD', 'HKD', 'CNY', 'TWD', 'MYR', 'IDR', 'VND' );
}
function chilly_premium_valid_currency( $code ) {
	return is_string( $code ) && in_array( $code, chilly_premium_currency_codes(), true );
}

/**
 * Invalid currency params must not propagate into add-to-cart hrefs
 * (QA 2026-12-18: ?chilly_cur_set=ZZQ9 reflected in href query strings).
 * Strip invalid chilly_currency/chilly_cur_set via redirect before render.
 */
add_action( 'template_redirect', 'chilly_premium_sanitise_currency_params', 0 );
function chilly_premium_sanitise_currency_params() {
	if ( is_admin() || ! isset( $_SERVER['REQUEST_URI'] ) ) { // phpcs:ignore WordPress.Security.ValidatedSanitizedInput
		return;
	}
	$bad = false;
	foreach ( array( 'chilly_currency', 'chilly_cur_set' ) as $key ) {
		if ( isset( $_GET[ $key ] ) && ! chilly_premium_valid_currency( sanitize_text_field( wp_unslash( $_GET[ $key ] ) ) ) ) { // phpcs:ignore WordPress.Security.NonceVerification.Recommended
			$bad = true;
		}
	}
	if ( ! $bad ) {
		return;
	}
	$url = remove_query_arg( array( 'chilly_currency', 'chilly_cur_set' ) );
	wp_safe_redirect( $url ? $url : home_url( '/' ), 302 );
	exit;
}

/**
 * Drop any server-rendered legacy currency select (duplicate control);
 * the JS guard removes the JS-injected one. Picker is the one control.
 */
add_action( 'template_redirect', 'chilly_premium_strip_legacy_currency_select', 1 );
function chilly_premium_strip_legacy_currency_select() {
	if ( is_admin() ) {
		return;
	}
	ob_start(
		static function ( $html ) {
			return preg_replace( '#<select[^>]*class="[^"]*chilly-currency-select[^"]*"[^>]*>.*?</select>#is', '', $html );
		}
	);
}

function chilly_premium_fallback_currency() {
	$code = function_exists( 'get_woocommerce_currency' ) ? get_woocommerce_currency() : 'USD';
	return '<span class="chilly-currency-code">' . esc_html( $code ) . '</span>';
}

/* ------------------------------------------------------------ cart badge */

add_filter( 'woocommerce_add_to_cart_fragments', 'chilly_premium_cart_fragment' );
function chilly_premium_cart_fragment( $fragments ) {
	if ( ! function_exists( 'WC' ) || ! WC()->cart ) {
		return $fragments;
	}
	$count = WC()->cart->get_cart_contents_count();
	$fragments['.chilly-cart-count'] = '<span class="chilly-cart-count"' . ( $count ? '' : ' hidden' ) . '>' . esc_html( $count ) . '</span>';
	return $fragments;
}

/** Cart URL/count helpers used by the header pattern (Woo optional). */
function chilly_premium_cart_url() {
	return function_exists( 'wc_get_cart_url' ) ? wc_get_cart_url() : home_url( '/cart/' );
}
function chilly_premium_cart_count() {
	return ( function_exists( 'WC' ) && WC()->cart ) ? WC()->cart->get_cart_contents_count() : 0;
}
function chilly_premium_account_url() {
	return function_exists( 'wc_get_page_permalink' ) ? wc_get_page_permalink( 'myaccount' ) : home_url( '/my-account/' );
}

/* ------------------------------------------------- local avatars only */
/* Sohail approved: Gravatar disabled, local initials SVG, no external avatar host. */
add_filter( 'pre_option_show_avatars', '__return_zero' );
add_filter( 'get_avatar', 'chilly_premium_local_avatar', 10, 5 );
add_filter( 'get_avatar_url', 'chilly_premium_local_avatar_url', 10, 3 );
function chilly_premium_avatar_initials( $id_or_email ) {
	$name = 'C';
	if ( is_object( $id_or_email ) && isset( $id_or_email->comment_author ) ) {
		$name = $id_or_email->comment_author;
	} elseif ( is_numeric( $id_or_email ) ) {
		$user = get_userdata( (int) $id_or_email );
		$name = $user ? $user->display_name : 'C';
	} elseif ( is_string( $id_or_email ) && is_email( $id_or_email ) ) {
		$user = get_user_by( 'email', $id_or_email );
		$name = $user ? $user->display_name : strstr( $id_or_email, '@', true );
	} elseif ( is_string( $id_or_email ) && '' !== $id_or_email ) {
		$name = $id_or_email;
	}
	$parts = preg_split( '/\s+/', trim( (string) $name ) );
	$initials = '';
	foreach ( array_slice( $parts, 0, 2 ) as $part ) {
		if ( '' !== $part ) { $initials .= mb_strtoupper( mb_substr( $part, 0, 1 ) ); }
	}
	return $initials ? $initials : 'C';
}
function chilly_premium_local_avatar_url( $url, $id_or_email, $args ) {
	$initials = chilly_premium_avatar_initials( $id_or_email );
	$svg = '<svg xmlns="http://www.w3.org/2000/svg" width="96" height="96" viewBox="0 0 96 96"><rect width="96" height="96" rx="48" fill="#0A1628"/><text x="48" y="60" font-family="Arial,sans-serif" font-size="36" font-weight="700" fill="#FFFFFF" text-anchor="middle">' . esc_html( $initials ) . '</text></svg>';
	return 'data:image/svg+xml;base64,' . base64_encode( $svg );
}
function chilly_premium_local_avatar( $avatar, $id_or_email, $size, $default, $alt ) {
	$url = chilly_premium_local_avatar_url( '', $id_or_email, array() );
	$size = absint( $size ) ? absint( $size ) : 96;
	return '<img alt="' . esc_attr( $alt ) . '" src="' . esc_url( $url ) . '" class="avatar avatar-' . $size . ' photo chilly-local-avatar" height="' . $size . '" width="' . $size . '" loading="lazy" decoding="async" />';
}


/* External-domain gate: no Gravatar, no eager Translate/fonts, no aborted preloads */
add_action( 'template_redirect', function () {
	if ( is_admin() ) return;
	ob_start( function ( $html ) {
		$html = preg_replace( '#<script[^>]+src=["\'][^"\']*translate\.google\.com[^"\']*["\'][^>]*></script>#i', '', $html );
		$html = preg_replace( '#<link[^>]+rel=["\']preload["\'][^>]+chilly-ui/chilly-hero[^>]*>#i', '', $html );
		$html = preg_replace( '#<link[^>]+href=["\']https://fonts\.(googleapis|gstatic)\.com[^"\']*["\'][^>]*>#i', '', $html );
		$html = preg_replace( '#https?://[^"\']*gravatar\.com[^"\']*#i', '', $html );
		// ALP-50 flag 404: legacy JS builds flag URLs at runtime as
		// BASE+"/flags/"+cc+".svg" with BASE=".../plugins/chilly-ui"
		// (escaped slashes), where no flags are bundled. Point that base
		// at the theme assets dir (assets/flags/<cc>.svg is bundled) so
		// the 404 request never fires; also rewrite any literal legacy
		// chilly-ui/flags/<cc>.svg URL already present in the HTML.
		$theme_uri = get_template_directory_uri();
		$html = preg_replace(
			'#var BASE\s*=\s*"[^"]*?chilly-ui"#',
			'var BASE="' . $theme_uri . '/assets"',
			$html
		);
		$html = preg_replace_callback(
			'#https?://[^"\']*?/chilly-ui/flags/([a-z]{2})\.svg#i',
			static function ( $m ) use ( $theme_uri ) {
				$code = strtolower( $m[1] );
				if ( file_exists( get_template_directory() . '/assets/flags/' . $code . '.svg' ) ) {
					return $theme_uri . '/assets/flags/' . $code . '.svg';
				}
				return $m[0];
			},
			$html
		);
		// Lane2 reopened ALP-67/69/71 + ALP-74 P1: legacy staging chrome
		// escapes CSS/JS (inline !important, duplicate nav, dead links in
		// home perm/regional navs). Neutralise server-side, pre-JS, so
		// first-load/cache variants are clean. Selects stay in DOM
		// (picker drives rates/handlers) but hidden + aria-hidden.
		$html = preg_replace( '#<nav\b[^>]*\bid=["\']chilly-bottom-nav["\'][^>]*>.*?</nav>#is', '', $html );
		// ALP-67/ALP-95: stripping the legacy nav above also removes
		// #chilly-more-btn, but the hosting-only legacy inline script
		// (not in this repo) still runs unguarded and throws a null
		// addEventListener pageerror on home/destinations. Null-guard
		// that exact script in the same pass; no-op when it is absent
		// or already guarded upstream.
		$html = str_replace(
			array(
				// Scoped to the More handler only (ALP-95): a blanket
				// b.addEventListener guard also rewrote destination
				// plan forEach handlers where s is undefined.
				"b.addEventListener('click',function(e){e.stopPropagation();var o=s.classList.toggle('open')",
				'function closeMore(){s.classList',
				'if(!s.contains(e.target))',
			),
			array(
				"if(b&&s)b.addEventListener('click',function(e){e.stopPropagation();var o=s.classList.toggle('open')",
				'function closeMore(){if(!s||!b)return;s.classList',
				'if(!s||!s.contains(e.target))',
			),
			$html
		);
		$html = preg_replace(
			'#<a\b[^>]*\bhref=["\'][^"\']*/(?:africa-esim|americas-esim|asia-esim|caribbean-esim|europe-esim|global-esim|middle-east-esim|north-america-esim|oceania-esim|south-america-esim|esim-for-hotspot|esim-for-remote-work|esim-for-5g|esim-for-whatsapp|esim-for-business|esim-for-hajj-umrah|destination/india|destination/japan/28-days|destination/united-kingdom/28-days)/["\'][^>]*>.*?</a>#is',
			'',
			$html
		);
		// Bounded replace: unbounded [^>]* callback over 454KB staging
		// HTML hit PCRE backtrack and silently left select visible.
		$html = str_replace(
			'style="display:inline-block!important" class="chilly-currency-select"',
			'style="display:none!important" aria-hidden="true" tabindex="-1" hidden class="chilly-currency-select"',
			$html
		);
		$html = preg_replace_callback(
			'#<select\b[^>]{0,200}\bclass=["\'][^"\']*(?:chilly-currency-select|chilly-language-select)[^"\']*["\'][^>]{0,300}>#i',
			static function ( $m ) {
				if ( false !== strpos( $m[0], 'display:none!important' ) ) {
					return $m[0];
				}
				$tag = preg_replace( '/\sstyle=["\'][^"\']*["\']/i', '', $m[0] );
				return preg_replace( '/>$/', ' style="display:none!important" aria-hidden="true" tabindex="-1" hidden>', $tag );
			},
			$html
		);
		return $html;
	} );
}, 0 );
add_filter( 'script_loader_tag', function ( $tag, $handle, $src ) {
	if ( false !== strpos( $src, 'translate.google.com' ) ) return '';
	return $tag;
}, 10, 3 );
