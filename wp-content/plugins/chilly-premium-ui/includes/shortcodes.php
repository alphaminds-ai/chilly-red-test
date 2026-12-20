<?php
/**
 * Chilly Premium UI — front-end shortcodes (prefix chilly_premium_).
 *
 * Native WooCommerce data where it exists; clearly-labelled DEMO
 * data where it does not. No supplier calls, no orders, dry-run.
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/* ------------------------------------------------------------------ */
/* Home                                                                */
/* ------------------------------------------------------------------ */

/**
 * [chilly_premium_home destinations="8" plans="6"]
 * Hero (theme image if present, else plugin gradient placeholder),
 * destination search, popular destinations, trust strip, plan cards.
 */
function cpui_sc_home( $atts ) {
	$atts = shortcode_atts(
		array(
			'destinations' => 8,
			'plans'        => 6,
		),
		$atts,
		'chilly_premium_home'
	);

	$hero_desktop = cpui_theme_asset_url( 'assets/img/chilly-hero-desktop.webp' );
	$hero_mobile  = cpui_theme_asset_url( 'assets/img/chilly-hero-mobile.webp' );
	$categories   = cpui_destination_categories( 0 );
	$popular      = array_slice( $categories, 0, max( 1, (int) $atts['destinations'] ) );
	$from_prices  = cpui_category_from_prices();
	$plans        = cpui_products( '', max( 1, (int) $atts['plans'] ) );

	ob_start();
	?>
	<div class="cpui cpui-home">
		<section class="cpui-hero<?php echo '' === $hero_desktop ? ' cpui-hero-gradient' : ''; ?>">
			<?php if ( '' !== $hero_desktop ) : ?>
				<picture class="cpui-hero-media">
					<?php if ( '' !== $hero_mobile ) : ?>
						<source media="(max-width: 720px)" srcset="<?php echo esc_url( $hero_mobile ); ?>" />
					<?php endif; ?>
					<img src="<?php echo esc_url( $hero_desktop ); ?>" alt="" loading="eager" />
				</picture>
			<?php endif; ?>
			<div class="cpui-hero-inner">
				<p class="cpui-eyebrow"><?php esc_html_e( 'Travel eSIMs', 'chilly-premium-ui' ); ?>
					<span class="cpui-badge cpui-badge-dryrun"><?php esc_html_e( 'Preview · Dry-run', 'chilly-premium-ui' ); ?></span></p>
				<h1><?php esc_html_e( 'Stay connected wherever you land.', 'chilly-premium-ui' ); ?></h1>
				<p class="cpui-hero-sub"><?php esc_html_e( 'Pick a destination, choose a data plan, install by QR code. No physical SIM, no roaming bill shock.', 'chilly-premium-ui' ); ?></p>
				<form class="cpui-search" method="get" action="<?php echo esc_url( home_url( '/destinations/' ) ); ?>" role="search">
					<label class="cpui-sr-only" for="cpui-home-q"><?php esc_html_e( 'Search destinations', 'chilly-premium-ui' ); ?></label>
					<input id="cpui-home-q" type="search" name="cpui_q" list="cpui-dest-list"
						placeholder="<?php esc_attr_e( 'Where are you travelling?', 'chilly-premium-ui' ); ?>" autocomplete="off" />
					<datalist id="cpui-dest-list">
						<?php foreach ( $categories as $term ) : ?>
							<option value="<?php echo esc_attr( $term->name ); ?>"></option>
							<?php foreach ( array_filter( explode( ' ', cpui_destination_aliases( $term ) ) ) as $alias ) : ?>
								<option value="<?php echo esc_attr( strlen( $alias ) <= 3 ? strtoupper( $alias ) : ucfirst( $alias ) ); ?>" label="<?php echo esc_attr( $term->name ); ?>"></option>
							<?php endforeach; ?>
						<?php endforeach; ?>
					</datalist>
					<button class="cpui-btn cpui-btn-primary" type="submit"><?php esc_html_e( 'Search', 'chilly-premium-ui' ); ?></button>
				</form>
				<?php if ( $popular ) : ?>
					<div class="cpui-chips">
						<?php foreach ( array_slice( $popular, 0, 6 ) as $term ) : ?>
							<?php $link = get_term_link( $term ); ?>
							<?php if ( ! is_wp_error( $link ) ) : ?>
								<a class="cpui-chip" href="<?php echo esc_url( $link ); ?>"><?php echo esc_html( $term->name ); ?></a>
							<?php endif; ?>
						<?php endforeach; ?>
					</div>
				<?php endif; ?>
			</div>
		</section>

		<section class="cpui-trust" aria-label="<?php esc_attr_e( 'Why Chilly', 'chilly-premium-ui' ); ?>">
			<div class="cpui-trust-item"><strong><?php esc_html_e( 'QR install', 'chilly-premium-ui' ); ?></strong>
				<span><?php esc_html_e( 'Activate in minutes on eSIM-ready phones', 'chilly-premium-ui' ); ?></span></div>
			<div class="cpui-trust-item"><strong><?php esc_html_e( 'Upfront pricing', 'chilly-premium-ui' ); ?></strong>
				<span><?php esc_html_e( 'Plan price shown before checkout — no surprises', 'chilly-premium-ui' ); ?></span></div>
			<div class="cpui-trust-item"><strong><?php esc_html_e( 'Email support', 'chilly-premium-ui' ); ?></strong>
				<span><a href="mailto:<?php echo esc_attr( CPUI_SUPPORT_EMAIL ); ?>"><?php echo esc_html( CPUI_SUPPORT_EMAIL ); ?></a></span></div>
			<div class="cpui-trust-item"><strong><?php esc_html_e( 'Honest plan facts', 'chilly-premium-ui' ); ?></strong>
				<span><?php esc_html_e( 'Hotspot / local-IP shown only when verified', 'chilly-premium-ui' ); ?></span></div>
		</section>

		<?php if ( $popular ) : ?>
			<section class="cpui-section">
				<div class="cpui-section-head">
					<h2><?php esc_html_e( 'Popular destinations', 'chilly-premium-ui' ); ?></h2>
					<a href="<?php echo esc_url( home_url( '/destinations/' ) ); ?>"><?php esc_html_e( 'All destinations →', 'chilly-premium-ui' ); ?></a>
				</div>
				<div class="cpui-grid cpui-grid-dest">
					<?php foreach ( $popular as $term ) : ?>
						<?php echo cpui_destination_card( $term, $from_prices ); // phpcs:ignore WordPress.Security.EscapeOutput -- escaped in helper. ?>
					<?php endforeach; ?>
				</div>
			</section>
		<?php endif; ?>

		<?php if ( $plans ) : ?>
			<section class="cpui-section">
				<div class="cpui-section-head">
					<h2><?php esc_html_e( 'Featured plans', 'chilly-premium-ui' ); ?></h2>
					<a href="<?php echo esc_url( home_url( '/destinations/' ) ); ?>"><?php esc_html_e( 'Browse by destination →', 'chilly-premium-ui' ); ?></a>
				</div>
				<div class="cpui-grid cpui-grid-plans">
					<?php foreach ( $plans as $product ) : ?>
						<?php echo cpui_plan_card( $product ); // phpcs:ignore WordPress.Security.EscapeOutput -- escaped in helper. ?>
					<?php endforeach; ?>
				</div>
			</section>
		<?php elseif ( ! cpui_has_woo() ) : ?>
			<?php echo cpui_notice( __( 'WooCommerce is not active yet, so live destinations and plans cannot be shown.', 'chilly-premium-ui' ) ); // phpcs:ignore WordPress.Security.EscapeOutput ?>
		<?php endif; ?>
	</div>
	<?php
	return ob_get_clean();
}
add_shortcode( 'chilly_premium_home', 'cpui_sc_home' );

/** [chilly_premium_featured_plans limit="8"] — Popular plans, live published WooCommerce products only, image-free plan cards. */
function cpui_sc_featured_plans( $atts ) {
	$atts = shortcode_atts( array( 'limit' => 8 ), $atts, 'chilly_premium_featured_plans' );
	$plans = cpui_products( '', max( 1, min( 24, (int) $atts['limit'] ) ) );
	if ( ! $plans ) {
		return cpui_notice( __( 'No published plans yet. Check back soon.', 'chilly-premium-ui' ) );
	}
	ob_start();
	?>
	<div class="cpui cpui-featured-plans"><div class="cpui-grid cpui-grid-plans">
	<?php foreach ( $plans as $product ) : ?>
		<?php echo cpui_plan_card( $product ); // phpcs:ignore WordPress.Security.EscapeOutput -- escaped in helper. ?>
	<?php endforeach; ?>
	</div></div>
	<?php
	return ob_get_clean();
}
add_shortcode( 'chilly_premium_featured_plans', 'cpui_sc_featured_plans' );

/* ------------------------------------------------------------------ */
/* Destinations                                                        */
/* ------------------------------------------------------------------ */

/** [chilly_premium_destinations] — searchable/filterable category grid. */
function cpui_sc_destinations( $atts ) {
	$atts       = shortcode_atts( array( 'limit' => 0 ), $atts, 'chilly_premium_destinations' );
	$categories = cpui_destination_categories( (int) $atts['limit'] );
	// phpcs:ignore WordPress.Security.NonceVerification.Recommended -- read-only search term.
	$query = isset( $_GET['cpui_q'] ) ? sanitize_text_field( wp_unslash( $_GET['cpui_q'] ) ) : '';

	ob_start();
	?>
	<div class="cpui cpui-destinations">
		<div class="cpui-section-head"><h2><?php esc_html_e( 'All destinations', 'chilly-premium-ui' ); ?></h2>
			<span class="cpui-muted"><?php
			/* translators: %d: number of destinations */
			echo esc_html( sprintf( _n( '%d destination', '%d destinations', count( $categories ), 'chilly-premium-ui' ), count( $categories ) ) );
			?></span></div>
		<div class="cpui-filterbar">
			<label class="cpui-sr-only" for="cpui-dest-filter"><?php esc_html_e( 'Filter destinations', 'chilly-premium-ui' ); ?></label>
			<input id="cpui-dest-filter" type="search" data-cpui-filter="#cpui-dest-grid"
				value="<?php echo esc_attr( $query ); ?>"
				placeholder="<?php esc_attr_e( 'Search destinations…', 'chilly-premium-ui' ); ?>" autocomplete="off" />
		</div>
		<?php if ( $categories ) : ?>
			<div class="cpui-grid cpui-grid-dest" id="cpui-dest-grid">
				<?php $from_prices = cpui_category_from_prices(); ?>
				<?php foreach ( $categories as $term ) : ?>
					<?php echo cpui_destination_card( $term, $from_prices ); // phpcs:ignore WordPress.Security.EscapeOutput ?>
				<?php endforeach; ?>
			</div>
			<p class="cpui-muted cpui-filter-empty" hidden><?php esc_html_e( 'No destinations match your search.', 'chilly-premium-ui' ); ?></p>
		<?php else : ?>
			<?php echo cpui_notice( __( 'No destinations with published plans yet. Check back soon.', 'chilly-premium-ui' ) ); // phpcs:ignore WordPress.Security.EscapeOutput ?>
		<?php endif; ?>
	</div>
	<?php
	return ob_get_clean();
}
add_shortcode( 'chilly_premium_destinations', 'cpui_sc_destinations' );


/* ------------------------------------------------------------------ */
/* Device eSIM compatibility + carrier-lock check (issue #144)         */
/* ------------------------------------------------------------------ */

/**
 * Advisory, optional, local-only checker shown before payment.
 * No supplier/payment call, no form submission, nothing stored.
 * Result logic lives in cpui.js (cpuiDeviceCheck); unknown is stated
 * honestly and incompatible/unknown/locked shows an explicit warning
 * plus acknowledgement path instead of a silent dead-end.
 */
function cpui_device_check_html() {
	$GLOBALS['cpui_device_check_rendered'] = true;
	$uid = function_exists( 'wp_unique_id' ) ? wp_unique_id( 'cpui-device-' ) : 'cpui-device-' . wp_rand( 1000, 9999 );
	ob_start();
	?>
	<div class="cpui cpui-device-check" data-cpui-device-check>
		<h4><?php esc_html_e( 'Check your device before paying (optional)', 'chilly-premium-ui' ); ?></h4>
		<p class="cpui-muted"><?php esc_html_e( 'Search your phone model and tell us if it is carrier-unlocked. This check is advisory only — support varies by model and region of purchase, so it is not a guarantee. You can still check out without it.', 'chilly-premium-ui' ); ?></p>
		<label for="<?php echo esc_attr( $uid . 'model' ); ?>"><?php esc_html_e( 'Device model', 'chilly-premium-ui' ); ?></label>
		<input class="cpui-device-model" id="<?php echo esc_attr( $uid . 'model' ); ?>" type="search" list="<?php echo esc_attr( $uid . 'list' ); ?>" placeholder="<?php esc_attr_e( 'e.g. iPhone 15, Galaxy S24, Pixel 8', 'chilly-premium-ui' ); ?>" autocomplete="off">
		<datalist id="<?php echo esc_attr( $uid . 'list' ); ?>">
			<option value="iPhone 16"></option><option value="iPhone 15"></option><option value="iPhone 13"></option><option value="iPhone XR"></option><option value="iPhone 8"></option>
			<option value="Samsung Galaxy S24"></option><option value="Samsung Galaxy S23"></option><option value="Samsung Galaxy Z Flip 6"></option><option value="Samsung Galaxy S9"></option>
			<option value="Google Pixel 9"></option><option value="Google Pixel 8"></option><option value="Google Pixel 7"></option><option value="Google Pixel 2"></option>
		</datalist>
		<label for="<?php echo esc_attr( $uid . 'lock' ); ?>"><?php esc_html_e( 'Is your phone carrier-unlocked?', 'chilly-premium-ui' ); ?></label>
		<select class="cpui-device-lock" id="<?php echo esc_attr( $uid . 'lock' ); ?>">
			<option value="unsure"><?php esc_html_e( 'Not sure', 'chilly-premium-ui' ); ?></option>
			<option value="unlocked"><?php esc_html_e( 'Yes, carrier-unlocked', 'chilly-premium-ui' ); ?></option>
			<option value="locked"><?php esc_html_e( 'No, carrier-locked', 'chilly-premium-ui' ); ?></option>
		</select>
		<p class="cpui-device-result" role="status" aria-live="polite"></p>
		<label class="cpui-device-ack" hidden>
			<input type="checkbox" class="cpui-device-ack-box">
			<?php esc_html_e( 'I understand this device may not work with an eSIM (or may be carrier-locked) and I want to continue anyway. To check carrier lock: look for an “Add eSIM / Add mobile plan” option in Settings, or ask your carrier to unlock the phone first.', 'chilly-premium-ui' ); ?>
		</label>
		<p class="cpui-muted"><?php esc_html_e( 'Unsure? Ask us before buying:', 'chilly-premium-ui' ); ?>
			<a href="mailto:<?php echo esc_attr( CPUI_SUPPORT_EMAIL ); ?>"><?php echo esc_html( CPUI_SUPPORT_EMAIL ); ?></a></p>
	</div>
	<?php
	return ob_get_clean();
}

/**
 * Template wiring (issue #144 post-merge staging blocker): the checker
 * previously rendered only inside [chilly_premium_destination_plans],
 * which no staging destination/product template uses, so shoppers could
 * not reach it before paying. Render it in the real templates instead:
 * block product template (before the add-to-cart form block), classic
 * product/category templates (WooCommerce hooks), and generated
 * destination pages (content filter). Every path derives live from
 * published products only -- no destination or product is hardcoded --
 * and renders at most once per request.
 */
function cpui_device_check_already_rendered() {
	return ! empty( $GLOBALS['cpui_device_check_rendered'] );
}

/** True when the current single product is a published product. */
function cpui_device_check_product_is_published() {
	if ( ! function_exists( 'is_product' ) || ! is_product() ) {
		return false;
	}
	global $product;
	if ( $product && method_exists( $product, 'get_status' ) ) {
		return 'publish' === $product->get_status();
	}
	$id = function_exists( 'get_the_ID' ) ? get_the_ID() : 0;
	return $id && 'publish' === get_post_status( $id );
}

/** True when a destination slug has at least one published product. */
function cpui_device_check_destination_has_published( $slug ) {
	$slug = sanitize_title( (string) $slug );
	// cpui_products() queries status=publish only.
	return '' !== $slug && ! empty( cpui_products( $slug, 1 ) );
}

/**
 * Destination slug candidates for generated destination pages.
 *
 * Staging serves /destination/<slug>/ from a shared generated page whose
 * post_name is not the destination slug (issue #144 staging blocker
 * 7885010359), so post_name alone always misses. Derive candidates from
 * the request path segment after 'destination' (locale prefix tolerated)
 * plus the page slug; every candidate is still validated live against
 * published products before the checker renders.
 */
function cpui_device_check_destination_candidates() {
	$candidates = array();
	$uri        = isset( $_SERVER['REQUEST_URI'] ) ? sanitize_text_field( wp_unslash( $_SERVER['REQUEST_URI'] ) ) : ''; // phpcs:ignore WordPress.Security.ValidatedSanitizedInput -- path only, sanitized below.
	$path       = (string) wp_parse_url( $uri, PHP_URL_PATH );
	$segments   = array_values( array_filter( explode( '/', $path ) ) );
	foreach ( $segments as $i => $segment ) {
		if ( 'destination' === $segment && isset( $segments[ $i + 1 ] ) ) {
			$candidates[] = sanitize_title( urldecode( $segments[ $i + 1 ] ) );
			break;
		}
	}
	if ( function_exists( 'get_the_ID' ) && get_the_ID() ) {
		$candidates[] = sanitize_title( (string) get_post_field( 'post_name', get_the_ID() ) );
	}
	return array_values( array_unique( array_filter( $candidates ) ) );
}

/** True when destination content carries a published plan product. */
function cpui_device_check_content_has_published( $content ) {
	if ( ! preg_match_all( '/name="chilly-plan"[^>]*value="(\d+)"/', (string) $content, $m ) ) {
		return false;
	}
	foreach ( array_slice( array_unique( $m[1] ), 0, 50 ) as $id ) {
		$id = (int) $id;
		if ( $id && 'product' === get_post_type( $id ) && 'publish' === get_post_status( $id ) ) {
			return true;
		}
	}
	return false;
}

/** Block product template: checker directly before add-to-cart. */
function cpui_device_check_before_add_to_cart_block( $block_content, $block ) {
	if ( cpui_device_check_already_rendered()
		|| ! isset( $block['blockName'] )
		|| 'woocommerce/add-to-cart-form' !== $block['blockName']
		|| ! cpui_device_check_product_is_published() ) {
		return $block_content;
	}
	return cpui_device_check_html() . $block_content;
}
add_filter( 'render_block', 'cpui_device_check_before_add_to_cart_block', 10, 2 );

/** Classic product template fallback (block path dedupes via flag). */
function cpui_device_check_on_product_template() {
	if ( ! cpui_device_check_already_rendered() && cpui_device_check_product_is_published() ) {
		echo cpui_device_check_html(); // phpcs:ignore WordPress.Security.EscapeOutput -- escaped internally.
	}
}
add_action( 'woocommerce_before_add_to_cart_form', 'cpui_device_check_on_product_template' );

/** Classic destination (product-category) archive, before plan loop. */
function cpui_device_check_on_destination_archive() {
	if ( cpui_device_check_already_rendered()
		|| ! function_exists( 'is_product_category' ) || ! is_product_category() ) {
		return;
	}
	$term = get_queried_object();
	if ( $term && isset( $term->slug ) && cpui_device_check_destination_has_published( $term->slug ) ) {
		echo cpui_device_check_html(); // phpcs:ignore WordPress.Security.EscapeOutput -- escaped internally.
	}
}
add_action( 'woocommerce_before_shop_loop', 'cpui_device_check_on_destination_archive', 5 );

/**
 * Generated destination pages: singular page content carrying the
 * destination layout, whose page slug matches a product category with
 * published products. Insert before the checkout control
 * (fallback: static device-compatibility details) so it is usable before paying.
 */
function cpui_device_check_in_destination_content( $content ) {
	if ( cpui_device_check_already_rendered() || ! is_string( $content )
		|| false !== strpos( $content, 'data-cpui-device-check' )
		|| false === strpos( $content, 'chilly-destination-page' )
		|| ! function_exists( 'is_singular' ) || ! is_singular( 'page' )
		|| ! function_exists( 'in_the_loop' ) || ! in_the_loop()
		|| ! function_exists( 'is_main_query' ) || ! is_main_query() ) {
		return $content;
	}
	$has_published = cpui_device_check_content_has_published( $content );
	if ( ! $has_published ) {
		foreach ( cpui_device_check_destination_candidates() as $slug ) {
			if ( cpui_device_check_destination_has_published( $slug ) ) {
				$has_published = true;
				break;
			}
		}
	}
	if ( ! $has_published ) {
		return $content;
	}
	$checker = cpui_device_check_html();
	foreach ( array( 'id="chilly-checkout"', '<details class="chilly-device">' ) as $anchor ) {
		$pos = strpos( $content, $anchor );
		if ( false !== $pos ) {
			$start = 'id=' === substr( $anchor, 0, 3 ) ? strrpos( substr( $content, 0, $pos ), '<' ) : $pos;
			return substr( $content, 0, $start ) . $checker . substr( $content, $start );
		}
	}
	return $content . $checker;
}
add_filter( 'the_content', 'cpui_device_check_in_destination_content', 20 );

/** Shortcode stays available, but never duplicates template wiring. */
function cpui_sc_device_check() {
	return cpui_device_check_already_rendered() ? '' : cpui_device_check_html();
}
add_shortcode( 'chilly_premium_device_check', 'cpui_sc_device_check' );

/* ------------------------------------------------------------------ */
/* Destination plans                                                   */
/* ------------------------------------------------------------------ */

/**
 * [chilly_premium_destination_plans category="ae" limit="24"]
 * Category resolution order: shortcode attr → ?destination= / ?category=
 * / ?product_cat= query arg → queried product_cat archive term.
 * Includes a contained purchase panel and device-compatibility expander.
 */
function cpui_sc_destination_plans( $atts ) {
	$atts = shortcode_atts(
		array(
			'category' => '',
			'limit'    => 24,
		),
		$atts,
		'chilly_premium_destination_plans'
	);

	$slug = sanitize_title( $atts['category'] );
	if ( '' === $slug ) {
		// phpcs:disable WordPress.Security.NonceVerification.Recommended -- read-only routing args.
		foreach ( array( 'destination', 'category', 'product_cat' ) as $key ) {
			if ( isset( $_GET[ $key ] ) ) {
				$slug = sanitize_title( wp_unslash( $_GET[ $key ] ) );
				break;
			}
		}
		// phpcs:enable
	}
	if ( '' === $slug && function_exists( 'is_product_category' ) && is_product_category() ) {
		$queried = get_queried_object();
		if ( $queried && isset( $queried->slug ) ) {
			$slug = $queried->slug;
		}
	}

	$term     = '' !== $slug ? get_term_by( 'slug', $slug, 'product_cat' ) : false;
	$products = '' !== $slug ? cpui_products( $slug, max( 1, (int) $atts['limit'] ), 'price' ) : array();
	$featured = $products ? $products[0] : null;

	ob_start();
	?>
	<div class="cpui cpui-destination-plans">
		<?php echo cpui_dry_run_banner(); // phpcs:ignore WordPress.Security.EscapeOutput ?>
		<?php if ( '' === $slug ) : ?>
			<?php echo cpui_notice( __( 'Choose a destination to see its plans.', 'chilly-premium-ui' ), home_url( '/destinations/' ), __( 'Browse destinations', 'chilly-premium-ui' ) ); // phpcs:ignore WordPress.Security.EscapeOutput ?>
		<?php elseif ( ! $products ) : ?>
			<?php
			echo cpui_notice( // phpcs:ignore WordPress.Security.EscapeOutput -- cpui_notice esc_html()s message, slug sanitize_title()d. nosemgrep: php.lang.security.injection.echoed-request.echoed-request
				sprintf(
					/* translators: %s: destination slug */
					__( 'No published plans found for “%s” yet.', 'chilly-premium-ui' ),
					$term ? $term->name : $slug
				),
				home_url( '/destinations/' ),
				__( 'Browse destinations', 'chilly-premium-ui' )
			);
			?>
		<?php else : ?>
			<div class="cpui-section-head">
				<h2><?php
					/* translators: %s: destination name */
					echo esc_html( sprintf( __( 'eSIM plans for %s', 'chilly-premium-ui' ), $term ? $term->name : $slug ) );
				?></h2>
				<span class="cpui-muted"><?php
					/* translators: %d: number of plans shown */
					echo esc_html( sprintf( _n( '%d plan', '%d plans', count( $products ), 'chilly-premium-ui' ), count( $products ) ) );
				?></span>
			</div>
			<div class="cpui-plans-layout">
				<div class="cpui-grid cpui-grid-plans">
					<?php foreach ( $products as $product ) : ?>
						<?php echo cpui_plan_card( $product ); // phpcs:ignore WordPress.Security.EscapeOutput -- card esc_html/esc_url/wp_kses_post internally. nosemgrep: php.lang.security.injection.echoed-request.echoed-request ?>
					<?php endforeach; ?>
				</div>
				<aside class="cpui-card cpui-purchase-panel" aria-label="<?php esc_attr_e( 'Purchase panel', 'chilly-premium-ui' ); ?>">
					<h3><?php esc_html_e( 'Before you buy', 'chilly-premium-ui' ); ?></h3>
					<?php if ( $featured ) : ?>
						<p class="cpui-muted"><?php esc_html_e( 'Lowest-priced plan shown:', 'chilly-premium-ui' ); ?></p>
						<p><strong><?php echo esc_html( $featured->get_name() ); ?></strong></p>
						<p class="cpui-plan-price"><?php echo wp_kses_post( $featured->get_price_html() ); // nosemgrep: php.lang.security.injection.echoed-request.echoed-request -- wp_kses_post escaped ?></p>
						<?php if ( $featured->is_purchasable() && $featured->is_in_stock() ) : ?>
							<a class="cpui-btn cpui-btn-primary cpui-btn-block" href="<?php echo esc_url( $featured->add_to_cart_url() ); // nosemgrep: php.lang.security.injection.echoed-request.echoed-request -- esc_url escaped ?>">
								<?php esc_html_e( 'Add to cart', 'chilly-premium-ui' ); ?></a>
						<?php endif; ?>
					<?php endif; ?>
					<ul class="cpui-checklist">
						<li><?php esc_html_e( 'Your phone must be eSIM-ready and carrier-unlocked.', 'chilly-premium-ui' ); ?></li>
						<li><?php esc_html_e( 'Validity usually starts on first network connection — check the plan page.', 'chilly-premium-ui' ); ?></li>
						<li><?php esc_html_e( 'Hotspot and local-IP are only promised where the plan page verifies them.', 'chilly-premium-ui' ); ?></li>
					</ul>
					<?php echo cpui_sc_device_check(); // phpcs:ignore WordPress.Security.EscapeOutput -- escaped internally; deduped once per request vs template wiring. ?>
				</aside>
			</div>
		<?php endif; ?>
	</div>
	<?php
	return ob_get_clean();
}
add_shortcode( 'chilly_premium_destination_plans', 'cpui_sc_destination_plans' );

/* ------------------------------------------------------------------ */
/* Product extra facts                                                 */
/* ------------------------------------------------------------------ */

/**
 * [chilly_premium_product_extra id="123"]
 * Hotspot / IP / network facts from product attributes. Unknown is
 * stated honestly — never guessed.
 */
function cpui_sc_product_extra( $atts ) {
	$atts = shortcode_atts( array( 'id' => 0 ), $atts, 'chilly_premium_product_extra' );
	$id   = (int) $atts['id'];
	if ( ! $id ) {
		global $product;
		$id = ( $product && method_exists( $product, 'get_id' ) ) ? $product->get_id() : get_the_ID();
	}
	$item = ( $id && function_exists( 'wc_get_product' ) ) ? wc_get_product( $id ) : null;
	if ( ! $item ) {
		return '<div class="cpui">' . cpui_notice( __( 'Plan details are unavailable here.', 'chilly-premium-ui' ) ) . '</div>';
	}

	$unknown = __( 'Not verified — unknown. Ask support before purchase if this matters to you.', 'chilly-premium-ui' );
	$facts   = array(
		__( 'Data', 'chilly-premium-ui' )     => cpui_plan_data( $item ),
		__( 'Validity', 'chilly-premium-ui' ) => cpui_plan_validity( $item ),
		__( 'Hotspot / tethering', 'chilly-premium-ui' ) => cpui_plan_fact( $item, array( 'hotspot', 'tether' ) ),
		__( 'IP location', 'chilly-premium-ui' )         => cpui_plan_fact( $item, array( 'ip location', 'local ip', 'ip' ) ),
		__( 'Network', 'chilly-premium-ui' )             => cpui_plan_fact( $item, array( 'network', 'carrier', 'operator' ) ),
	);

	ob_start();
	?>
	<div class="cpui cpui-product-extra">
		<h3><?php esc_html_e( 'Plan facts', 'chilly-premium-ui' ); ?></h3>
		<table class="cpui-table">
			<tbody>
			<?php foreach ( $facts as $label => $value ) : ?>
				<tr>
					<th scope="row"><?php echo esc_html( $label ); ?></th>
					<td><?php echo '' !== $value ? esc_html( $value ) : '<span class="cpui-unknown">' . esc_html( $unknown ) . '</span>'; ?></td>
				</tr>
			<?php endforeach; ?>
			</tbody>
		</table>
		<p class="cpui-muted"><?php esc_html_e( 'Facts come from this plan’s product attributes. Anything marked “not verified” has not been confirmed for this plan — we would rather say so than guess.', 'chilly-premium-ui' ); ?></p>
	</div>
	<?php
	return ob_get_clean();
}
add_shortcode( 'chilly_premium_product_extra', 'cpui_sc_product_extra' );

/* ------------------------------------------------------------------ */
/* Login (email-code UI, demo)                                         */
/* ------------------------------------------------------------------ */

/**
 * [chilly_premium_login]
 * Email-code sign-in UI. Non-functional demo in this plugin: the
 * form sends nothing; real sign-in stays on WooCommerce My Account
 * (the site's email-code login plugin hooks in there).
 */
function cpui_sc_login( $atts ) {
	ob_start();
	?>
	<div class="cpui cpui-login">
		<div class="cpui-card cpui-login-card">
			<h2><?php esc_html_e( 'Sign in with an email code', 'chilly-premium-ui' ); ?></h2>
			<?php echo cpui_dry_run_banner( __( 'This form is a non-functional demo and sends no code.', 'chilly-premium-ui' ) ); // phpcs:ignore WordPress.Security.EscapeOutput ?>
			<?php if ( is_user_logged_in() ) : ?>
				<p><?php
					/* translators: %s: user display name */
					echo esc_html( sprintf( __( 'You are signed in as %s.', 'chilly-premium-ui' ), wp_get_current_user()->display_name ) );
				?></p>
				<p><a class="cpui-btn cpui-btn-primary" href="<?php echo esc_url( cpui_my_account_url() ); ?>">
					<?php esc_html_e( 'Go to My Account', 'chilly-premium-ui' ); ?></a></p>
			<?php else : ?>
				<form class="cpui-form cpui-login-form" method="post" action="#" data-cpui-demo-form>
					<label for="cpui-login-email"><?php esc_html_e( 'Email address', 'chilly-premium-ui' ); ?></label>
					<input id="cpui-login-email" type="email" name="email" autocomplete="email"
						placeholder="you@example.com" />
					<button class="cpui-btn cpui-btn-primary cpui-btn-block" type="submit">
						<?php esc_html_e( 'Email me a sign-in code', 'chilly-premium-ui' ); ?></button>
					<p class="cpui-form-note" data-cpui-demo-note hidden>
						<?php esc_html_e( 'Demo only — no code was sent. Please use the live sign-in on My Account.', 'chilly-premium-ui' ); ?></p>
				</form>
				<p class="cpui-muted"><?php esc_html_e( 'Already have an account?', 'chilly-premium-ui' ); ?>
					<a href="<?php echo esc_url( cpui_my_account_url() ); ?>"><?php esc_html_e( 'Sign in on My Account', 'chilly-premium-ui' ); ?></a></p>
			<?php endif; ?>
		</div>
	</div>
	<?php
	return ob_get_clean();
}
add_shortcode( 'chilly_premium_login', 'cpui_sc_login' );

/* ------------------------------------------------------------------ */
/* My eSIMs (DEMO usage)                                               */
/* ------------------------------------------------------------------ */

/**
 * [chilly_premium_my_esims]
 * Usage meter / expiry / QR install steps are DEMO-labelled sample
 * data — this plugin holds no subscriber or supplier data.
 * Top-up is disabled (dry-run).
 */
function cpui_sc_my_esims( $atts ) {
	if ( ! is_user_logged_in() ) {
		return '<div class="cpui">' . cpui_notice(
			__( 'Sign in to see your eSIMs.', 'chilly-premium-ui' ),
			cpui_my_account_url(),
			__( 'Sign in', 'chilly-premium-ui' )
		) . '</div>';
	}

	// Illustrative sample only — always rendered with DEMO labels.
	$used_pct   = 38;
	$demo_expiry = gmdate( 'Y-m-d', time() + 12 * DAY_IN_SECONDS );

	ob_start();
	?>
	<div class="cpui cpui-my-esims">
		<?php echo cpui_dry_run_banner( __( 'Usage below is sample data, not your live eSIM.', 'chilly-premium-ui' ) ); // phpcs:ignore WordPress.Security.EscapeOutput ?>
		<div class="cpui-card cpui-esim-card">
			<div class="cpui-kpi-top">
				<h3><?php esc_html_e( 'Sample eSIM', 'chilly-premium-ui' ); ?></h3>
				<?php echo cpui_demo_badge(); // phpcs:ignore WordPress.Security.EscapeOutput ?>
			</div>
			<p class="cpui-muted"><?php esc_html_e( 'DEMO plan · 10 GB · 30 days', 'chilly-premium-ui' ); ?></p>
			<div class="cpui-usage">
				<div class="cpui-usage-head">
					<span><?php esc_html_e( 'Data remaining', 'chilly-premium-ui' ); ?> <?php echo cpui_demo_badge(); // phpcs:ignore WordPress.Security.EscapeOutput ?></span>
					<strong>6.2 GB <?php esc_html_e( 'of', 'chilly-premium-ui' ); ?> 10 GB</strong>
				</div>
				<div class="cpui-meter" role="img"
					aria-label="<?php esc_attr_e( 'Demo usage meter: 62 percent of data remaining', 'chilly-premium-ui' ); ?>">
					<span class="cpui-meter-fill" style="width:<?php echo (int) ( 100 - $used_pct ); ?>%"></span>
				</div>
				<p class="cpui-muted"><?php
					/* translators: %s: demo expiry date */
					echo esc_html( sprintf( __( 'DEMO expiry: %s (sample date, not a real plan).', 'chilly-premium-ui' ), $demo_expiry ) );
				?></p>
			</div>
			<div class="cpui-esim-actions">
				<button class="cpui-btn cpui-btn-primary" type="button" disabled aria-disabled="true"
					title="<?php esc_attr_e( 'Top-up is disabled in dry-run', 'chilly-premium-ui' ); ?>">
					<?php esc_html_e( 'Top up (disabled — dry-run)', 'chilly-premium-ui' ); ?></button>
				<a class="cpui-btn cpui-btn-ghost" href="<?php echo esc_url( home_url( '/destinations/' ) ); ?>">
					<?php esc_html_e( 'Browse plans', 'chilly-premium-ui' ); ?></a>
			</div>
		</div>

		<div class="cpui-card cpui-install">
			<h3><?php esc_html_e( 'Install by QR code', 'chilly-premium-ui' ); ?> <?php echo cpui_demo_badge(); // phpcs:ignore WordPress.Security.EscapeOutput ?></h3>
			<div class="cpui-qr-placeholder" aria-hidden="true"><?php esc_html_e( 'DEMO QR placeholder — your real QR code appears here after a live purchase.', 'chilly-premium-ui' ); ?></div>
			<ol class="cpui-steps">
				<li><?php esc_html_e( 'Connect to Wi-Fi and open Settings → Mobile / Cellular → Add eSIM.', 'chilly-premium-ui' ); ?></li>
				<li><?php esc_html_e( 'Scan the QR code shown for your plan (or enter the activation details manually).', 'chilly-premium-ui' ); ?></li>
				<li><?php esc_html_e( 'Label the line (e.g. “Chilly travel”) and set it as your mobile-data line when you arrive.', 'chilly-premium-ui' ); ?></li>
				<li><?php esc_html_e( 'Turn on data roaming for the eSIM line; keep your home SIM for calls/SMS if you wish.', 'chilly-premium-ui' ); ?></li>
			</ol>
			<p class="cpui-muted"><?php esc_html_e( 'Stuck?', 'chilly-premium-ui' ); ?>
				<a href="mailto:<?php echo esc_attr( CPUI_SUPPORT_EMAIL ); ?>"><?php echo esc_html( CPUI_SUPPORT_EMAIL ); ?></a></p>
		</div>
	</div>
	<?php
	return ob_get_clean();
}
add_shortcode( 'chilly_premium_my_esims', 'cpui_sc_my_esims' );

/* ------------------------------------------------------------------ */
/* Support                                                             */
/* ------------------------------------------------------------------ */

/** [chilly_premium_support] — FAQ accordions + mailto ticket form. */
function cpui_sc_support( $atts ) {
	$faqs = array(
		__( 'Is my phone eSIM-ready?', 'chilly-premium-ui' ) =>
			__( 'Check Settings for an “Add eSIM / Add mobile plan” option and make sure the phone is carrier-unlocked. Support varies by model and region of purchase — ask us before buying if unsure.', 'chilly-premium-ui' ),
		__( 'When does validity start?', 'chilly-premium-ui' ) =>
			__( 'For most plans validity starts on first connection to a supported network, but this is plan-specific. Always check the plan page before purchase.', 'chilly-premium-ui' ),
		__( 'Can I use hotspot / tethering?', 'chilly-premium-ui' ) =>
			__( 'Only where the plan page verifies it. If hotspot is marked “not verified”, treat it as unknown and ask support first.', 'chilly-premium-ui' ),
		__( 'Will I get a local IP address?', 'chilly-premium-ui' ) =>
			__( 'Only where the plan page verifies a local IP. Many travel eSIMs route traffic via another country; we label this honestly per plan.', 'chilly-premium-ui' ),
		__( 'Can I top up instead of buying a new eSIM?', 'chilly-premium-ui' ) =>
			__( 'Top-ups are only possible on compatible packages. If your plan supports it, the option will appear with your eSIM; otherwise a new plan is needed.', 'chilly-premium-ui' ),
	);

	ob_start();
	?>
	<div class="cpui cpui-support">
		<section class="cpui-section">
			<h2><?php esc_html_e( 'Frequently asked questions', 'chilly-premium-ui' ); ?></h2>
			<?php foreach ( $faqs as $q => $a ) : ?>
				<details class="cpui-details cpui-faq">
					<summary><?php echo esc_html( $q ); ?></summary>
					<div class="cpui-details-body"><p><?php echo esc_html( $a ); ?></p></div>
				</details>
			<?php endforeach; ?>
		</section>
		<section class="cpui-card cpui-ticket">
			<h2><?php esc_html_e( 'Contact support', 'chilly-premium-ui' ); ?></h2>
			<p class="cpui-muted"><?php esc_html_e( 'This form opens your email app addressed to', 'chilly-premium-ui' ); ?>
				<a href="mailto:<?php echo esc_attr( CPUI_SUPPORT_EMAIL ); ?>"><?php echo esc_html( CPUI_SUPPORT_EMAIL ); ?></a>.
				<?php esc_html_e( 'Nothing is submitted to this website.', 'chilly-premium-ui' ); ?></p>
			<form class="cpui-form" method="post" enctype="text/plain"
				action="mailto:<?php echo esc_attr( CPUI_SUPPORT_EMAIL ); ?>">
				<label for="cpui-ticket-subject"><?php esc_html_e( 'Subject', 'chilly-premium-ui' ); ?></label>
				<input id="cpui-ticket-subject" type="text" name="subject" required
					placeholder="<?php esc_attr_e( 'e.g. eSIM not connecting in Japan', 'chilly-premium-ui' ); ?>" />
				<label for="cpui-ticket-body"><?php esc_html_e( 'How can we help?', 'chilly-premium-ui' ); ?></label>
				<textarea id="cpui-ticket-body" name="body" rows="6" required
					placeholder="<?php esc_attr_e( 'Plan, destination, phone model, and what happened…', 'chilly-premium-ui' ); ?>"></textarea>
				<button class="cpui-btn cpui-btn-primary" type="submit"><?php esc_html_e( 'Open email to support', 'chilly-premium-ui' ); ?></button>
			</form>
		</section>
	</div>
	<?php
	return ob_get_clean();
}
add_shortcode( 'chilly_premium_support', 'cpui_sc_support' );

/* ------------------------------------------------------------------ */
/* Guides                                                              */
/* ------------------------------------------------------------------ */


/** ALP-88: page slugs hidden from guests/non-admins in generated lists. */
function cpui_guest_hidden_page_slugs() {
	return array( 'admin-analytics', 'supplier-ops' );
}


/**
 * Issue #199: live guide articles are legacy standalone documents
 * under /guides/<slug>/, not WordPress pages or posts (verified
 * staging REST: no page/post exists for them), so no WP_Query can
 * discover them. This filterable registry is their route catalogue,
 * same pattern as cpui_guard_seo_slugs(); titles are the articles'
 * live titles. Add/remove guides via the cpui_guide_articles filter
 * or by migrating an article to a child page (deduped by slug).
 *
 * @return array<string,string> slug => title
 */
function cpui_guide_articles() {
	return apply_filters(
		'cpui_guide_articles',
		array(
			'install-esim-iphone'  => __( 'How to install an eSIM on iPhone', 'chilly-premium-ui' ),
			'install-esim-samsung' => __( 'How to install an eSIM on Samsung Galaxy', 'chilly-premium-ui' ),
			'esim-not-working'     => __( 'eSIM not working? Fix checklist', 'chilly-premium-ui' ),
			'apn-settings'         => __( 'eSIM APN settings', 'chilly-premium-ui' ),
			'esim-compatibility'   => __( 'Is my phone eSIM compatible?', 'chilly-premium-ui' ),
			'keep-your-number'     => __( 'Keep your main number with a travel eSIM', 'chilly-premium-ui' ),
			'top-up-esim'          => __( 'How to top up your eSIM', 'chilly-premium-ui' ),
		)
	);
}

/**
 * [chilly_premium_guides limit="12"]
 * Every published guide article (child page of the Guides page, issue
 * #199), plus latest published posts, plus other published pages as a
 * secondary help list. Native WP_Query only, nothing hardcoded: guide
 * articles are pages under /guides/, not posts, so a posts-only query
 * wrongly reported "No guides published yet." while they were live.
 */
function cpui_sc_guides( $atts ) {
	$atts  = shortcode_atts( array( 'limit' => 12 ), $atts, 'chilly_premium_guides' );
	$limit = max( 1, (int) $atts['limit'] );

	$guides_page = get_page_by_path( 'guides' );
	$guide_pages = new WP_Query(
		array(
			'post_type'           => 'page',
			'post_status'         => 'publish',
			'post_parent'         => $guides_page ? (int) $guides_page->ID : -1, // No Guides page: match nothing, never top-level pages.
			'posts_per_page'      => 100,
			'orderby'             => array(
				'menu_order' => 'ASC',
				'title'      => 'ASC',
			),
			'ignore_sticky_posts' => true,
			'no_found_rows'       => true,
		)
	);
	$guide_ids = array_map( 'intval', wp_list_pluck( $guide_pages->posts, 'ID' ) );
	$posts = new WP_Query(
		array(
			'post_type'           => 'post',
			'post_status'         => 'publish',
			'posts_per_page'      => $limit,
			'ignore_sticky_posts' => true,
			'no_found_rows'       => true,
		)
	);
	$seen_guide_slugs = array_map(
		function ( $guide_post ) {
			return $guide_post->post_name;
		},
		$guide_pages->posts
	);
	$legacy_guides = array();
	foreach ( cpui_guide_articles() as $guide_slug => $guide_title ) {
		$guide_slug = sanitize_title( $guide_slug );
		if ( '' === $guide_slug || in_array( $guide_slug, $seen_guide_slugs, true ) ) {
			continue;
		}
		$seen_guide_slugs[] = $guide_slug;
		$legacy_guides[] = array(
			'slug'  => $guide_slug,
			'title' => (string) $guide_title,
		);
	}
	$has_guides = $guide_pages->have_posts() || $posts->have_posts() || ! empty( $legacy_guides );
	$pages = get_pages(
		array(
			'sort_column' => 'post_title',
			'number'      => 0,
		)
	);
	// ALP-88: the generated help list must never expose admin pages
	// (admin-analytics, supplier-ops) to guests or non-admins, and
	// must not emit empty items for untitled pages.
	$pages = array_values(
		array_filter(
			(array) $pages,
			function ( $page ) use ( $guide_ids, $guides_page ) {
				if ( '' === trim( (string) get_the_title( $page ) ) ) {
					return false;
				}
				// Issue #199: guides are listed above; never duplicate
				// them (or the index itself) in the truncated help list.
				if ( in_array( (int) $page->ID, $guide_ids, true )
					|| ( $guides_page && (int) $page->ID === (int) $guides_page->ID ) ) {
					return false;
				}
				if ( in_array( $page->post_name, cpui_guest_hidden_page_slugs(), true )
					&& ! current_user_can( 'manage_options' ) ) {
					return false;
				}
				return true;
			}
		)
	);
	$pages = array_slice( $pages, 0, $limit );

	ob_start();
	?>
	<div class="cpui cpui-guides">
		<?php if ( $guide_pages->have_posts() ) : ?>
			<div class="cpui-grid cpui-grid-guides">
				<?php while ( $guide_pages->have_posts() ) : $guide_pages->the_post(); ?>
					<article class="cpui-card cpui-guide-card">
						<?php if ( has_post_thumbnail() ) : ?>
							<a href="<?php the_permalink(); ?>"><?php the_post_thumbnail( 'medium', array( 'class' => 'cpui-guide-img', 'loading' => 'lazy' ) ); ?></a>
						<?php endif; ?>
						<h3><a href="<?php the_permalink(); ?>"><?php the_title(); ?></a></h3>
						<p><?php echo esc_html( wp_trim_words( get_the_excerpt(), 24 ) ); ?></p>
						<a class="cpui-btn cpui-btn-ghost" href="<?php the_permalink(); ?>"><?php esc_html_e( 'Read guide', 'chilly-premium-ui' ); ?></a>
					</article>
				<?php endwhile; ?>
			</div>
			<?php wp_reset_postdata(); ?>
		<?php endif; ?>

		<?php if ( $legacy_guides ) : ?>
			<div class="cpui-grid cpui-grid-guides">
				<?php foreach ( $legacy_guides as $legacy_guide ) : ?>
					<article class="cpui-card cpui-guide-card">
						<h3><a href="<?php echo esc_url( home_url( '/guides/' . $legacy_guide['slug'] . '/' ) ); ?>"><?php echo esc_html( $legacy_guide['title'] ); ?></a></h3>
						<a class="cpui-btn cpui-btn-ghost" href="<?php echo esc_url( home_url( '/guides/' . $legacy_guide['slug'] . '/' ) ); ?>"><?php esc_html_e( 'Read guide', 'chilly-premium-ui' ); ?></a>
					</article>
				<?php endforeach; ?>
			</div>
		<?php endif; ?>

		<?php if ( $posts->have_posts() ) : ?>
			<div class="cpui-grid cpui-grid-guides">
				<?php while ( $posts->have_posts() ) : $posts->the_post(); ?>
					<article class="cpui-card cpui-guide-card">
						<?php if ( has_post_thumbnail() ) : ?>
							<a href="<?php the_permalink(); ?>"><?php the_post_thumbnail( 'medium', array( 'class' => 'cpui-guide-img', 'loading' => 'lazy' ) ); ?></a>
						<?php endif; ?>
						<h3><a href="<?php the_permalink(); ?>"><?php the_title(); ?></a></h3>
						<p class="cpui-muted"><?php echo esc_html( get_the_date() ); ?></p>
						<p><?php echo esc_html( wp_trim_words( get_the_excerpt(), 24 ) ); ?></p>
						<a class="cpui-btn cpui-btn-ghost" href="<?php the_permalink(); ?>"><?php esc_html_e( 'Read guide', 'chilly-premium-ui' ); ?></a>
					</article>
				<?php endwhile; ?>
			</div>
			<?php wp_reset_postdata(); ?>
		<?php endif; ?>

		<?php if ( ! $has_guides ) : ?>
			<?php echo cpui_notice( __( 'No guides published yet.', 'chilly-premium-ui' ) ); // phpcs:ignore WordPress.Security.EscapeOutput ?>
		<?php endif; ?>

		<?php if ( $pages ) : ?>
			<section class="cpui-section">
				<h2><?php esc_html_e( 'Help pages', 'chilly-premium-ui' ); ?></h2>
				<ul class="cpui-link-list">
					<?php foreach ( $pages as $page ) : ?>
						<li><a href="<?php echo esc_url( get_permalink( $page ) ); ?>"><?php echo esc_html( get_the_title( $page ) ); ?></a></li>
					<?php endforeach; ?>
				</ul>
			</section>
		<?php endif; ?>
	</div>
	<?php
	return ob_get_clean();
}
add_shortcode( 'chilly_premium_guides', 'cpui_sc_guides' );

/* ------------------------------------------------------------------ */
/* Local IP & hotspot (verified attributes only)                       */
/* ------------------------------------------------------------------ */

/**
 * [chilly_premium_ip_hotspot limit="24"]
 * Lists only plans whose product attributes verify hotspot and/or
 * local-IP. Plans without verified attributes are never claimed.
 * Scans a bounded set of published products (no supplier calls).
 */
function cpui_sc_ip_hotspot( $atts ) {
	$atts     = shortcode_atts( array( 'limit' => 24, 'scan' => 300 ), $atts, 'chilly_premium_ip_hotspot' );
	$limit    = max( 1, (int) $atts['limit'] );
	$scan     = max( $limit, min( 1000, (int) $atts['scan'] ) );
	$verified = array();

	foreach ( cpui_products( '', $scan, 'date' ) as $product ) {
		$hotspot = cpui_plan_fact( $product, array( 'hotspot', 'tether' ) );
		$ip      = cpui_plan_fact( $product, array( 'ip location', 'local ip', 'ip' ) );
		$ok      = static function ( $v ) {
			return '' !== $v && ! preg_match( '/\b(no|not|unknown|unverified|none)\b/i', $v );
		};
		if ( $ok( $hotspot ) || $ok( $ip ) ) {
			$verified[] = array( $product, $hotspot, $ip );
			if ( count( $verified ) >= $limit ) {
				break;
			}
		}
	}

	ob_start();
	?>
	<div class="cpui cpui-ip-hotspot">
		<p class="cpui-muted"><?php esc_html_e( 'Only plans whose product attributes verify hotspot and/or local-IP are listed here. If a plan is not listed, treat hotspot/IP as unknown — not as included.', 'chilly-premium-ui' ); ?></p>
		<div class="cpui-filterbar">
			<label class="cpui-sr-only" for="cpui-ip-filter"><?php esc_html_e( 'Filter verified plans', 'chilly-premium-ui' ); ?></label>
			<input id="cpui-ip-filter" type="search" data-cpui-filter="#cpui-ip-grid"
				placeholder="<?php esc_attr_e( 'Search verified plans…', 'chilly-premium-ui' ); ?>" autocomplete="off" />
		</div>
		<?php if ( $verified ) : ?>
			<div class="cpui-grid cpui-grid-plans" id="cpui-ip-grid">
				<?php foreach ( $verified as $row ) : list( $product, $hotspot, $ip ) = $row; ?>
					<div class="cpui-ip-item" data-cpui-name="<?php echo esc_attr( strtolower( $product->get_name() ) ); ?>">
						<?php echo cpui_plan_card( $product ); // phpcs:ignore WordPress.Security.EscapeOutput ?>
						<ul class="cpui-verified-list">
							<?php if ( '' !== $hotspot ) : ?>
								<li><span class="cpui-badge cpui-badge-verified"><?php esc_html_e( 'Verified attribute', 'chilly-premium-ui' ); ?></span>
									<?php esc_html_e( 'Hotspot:', 'chilly-premium-ui' ); ?> <?php echo esc_html( $hotspot ); ?></li>
							<?php endif; ?>
							<?php if ( '' !== $ip ) : ?>
								<li><span class="cpui-badge cpui-badge-verified"><?php esc_html_e( 'Verified attribute', 'chilly-premium-ui' ); ?></span>
									<?php esc_html_e( 'IP:', 'chilly-premium-ui' ); ?> <?php echo esc_html( $ip ); ?></li>
							<?php endif; ?>
						</ul>
					</div>
				<?php endforeach; ?>
			</div>
			<p class="cpui-muted cpui-filter-empty" hidden><?php esc_html_e( 'No verified plans match your search.', 'chilly-premium-ui' ); ?></p>
		<?php else : ?>
			<?php echo cpui_notice(
				__( 'No plans with verified hotspot/local-IP attributes were found in the published catalogue yet. That does not mean hotspot is unavailable — it means it is not verified. Ask support before purchase if it matters to you.', 'chilly-premium-ui' ),
				'mailto:' . CPUI_SUPPORT_EMAIL,
				__( 'Ask support', 'chilly-premium-ui' )
			); // phpcs:ignore WordPress.Security.EscapeOutput ?>
		<?php endif; ?>
	</div>
	<?php
	return ob_get_clean();
}
add_shortcode( 'chilly_premium_ip_hotspot', 'cpui_sc_ip_hotspot' );

/* ------------------------------------------------------------------ */
/* Dashboards (DEMO analytics)                                         */
/* ------------------------------------------------------------------ */

/** Shared DEMO dashboard shell: dry-run banner + KPI grid + charts. */
function cpui_demo_dashboard( $title, $kpis, $charts, $note = '' ) {
	ob_start();
	?>
	<div class="cpui cpui-dashboard">
		<?php echo cpui_dry_run_banner( __( 'All figures on this screen are sample data.', 'chilly-premium-ui' ) ); // phpcs:ignore WordPress.Security.EscapeOutput ?>
		<div class="cpui-section-head"><h2><?php echo esc_html( $title ); ?></h2><?php echo cpui_demo_badge(); // phpcs:ignore WordPress.Security.EscapeOutput ?></div>
		<?php if ( '' !== $note ) : ?>
			<p class="cpui-muted"><?php echo esc_html( $note ); ?></p>
		<?php endif; ?>
		<div class="cpui-grid cpui-grid-kpi">
			<?php foreach ( $kpis as $kpi ) : ?>
				<?php echo cpui_kpi_card( $kpi[0], $kpi[1], isset( $kpi[2] ) ? $kpi[2] : '' ); // phpcs:ignore WordPress.Security.EscapeOutput ?>
			<?php endforeach; ?>
		</div>
		<div class="cpui-grid cpui-grid-charts">
			<?php foreach ( $charts as $chart_title => $rows ) : ?>
				<?php echo cpui_bar_chart( $chart_title, $rows ); // phpcs:ignore WordPress.Security.EscapeOutput ?>
			<?php endforeach; ?>
		</div>
	</div>
	<?php
	return ob_get_clean();
}

/**
 * [chilly_premium_reseller_dashboard]
 * Logged-in reseller role (or admin) only; others get a demo notice.
 * Figures are DEMO — no reseller/supplier data is read here.
 */
function cpui_sc_reseller_dashboard( $atts ) {
	if ( ! cpui_user_has_role_like( 'reseller' ) ) {
		// Issue #216: guests/non-resellers get the program landing
		// with join/apply/pricing path, not a bare DEMO notice.
		return cpui_reseller_landing_html();
	}
	return cpui_demo_dashboard(
		__( 'Reseller dashboard', 'chilly-premium-ui' ),
		array(
			array( __( 'Orders (30d)', 'chilly-premium-ui' ), '128', __( 'DEMO · +12% vs prior period', 'chilly-premium-ui' ) ),
			array( __( 'Revenue (30d)', 'chilly-premium-ui' ), '$2,480', __( 'DEMO sample figure', 'chilly-premium-ui' ) ),
			array( __( 'Margin earned', 'chilly-premium-ui' ), '$612', __( 'DEMO sample figure', 'chilly-premium-ui' ) ),
			array( __( 'Active eSIMs', 'chilly-premium-ui' ), '94', __( 'DEMO sample figure', 'chilly-premium-ui' ) ),
		),
		array(
			__( 'Usage analytics — top destinations (DEMO)', 'chilly-premium-ui' ) => array(
				'UAE' => 82, 'Japan' => 64, 'United Kingdom' => 51, 'India' => 43, 'United States' => 37,
			),
			__( 'Orders by week (DEMO)', 'chilly-premium-ui' ) => array(
				'W1' => 45, 'W2' => 58, 'W3' => 52, 'W4' => 71,
			),
		),
		__( 'Reseller pricing, balances and fulfilment stay in your reseller account tools; this screen is a DEMO analytics preview and reads no supplier data.', 'chilly-premium-ui' )
	);
}
add_shortcode( 'chilly_premium_reseller_dashboard', 'cpui_sc_reseller_dashboard' );

/**
 * [chilly_premium_affiliate_dashboard]
 * Logged-in affiliate role (or admin) only; others get a demo notice.
 */
function cpui_sc_affiliate_dashboard( $atts ) {
	if ( ! cpui_user_has_role_like( 'affiliate' ) ) {
		// Issue #215: guests/non-affiliates get program terms + join
		// path, never a bare login wall or DEMO figures.
		if ( function_exists( 'cpui_affiliate_landing_html' ) ) {
			return cpui_affiliate_landing_html();
		}
		return '<div class="cpui">' . cpui_dry_run_banner() . cpui_notice(
			__( 'The affiliate dashboard is available to signed-in affiliate accounts. This preview contains DEMO figures only.', 'chilly-premium-ui' ),
			cpui_my_account_url(),
			__( 'Sign in', 'chilly-premium-ui' )
		) . '</div>';
	}
	return cpui_demo_dashboard(
		__( 'Affiliate dashboard', 'chilly-premium-ui' ),
		array(
			array( __( 'Clicks (30d)', 'chilly-premium-ui' ), '1,204', __( 'DEMO sample figure', 'chilly-premium-ui' ) ),
			array( __( 'Conversions', 'chilly-premium-ui' ), '86', __( 'DEMO · 7.1% conversion', 'chilly-premium-ui' ) ),
			array( __( 'Commission earned', 'chilly-premium-ui' ), '$214', __( 'DEMO sample figure', 'chilly-premium-ui' ) ),
			array( __( 'Pending payout', 'chilly-premium-ui' ), '$96', __( 'DEMO · no payout is submitted here', 'chilly-premium-ui' ) ),
		),
		array(
			__( 'Usage analytics — clicks by channel (DEMO)', 'chilly-premium-ui' ) => array(
				'Blog' => 68, 'Social' => 54, 'Email' => 31, 'Direct' => 22,
			),
			__( 'Conversions by week (DEMO)', 'chilly-premium-ui' ) => array(
				'W1' => 38, 'W2' => 47, 'W3' => 44, 'W4' => 60,
			),
		),
		__( 'Commission terms and payouts are managed in your affiliate account; this screen is a DEMO analytics preview.', 'chilly-premium-ui' )
	);
}
add_shortcode( 'chilly_premium_affiliate_dashboard', 'cpui_sc_affiliate_dashboard' );

/**
 * [chilly_premium_admin_analytics]
 * manage_options only. DEMO figures; catalogue counts are real
 * native WooCommerce counts and labelled as such.
 */
function cpui_sc_admin_analytics( $atts ) {
	if ( ! current_user_can( 'manage_options' ) ) {
		return '<div class="cpui">' . cpui_notice(
			__( 'Admin analytics requires an administrator account.', 'chilly-premium-ui' ),
			cpui_my_account_url(),
			__( 'Sign in', 'chilly-premium-ui' )
		) . '</div>';
	}
	$dest_count = count( cpui_destination_categories( 0 ) );
	$plan_count = 0;
	foreach ( cpui_destination_categories( 0 ) as $term ) {
		$plan_count += (int) $term->count;
	}
	return cpui_demo_dashboard(
		__( 'Admin analytics', 'chilly-premium-ui' ),
		array(
			array( __( 'Orders (30d)', 'chilly-premium-ui' ), '342', __( 'DEMO sample figure', 'chilly-premium-ui' ) ),
			array( __( 'Revenue (30d)', 'chilly-premium-ui' ), '$6,915', __( 'DEMO sample figure', 'chilly-premium-ui' ) ),
			array( __( 'Destinations live', 'chilly-premium-ui' ), (string) $dest_count, __( 'Real count from product categories', 'chilly-premium-ui' ) ),
			array( __( 'Plans in catalogue', 'chilly-premium-ui' ), number_format_i18n( $plan_count ), __( 'Real count from product categories', 'chilly-premium-ui' ) ),
		),
		array(
			__( 'Usage analytics — data used by region (DEMO)', 'chilly-premium-ui' ) => array(
				'Asia' => 76, 'Europe' => 63, 'Middle East' => 58, 'Americas' => 41, 'Oceania' => 24,
			),
			__( 'Revenue by week (DEMO)', 'chilly-premium-ui' ) => array(
				'W1' => 52, 'W2' => 61, 'W3' => 57, 'W4' => 74,
			),
		),
		__( 'Order/revenue figures are DEMO until wired to WooCommerce reports. Destination/plan counts above are real catalogue counts.', 'chilly-premium-ui' )
	);
}
add_shortcode( 'chilly_premium_admin_analytics', 'cpui_sc_admin_analytics' );

/**
 * [chilly_premium_supplier_ops]
 * manage_options only. DEMO supplier health — this plugin makes NO
 * supplier calls, so health is explicitly "not checked".
 */
function cpui_sc_supplier_ops( $atts ) {
	if ( ! current_user_can( 'manage_options' ) ) {
		return '<div class="cpui">' . cpui_notice(
			__( 'Supplier operations requires an administrator account.', 'chilly-premium-ui' ),
			cpui_my_account_url(),
			__( 'Sign in', 'chilly-premium-ui' )
		) . '</div>';
	}
	$suppliers = array( 'eSIMAccess', 'Quadcell', 'Multibyte' );
	ob_start();
	?>
	<div class="cpui cpui-dashboard cpui-supplier-ops">
		<?php echo cpui_dry_run_banner( __( 'Supplier health is not checked from this screen — no supplier API is called.', 'chilly-premium-ui' ) ); // phpcs:ignore WordPress.Security.EscapeOutput ?>
		<div class="cpui-section-head"><h2><?php esc_html_e( 'Supplier operations', 'chilly-premium-ui' ); ?></h2><?php echo cpui_demo_badge(); // phpcs:ignore WordPress.Security.EscapeOutput ?></div>
		<div class="cpui-grid cpui-grid-kpi">
			<?php foreach ( $suppliers as $name ) : ?>
				<?php echo cpui_kpi_card( $name, __( 'Not checked', 'chilly-premium-ui' ), __( 'DEMO · dry-run, no supplier call made', 'chilly-premium-ui' ) ); // phpcs:ignore WordPress.Security.EscapeOutput ?>
			<?php endforeach; ?>
			<?php echo cpui_kpi_card( __( 'Fulfilment queue', 'chilly-premium-ui' ), '0', __( 'DEMO · provisioning stays dry-run', 'chilly-premium-ui' ) ); // phpcs:ignore WordPress.Security.EscapeOutput ?>
		</div>
		<div class="cpui-card">
			<div class="cpui-kpi-top"><h3><?php esc_html_e( 'Recent fulfilment (sample)', 'chilly-premium-ui' ); ?></h3><?php echo cpui_demo_badge(); // phpcs:ignore WordPress.Security.EscapeOutput ?></div>
			<table class="cpui-table cpui-table-cards">
				<thead><tr>
					<th><?php esc_html_e( 'Order', 'chilly-premium-ui' ); ?></th>
					<th><?php esc_html_e( 'Destination', 'chilly-premium-ui' ); ?></th>
					<th><?php esc_html_e( 'Supplier', 'chilly-premium-ui' ); ?></th>
					<th><?php esc_html_e( 'Status', 'chilly-premium-ui' ); ?></th>
				</tr></thead>
				<tbody>
					<tr><td data-label="<?php esc_attr_e( 'Order', 'chilly-premium-ui' ); ?>">DEMO-1001</td>
						<td data-label="<?php esc_attr_e( 'Destination', 'chilly-premium-ui' ); ?>">Japan</td>
						<td data-label="<?php esc_attr_e( 'Supplier', 'chilly-premium-ui' ); ?>">eSIMAccess</td>
						<td data-label="<?php esc_attr_e( 'Status', 'chilly-premium-ui' ); ?>"><?php esc_html_e( 'Dry-run — not provisioned', 'chilly-premium-ui' ); ?></td></tr>
					<tr><td data-label="<?php esc_attr_e( 'Order', 'chilly-premium-ui' ); ?>">DEMO-1002</td>
						<td data-label="<?php esc_attr_e( 'Destination', 'chilly-premium-ui' ); ?>">UAE</td>
						<td data-label="<?php esc_attr_e( 'Supplier', 'chilly-premium-ui' ); ?>">Quadcell</td>
						<td data-label="<?php esc_attr_e( 'Status', 'chilly-premium-ui' ); ?>"><?php esc_html_e( 'Dry-run — not provisioned', 'chilly-premium-ui' ); ?></td></tr>
					<tr><td data-label="<?php esc_attr_e( 'Order', 'chilly-premium-ui' ); ?>">DEMO-1003</td>
						<td data-label="<?php esc_attr_e( 'Destination', 'chilly-premium-ui' ); ?>">United Kingdom</td>
						<td data-label="<?php esc_attr_e( 'Supplier', 'chilly-premium-ui' ); ?>">Multibyte</td>
						<td data-label="<?php esc_attr_e( 'Status', 'chilly-premium-ui' ); ?>"><?php esc_html_e( 'Awaiting supplier onboarding', 'chilly-premium-ui' ); ?></td></tr>
				</tbody>
			</table>
		</div>
		<?php echo cpui_bar_chart( __( 'Usage analytics — fulfilment by supplier (DEMO)', 'chilly-premium-ui' ), array( 'eSIMAccess' => 62, 'Quadcell' => 28, 'Multibyte' => 10 ) ); // phpcs:ignore WordPress.Security.EscapeOutput ?>
	</div>
	<?php
	return ob_get_clean();
}
add_shortcode( 'chilly_premium_supplier_ops', 'cpui_sc_supplier_ops' );

/* ------------------------------------------------------------------ */
/* Chatbot (canned answers, no supplier data)                          */
/* ------------------------------------------------------------------ */

/**
 * [chilly_premium_chatbot]
 * Floating button + panel. Canned intents only (usage / install /
 * plan help); anything else hands off to support@chilly.red.
 * Place once per page (e.g. footer). Panel is width/height-capped
 * and offset above mobile bottom navigation (see CSS).
 */
function cpui_sc_chatbot( $atts ) {
	ob_start();
	?>
	<div class="cpui cpui-chatbot" data-cpui-chatbot>
		<button class="cpui-chatbot-toggle" type="button" aria-expanded="false"
			aria-controls="cpui-chatbot-panel" data-cpui-chatbot-toggle>
			<?php esc_html_e( 'Chat', 'chilly-premium-ui' ); ?>
		</button>
		<section class="cpui-chatbot-panel" id="cpui-chatbot-panel" hidden
			aria-label="<?php esc_attr_e( 'Chilly support chat', 'chilly-premium-ui' ); ?>">
			<header class="cpui-chatbot-head">
				<strong><?php esc_html_e( 'Chilly help', 'chilly-premium-ui' ); ?></strong>
				<span class="cpui-badge cpui-badge-dryrun"><?php esc_html_e( 'Canned answers', 'chilly-premium-ui' ); ?></span>
				<button class="cpui-chatbot-close" type="button" data-cpui-chatbot-close
					aria-label="<?php esc_attr_e( 'Close chat', 'chilly-premium-ui' ); ?>">&times;</button>
			</header>
			<div class="cpui-chatbot-log" data-cpui-chatbot-log aria-live="polite">
				<p class="cpui-chat-msg cpui-chat-bot"><?php esc_html_e( 'Hi! Ask about usage, installing your eSIM, or choosing a plan — or tap a topic below.', 'chilly-premium-ui' ); ?></p>
			</div>
			<div class="cpui-chatbot-intents">
				<button type="button" class="cpui-chip" data-cpui-intent="usage"><?php esc_html_e( 'Check usage', 'chilly-premium-ui' ); ?></button>
				<button type="button" class="cpui-chip" data-cpui-intent="install"><?php esc_html_e( 'Install eSIM', 'chilly-premium-ui' ); ?></button>
				<button type="button" class="cpui-chip" data-cpui-intent="plan"><?php esc_html_e( 'Choose a plan', 'chilly-premium-ui' ); ?></button>
			</div>
			<form class="cpui-chatbot-form" data-cpui-chatbot-form>
				<label class="cpui-sr-only" for="cpui-chatbot-input"><?php esc_html_e( 'Type your question', 'chilly-premium-ui' ); ?></label>
				<input id="cpui-chatbot-input" type="text" data-cpui-chatbot-input
					placeholder="<?php esc_attr_e( 'Type a question…', 'chilly-premium-ui' ); ?>" autocomplete="off" />
				<button class="cpui-btn cpui-btn-primary" type="submit"><?php esc_html_e( 'Send', 'chilly-premium-ui' ); ?></button>
			</form>
			<p class="cpui-chatbot-handoff"><?php esc_html_e( 'Need a human?', 'chilly-premium-ui' ); ?>
				<a href="mailto:<?php echo esc_attr( CPUI_SUPPORT_EMAIL ); ?>"><?php echo esc_html( CPUI_SUPPORT_EMAIL ); ?></a></p>
		</section>
	</div>
	<?php
	return ob_get_clean();
}
add_shortcode( 'chilly_premium_chatbot', 'cpui_sc_chatbot' );
