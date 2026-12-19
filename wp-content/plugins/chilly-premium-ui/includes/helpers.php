<?php
/**
 * Chilly Premium UI — data helpers.
 *
 * Everything here reads native WordPress/WooCommerce data only
 * (product_cat terms, published products, product attributes).
 * No supplier calls, no orders, no external requests.
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/** Is WooCommerce available? Shortcodes degrade gracefully without it. */
function cpui_has_woo() {
	return function_exists( 'wc_get_product' ) && taxonomy_exists( 'product_cat' );
}

/** Small dry-run banner used wherever a screen could imply live action. */
function cpui_dry_run_banner( $extra = '' ) {
	$msg = __( 'Dry-run preview — no live orders, provisioning or supplier calls are made from this screen.', 'chilly-premium-ui' );
	if ( '' !== $extra ) {
		$msg .= ' ' . $extra;
	}
	return '<div class="cpui-banner cpui-banner-dryrun" role="note"><span class="cpui-badge cpui-badge-dryrun">'
		. esc_html__( 'Dry-run', 'chilly-premium-ui' ) . '</span> ' . esc_html( $msg ) . '</div>';
}

/** DEMO badge. Demo figures must never appear without this label. */
function cpui_demo_badge() {
	return '<span class="cpui-badge cpui-badge-demo">' . esc_html__( 'DEMO', 'chilly-premium-ui' ) . '</span>';
}

/** Notice box (login required, capability missing, empty state, ...). */
function cpui_notice( $message, $link_url = '', $link_label = '' ) {
	$html = '<div class="cpui-notice" role="note"><p>' . esc_html( $message ) . '</p>';
	if ( '' !== $link_url && '' !== $link_label ) {
		$html .= '<p><a class="cpui-btn cpui-btn-primary" href="' . esc_url( $link_url ) . '">'
			. esc_html( $link_label ) . '</a></p>';
	}
	return $html . '</div>';
}

/** WooCommerce My Account URL with a sane fallback. */
function cpui_my_account_url() {
	if ( function_exists( 'wc_get_page_permalink' ) ) {
		$url = wc_get_page_permalink( 'myaccount' );
		if ( $url ) {
			return $url;
		}
	}
	return home_url( '/my-account/' );
}

/**
 * Theme asset URL if the file exists in the active (child or parent)
 * theme, else ''. Used for the hero image, logo and flag SVGs so the
 * plugin works with or without the Chilly Premium theme assets.
 *
 * @param string $relative e.g. 'assets/img/chilly-hero-desktop.webp'
 */
function cpui_theme_asset_url( $relative ) {
	$relative = ltrim( $relative, '/' );
	foreach ( array( get_stylesheet_directory(), get_template_directory() ) as $dir ) {
		if ( $dir && file_exists( $dir . '/' . $relative ) ) {
			$base = ( $dir === get_stylesheet_directory() )
				? get_stylesheet_directory_uri()
				: get_template_directory_uri();
			return $base . '/' . $relative;
		}
	}
	return '';
}

/**
 * Destination categories (product_cat) with published products.
 *
 * @param int $limit 0 = all.
 * @return WP_Term[]
 */
function cpui_destination_categories( $limit = 0 ) {
	if ( ! cpui_has_woo() ) {
		return array();
	}
	$terms = get_terms(
		array(
			'taxonomy'   => 'product_cat',
			'hide_empty' => true,
			'orderby'    => 'count',
			'order'      => 'DESC',
			'number'     => $limit > 0 ? $limit : 0,
		)
	);
	return is_wp_error( $terms ) ? array() : $terms;
}

/**
 * ALP-67: convert a category from-price through the product price path.
 * Formatting the raw DB _price with wc_price() only swaps the currency
 * symbol (3.50 $ -> 3.50 EUR); WC_Product::get_price() is the path plan
 * cards use and carries the numeric conversion (12.08 -> 11.30 EUR).
 * The cheapest product is re-read so its converted price is shown; when
 * it cannot be loaded the raw minimum is kept rather than invented.
 *
 * @param object $row term_id/min_price/product_id row.
 */
function cpui_converted_from_price( $row ) {
	$raw = (float) $row->min_price;
	if ( ! empty( $row->product_id ) && function_exists( 'wc_get_product' ) ) {
		$product = wc_get_product( (int) $row->product_id );
		if ( $product && method_exists( $product, 'get_price' ) ) {
			$converted = $product->get_price();
			if ( is_numeric( $converted ) && (float) $converted > 0 ) {
				// get_price() converts the product's own price; scale the
				// category minimum by the same rate when the sampled
				// product is not itself the minimum.
				$own = $product->get_price( 'edit' ); // unfiltered base price
				if ( is_numeric( $own ) && (float) $own > 0 && abs( (float) $own - $raw ) > 0.001 ) {
					return round( $raw * ( (float) $converted / (float) $own ), 2 );
				}
				return (float) $converted;
			}
		}
	}
	return $raw;
}

/**
 * Minimum published-product price per product_cat term, in one query
 * (the catalogue has thousands of products; per-category queries
 * would be far too slow). Native posts/postmeta/term tables only.
 *
 * @return array<int,float> term_id => min price
 */
function cpui_category_from_prices() {
	static $cache = null;
	if ( null !== $cache ) {
		return $cache;
	}
	$cache = array();
	if ( ! cpui_has_woo() ) {
		return $cache;
	}
	global $wpdb;
	// phpcs:disable WordPress.DB.DirectDatabaseQuery -- single read-only aggregate over native tables.
	$rows = $wpdb->get_results(
		"SELECT tt.term_id AS term_id, MIN(CAST(pm.meta_value AS DECIMAL(12,2))) AS min_price,
		        MIN(p.ID) AS product_id
		 FROM {$wpdb->term_taxonomy} tt
		 INNER JOIN {$wpdb->term_relationships} tr ON tr.term_taxonomy_id = tt.term_taxonomy_id
		 INNER JOIN {$wpdb->posts} p ON p.ID = tr.object_id
		 INNER JOIN {$wpdb->postmeta} pm ON pm.post_id = p.ID AND pm.meta_key = '_price'
		 WHERE tt.taxonomy = 'product_cat'
		   AND p.post_type = 'product'
		   AND p.post_status = 'publish'
		   AND pm.meta_value <> ''
		 GROUP BY tt.term_id"
	);
	// phpcs:enable
	if ( is_array( $rows ) ) {
		foreach ( $rows as $row ) {
			$cache[ (int) $row->term_id ] = cpui_converted_from_price( $row );
		}
	}
	return $cache;
}

/** "from $x.xx" label for a category, or '' when no price is known. */
function cpui_from_price_label( $term_id, $from_prices = null ) {
	if ( null === $from_prices ) {
		$from_prices = cpui_category_from_prices();
	}
	if ( ! isset( $from_prices[ (int) $term_id ] ) || $from_prices[ (int) $term_id ] <= 0 ) {
		return '';
	}
	$price = function_exists( 'wc_price' )
		? wp_strip_all_tags( wc_price( $from_prices[ (int) $term_id ] ) )
		: number_format_i18n( $from_prices[ (int) $term_id ], 2 );
	/* translators: %s: formatted minimum price */
	return sprintf( __( 'from %s', 'chilly-premium-ui' ), $price );
}

/** Flag SVG from theme assets when the slug is a 2-letter code, else ''. */
function cpui_flag_url( $term ) {
	$slug = is_object( $term ) ? $term->slug : (string) $term;
	if ( preg_match( '/^[a-z]{2}$/', $slug ) ) {
		return cpui_theme_asset_url( 'assets/flags/' . $slug . '.svg' );
	}
	return '';
}

/**
 * Product attribute map: lower-cased attribute label => value string.
 * Works for global (pa_*) and custom attributes alike.
 *
 * @param WC_Product $product
 * @return array<string,string>
 */
function cpui_product_attributes( $product ) {
	$map = array();
	if ( ! $product || ! method_exists( $product, 'get_attributes' ) ) {
		return $map;
	}
	foreach ( $product->get_attributes() as $attribute ) {
		$name = '';
		if ( is_object( $attribute ) && method_exists( $attribute, 'get_name' ) ) {
			$name = $attribute->get_name();
			if ( 0 === strpos( $name, 'pa_' ) && function_exists( 'wc_attribute_label' ) ) {
				$name = wc_attribute_label( $name );
			}
		}
		if ( '' === $name ) {
			continue;
		}
		$value = '';
		if ( function_exists( 'wc_get_product_terms' ) && is_object( $attribute )
			&& method_exists( $attribute, 'is_taxonomy' ) && $attribute->is_taxonomy() ) {
			$terms = wc_get_product_terms(
				$product->get_id(),
				$attribute->get_name(),
				array( 'fields' => 'names' )
			);
			$value = is_array( $terms ) ? implode( ', ', $terms ) : '';
		} elseif ( is_object( $attribute ) && method_exists( $attribute, 'get_options' ) ) {
			$options = $attribute->get_options();
			$value   = is_array( $options ) ? implode( ', ', array_map( 'strval', $options ) ) : '';
		}
		if ( '' !== trim( $value ) ) {
			$map[ strtolower( $name ) ] = trim( $value );
		}
	}
	return $map;
}

/**
 * Find a plan fact (data / validity / hotspot / ip / network) from
 * product attributes first, then a conservative name pattern.
 * Returns '' when unknown — callers must say so honestly rather
 * than inventing a value.
 *
 * @param WC_Product $product
 * @param string[]   $keys    Attribute-label substrings to look for.
 * @param string     $pattern Optional regex fallback on the product name.
 */
function cpui_plan_fact( $product, $keys, $pattern = '' ) {
	$attrs = cpui_product_attributes( $product );
	foreach ( $attrs as $label => $value ) {
		foreach ( $keys as $key ) {
			// Short keys (ip, gb) must match as whole words so e.g.
			// "description" or "shipping" never counts as an IP fact.
			$hit = strlen( $key ) <= 2
				? (bool) preg_match( '/\b' . preg_quote( $key, '/' ) . '\b/', $label )
				: false !== strpos( $label, $key );
			if ( $hit ) {
				return $value;
			}
		}
	}
	if ( '' !== $pattern && preg_match( $pattern, $product->get_name(), $m ) ) {
		return trim( $m[0] );
	}
	return '';
}

/** Amount token regex fragment, e.g. "10 GB" / "500 MB". */
function cpui_amount_pattern() {
	return '\d+(?:\.\d+)?\s*(?:GB|MB|TB)';
}

/**
 * ALP-58: classify plan data terms honestly.
 *
 * fixed     — a real non-daily amount and no data-context "unlimited"
 *             (hard stop; never unlimited/FUP wording).
 * unlimited — data-context "unlimited" only: "unlimited validity /
 *             speed / hotspot" and "not unlimited" do not count, and a
 *             daily/high-speed amount beside it is the allowance
 *             before the fair-use cap, not a fixed total.
 * unknown   — anything else (garbage label, daily amount alone, FUP
 *             alone, zero amount): say "not stated", never invent.
 *
 * @return string fixed|unlimited|unknown
 */
function cpui_plan_classify( $data_label ) {
	$s = strtolower( trim( (string) $data_label ) );
	if ( '' === $s ) {
		return 'unknown';
	}
	// Strip non-data "unlimited" phrases before looking for the real one.
	$stripped = preg_replace(
		'/\b(?:not|no|non[-\s]?)\s*unlimited\b|\bunlimited\s+(?:validity|duration|period|days?|speed|hotspot|tethering|devices?|countries|destinations)\b|\b(?:validity|duration|period)\s*(?:is\s*)?unlimited\b/',
		' ',
		$s
	);
	if ( preg_match( '/\bunlimited\b/', $stripped ) ) {
		return 'unlimited';
	}
	if ( preg_match_all( '/(' . cpui_amount_pattern() . ')(\s*(?:\/\s*day|per\s+day|daily))?/i', $s, $m, PREG_SET_ORDER ) ) {
		foreach ( $m as $hit ) {
			$is_daily = ! empty( $hit[2] );
			if ( ! $is_daily && (float) $hit[1] > 0 ) {
				return 'fixed';
			}
		}
	}
	return 'unknown';
}

/** Daily allowance token from free text, e.g. "1 GB/day", or ''. */
function cpui_extract_daily_allowance( $text ) {
	$text = (string) $text;
	if ( preg_match( '/(' . cpui_amount_pattern() . ')\s*(?:\/\s*day|per\s+day|daily)\b/i', $text, $m ) ) {
		return preg_replace( '/\s+/', ' ', trim( $m[1] ) ) . '/day';
	}
	if ( preg_match( '/daily(?:\s+allowance|\s+data)?[^0-9]{0,20}(' . cpui_amount_pattern() . ')/i', $text, $m ) ) {
		return preg_replace( '/\s+/', ' ', trim( $m[1] ) ) . '/day';
	}
	return '';
}

/**
 * Fair-use speed from free text, only in FUP/throttle/fair-use/reduced/
 * cap context — a bare line speed ("Unlimited 100 Mbps") is NOT a cap.
 */
function cpui_extract_fup_speed( $text ) {
	$text  = (string) $text;
	$speed = '(\d+(?:\.\d+)?\s*(?:kbps|mbps))';
	$ctx   = '(?:fup|fair[-\s]?use|throttl\w*|reduced|cap(?:ped)?|then)';
	if ( preg_match( '/' . $ctx . '[^0-9]{0,40}' . $speed . '/i', $text, $m ) ) {
		return preg_replace( '/\s+/', ' ', trim( $m[1] ) );
	}
	if ( preg_match( '/' . $speed . '[^a-z0-9]{0,20}' . $ctx . '/i', $text, $m ) ) {
		return preg_replace( '/\s+/', ' ', trim( $m[1] ) );
	}
	return '';
}

/**
 * Data allowance label, e.g. "10 GB" / "Unlimited", or '' (unknown).
 * Daily-allowance / FUP / validity attributes are never consumed as
 * the data allowance (that mislabelled unlimited plans as fixed).
 */
function cpui_plan_data( $product ) {
	foreach ( cpui_product_attributes( $product ) as $label => $value ) {
		if ( preg_match( '/daily|fup|fair|throttl|speed|validity|duration/', $label ) ) {
			continue;
		}
		if ( preg_match( '/data|allowance|volume|\bgb\b/', $label ) ) {
			return $value;
		}
	}
	$name  = $product->get_name();
	$class = cpui_plan_classify( $name );
	if ( 'unlimited' === $class ) {
		return 'Unlimited';
	}
	if ( 'fixed' === $class
		&& preg_match( '/(' . cpui_amount_pattern() . ')(?!\s*(?:\/\s*day|per\s+day|daily))/i', $name, $m ) ) {
		return preg_replace( '/\s+/', ' ', trim( $m[1] ) );
	}
	return '';
}

/** Validity label, e.g. "30 days", or ''. */
function cpui_plan_validity( $product ) {
	$value = cpui_plan_fact(
		$product,
		array( 'validity', 'duration', 'days', 'period' ),
		'/(\d+)\s*(?:days?|d)\b/i'
	);
	if ( '' !== $value && preg_match( '/^\d+$/', $value ) ) {
		/* translators: %s: number of days */
		$value = sprintf( __( '%s days', 'chilly-premium-ui' ), $value );
	}
	return $value;
}

/** Fair-use (FUP) speed label, e.g. "512 kbps", or '' when not stated. */
function cpui_plan_fup_speed( $product ) {
	foreach ( cpui_product_attributes( $product ) as $label => $value ) {
		$fup_keys = array( 'fup', 'fair use', 'fair-use', 'throttle', 'speed cap' );
		$is_fup   = false;
		foreach ( $fup_keys as $fup_key ) {
			if ( false !== strpos( $label, $fup_key ) ) {
				$is_fup = true;
				break;
			}
		}
		if ( $is_fup ) {
			if ( preg_match( '/(\d+(?:\.\d+)?\s*(?:kbps|mbps))/i', $value, $m ) ) {
				return preg_replace( '/\s+/', ' ', trim( $m[1] ) );
			}
			return ''; // Attribute present but no speed stated: honest unknown.
		}
	}
	return cpui_extract_fup_speed( $product->get_name() );
}

/** Daily allowance label, e.g. "1 GB/day", or '' when not stated. */
function cpui_plan_daily_allowance( $product ) {
	foreach ( cpui_product_attributes( $product ) as $label => $value ) {
		if ( preg_match( '/daily|per\s*day/', $label ) ) {
			$found = cpui_extract_daily_allowance( $value . ' /day' );
			return $found; // No amount stated: honest unknown, never the raw label.
		}
	}
	return cpui_extract_daily_allowance( $product->get_name() );
}

/**
 * US-002 / ALP-58: honest plan-terms notice, shown on every purchase
 * surface before checkout. Fixed = hard stop (or stated reduced speed
 * after the allowance) with no unlimited wording; unlimited = daily allowance + fair-use cap, or explicit
 * "not stated" for whichever fact is missing (never bare "Unlimited",
 * never an invented daily allowance); unknown = not stated.
 */
function cpui_plan_terms_notice( $data_label, $fup_speed_label = '', $daily_allowance = '' ) {
	return cpui_plan_terms_for_class(
		cpui_plan_classify( $data_label ),
		$fup_speed_label,
		$daily_allowance
	);
}

/** Terms notice for an already-classified plan (fixed|unlimited|unknown). */
function cpui_plan_terms_for_class( $class, $fup_speed_label = '', $daily_allowance = '' ) {
	$fup_speed_label = trim( (string) $fup_speed_label );
	$daily_allowance = trim( (string) $daily_allowance );
	if ( 'unknown' === $class ) {
		return __( 'Data terms not stated — check plan details before checkout.', 'chilly-premium-ui' );
	}
	if ( 'fixed' === $class ) {
		if ( '' !== $fup_speed_label ) {
			/* translators: %s: reduced speed after the fixed allowance */
			return sprintf(
				__( 'Fixed allowance, then reduced speed %s until validity ends.', 'chilly-premium-ui' ),
				$fup_speed_label
			);
		}
		return __( 'Hard stop when the data allowance or validity ends.', 'chilly-premium-ui' );
	}
	if ( '' !== $fup_speed_label && '' !== $daily_allowance ) {
		/* translators: 1: daily allowance, 2: fair-use speed cap */
		return sprintf(
			__( 'Unlimited with daily allowance %1$s, then fair-use speed cap %2$s for the rest of the day.', 'chilly-premium-ui' ),
			$daily_allowance,
			$fup_speed_label
		);
	}
	if ( '' !== $fup_speed_label ) {
		/* translators: %s: fair-use speed cap */
		return sprintf(
			__( 'Unlimited with fair-use speed cap %s; daily allowance not stated in plan details.', 'chilly-premium-ui' ),
			$fup_speed_label
		);
	}
	if ( '' !== $daily_allowance ) {
		/* translators: %s: daily allowance */
		return sprintf(
			__( 'Unlimited with daily allowance %s, then fair-use speed not stated in plan details; check before checkout.', 'chilly-premium-ui' ),
			$daily_allowance
		);
	}
	return __( 'Unlimited — daily allowance and fair-use speed not stated in plan details; check before checkout.', 'chilly-premium-ui' );
}

/**
 * Terms bundle for a product: display data label + notice + class.
 * Attribute data wins; a daily amount stored as "Data" beside an
 * unlimited name is the daily allowance, not a fixed total.
 *
 * @return array{data:string,terms:string,class:string}
 */
function cpui_plan_terms_for_product( $product ) {
	$data  = cpui_plan_data( $product );
	$daily = cpui_plan_daily_allowance( $product );
	if ( 'unknown' === cpui_plan_classify( $data ) ) {
		$name_class = cpui_plan_classify( $product->get_name() );
		if ( 'unlimited' === $name_class ) {
			if ( '' === $daily ) {
				$daily = cpui_extract_daily_allowance( $data . ' /day' );
			}
			$data = 'Unlimited';
		} elseif ( 'fixed' === $name_class
			&& preg_match( '/(' . cpui_amount_pattern() . ')(?!\s*(?:\/\s*day|per\s+day|daily))/i', $product->get_name(), $m ) ) {
			$data = preg_replace( '/\s+/', ' ', trim( $m[1] ) );
		}
	}
	$class = cpui_plan_classify( $data );
	$fup = cpui_plan_fup_speed( $product );
	return array(
		'data'  => 'unknown' === $class ? '' : $data,
		'terms' => cpui_plan_terms_notice( $data, $fup, $daily ),
		'class' => $class,
		'fup'   => $fup,
		'daily' => $daily,
	);
}

/** Escaped terms element for a product (all purchase surfaces). */
function cpui_plan_terms_html( $product ) {
	if ( ! $product || ! method_exists( $product, 'get_name' ) ) {
		return '';
	}
	$bundle = cpui_plan_terms_for_product( $product );
	return '<p class="cpui-plan-terms" data-cpui-plan-class="' . esc_attr( $bundle['class'] ) . '">'
		. esc_html( $bundle['terms'] ) . '</p>';
}

/**
 * Inject honest terms into destination radio/plan cards rendered by
 * other surfaces as data-plan-type="fixed|unlimited|regional" markup
 * (optional data-daily / data-fup attributes carry the stated facts;
 * absent facts stay "not stated"). Idempotent via data-cpui-terms.
 */
function cpui_inject_plan_terms( $content ) {
	if ( ! is_string( $content ) || false === strpos( $content, 'data-plan-type' ) ) {
		return $content;
	}
	return preg_replace_callback(
		'/<[^>]+data-plan-type="([^"]*)"[^>]*>/',
		function ( $m ) {
			$tag = $m[0];
			if ( false !== strpos( $tag, 'data-cpui-terms' ) ) {
				return $tag;
			}
			$attr = function ( $name ) use ( $tag ) {
				return preg_match( '/' . $name . '="([^"]*)"/', $tag, $a )
					? html_entity_decode( $a[1], ENT_QUOTES, 'UTF-8' ) : '';
			};
			$type  = strtolower( trim( $m[1] ) );
			$class = in_array( $type, array( 'fixed', 'unlimited' ), true ) ? $type : 'unknown';
			$terms = cpui_plan_terms_for_class( $class, $attr( 'data-fup' ), $attr( 'data-daily' ) );
			$tag   = preg_replace( '/>$/', ' data-cpui-terms="1">', $tag );
			return $tag . '<p class="cpui-plan-terms">' . esc_html( $terms ) . '</p>';
		},
		$content
	);
}

/** Terms summary for every cart item (checkout/cart surfaces). */
function cpui_cart_terms_html() {
	if ( ! function_exists( 'WC' ) || ! WC() || ! WC()->cart || WC()->cart->is_empty() ) {
		return '';
	}
	$items = '';
	foreach ( WC()->cart->get_cart() as $cart_item ) {
		$product = isset( $cart_item['data'] ) ? $cart_item['data'] : null;
		if ( $product ) {
			$items .= '<li><strong>' . esc_html( $product->get_name() ) . '</strong> '
				. esc_html( cpui_plan_terms_for_product( $product )['terms'] ) . '</li>';
		}
	}
	if ( '' === $items ) {
		return '';
	}
	return '<div class="cpui cpui-checkout-terms"><h3>'
		. esc_html__( 'Plan data terms', 'chilly-premium-ui' )
		. '</h3><ul class="cpui-plan-terms-list">' . $items . '</ul></div>';
}

/*
 * ALP-58 purchase-surface wiring (plugin hooks only; theme untouched):
 * destination/shop loop + block add-to-cart cards, single product,
 * cart item names, classic checkout review, block cart/checkout.
 * Store API field carries the same terms to block-checkout clients.
 */
if ( function_exists( 'add_action' ) && function_exists( 'add_filter' ) ) {
	add_action(
		'woocommerce_after_shop_loop_item_title',
		function () {
			global $product;
			echo cpui_plan_terms_html( $product ); // phpcs:ignore WordPress.Security.EscapeOutput -- escaped in helper.
		},
		6
	);
	add_action(
		'woocommerce_single_product_summary',
		function () {
			global $product;
			echo cpui_plan_terms_html( $product ); // phpcs:ignore WordPress.Security.EscapeOutput -- escaped in helper.
		},
		25
	);
	add_filter(
		'woocommerce_cart_item_name',
		function ( $name, $cart_item ) {
			if ( function_exists( 'is_checkout' ) && is_checkout() ) {
				return $name; // Classic checkout gets the review summary below.
			}
			$product = isset( $cart_item['data'] ) ? $cart_item['data'] : null;
			return $product ? $name . cpui_plan_terms_html( $product ) : $name;
		},
		10,
		2
	);
	add_action(
		'woocommerce_review_order_before_payment',
		function () {
			echo cpui_cart_terms_html(); // phpcs:ignore WordPress.Security.EscapeOutput -- escaped in helper.
		}
	);
	// Store API cart payload: registered cart-item extension, so block
	// checkout/headless clients receive the same terms under
	// items[].extensions.chilly-premium-ui (a plain filter on the cart
	// item array is dropped by the Store API schema).
	add_action(
		'woocommerce_blocks_loaded',
		function () {
			if ( ! function_exists( 'woocommerce_store_api_register_endpoint_data' )
				|| ! class_exists( 'Automattic\WooCommerce\StoreApi\Schemas\V1\CartItemSchema' ) ) {
				return;
			}
			woocommerce_store_api_register_endpoint_data(
				array(
					'endpoint'        => Automattic\WooCommerce\StoreApi\Schemas\V1\CartItemSchema::IDENTIFIER,
					'namespace'       => 'chilly-premium-ui',
					'data_callback'   => function ( $cart_item ) {
						$product = isset( $cart_item['data'] ) ? $cart_item['data'] : null;
						if ( ! $product ) {
							return array(
								'cpui_plan_terms' => '',
								'cpui_plan_class' => 'unknown',
							);
						}
						$bundle = cpui_plan_terms_for_product( $product );
						return array(
							'cpui_plan_terms' => $bundle['terms'],
							'cpui_plan_class' => $bundle['class'],
						);
					},
					'schema_callback' => function () {
						return array(
							'cpui_plan_terms' => array(
								'description' => __( 'Honest plan data terms (hard stop / fair-use cap / not stated).', 'chilly-premium-ui' ),
								'type'        => 'string',
								'readonly'    => true,
							),
							'cpui_plan_class' => array(
								'description' => __( 'Plan class: fixed, unlimited or unknown.', 'chilly-premium-ui' ),
								'type'        => 'string',
								'readonly'    => true,
							),
						);
					},
					'schema_type'     => ARRAY_A,
				)
			);
		}
	);
	add_filter(
		'render_block',
		function ( $content, $block ) {
			$block_name = isset( $block['blockName'] ) ? $block['blockName'] : '';
			if ( 'woocommerce/checkout' === $block_name || 'woocommerce/cart' === $block_name ) {
				return cpui_cart_terms_html() . $content;
			}
			if ( 'woocommerce/add-to-cart-button' === $block_name
				&& function_exists( 'wc_get_product' ) && function_exists( 'get_the_ID' ) ) {
				$id = 0;
				if ( ! empty( $block['attrs']['productId'] ) ) {
					$id = (int) $block['attrs']['productId'];
				} elseif ( ! empty( $block['context']['postId'] ) ) {
					$id = (int) $block['context']['postId'];
				} elseif ( 'product' === get_post_type() ) {
					$id = (int) get_the_ID();
				}
				// Single-product page already shows terms in the summary.
				if ( $id && ! ( function_exists( 'is_product' ) && is_product() && get_queried_object_id() === $id ) ) {
					$product = wc_get_product( $id );
					if ( $product ) {
						return cpui_plan_terms_html( $product ) . $content;
					}
				}
			}
			return $content;
		},
		10,
		2
	);
	// ALP-58 staging TEST drafts (see cpui_seed_test_plan_drafts).
	add_filter( 'the_content', 'cpui_inject_plan_terms', 20 );
	add_action( 'init', 'cpui_seed_test_plan_drafts', 20 );
	add_shortcode( 'cpui_test_plan_terms', 'cpui_test_plan_terms_shortcode' );
}

/** ALP-58 TEST fixture cards: unlimited stated/unknown, fixed, unknown. */
function cpui_test_plan_terms_shortcode() {
	$cards = array(
		array( 'unlimited', '1 GB/day', '512 kbps', 'TEST Unlimited stated', 'Unlimited' ),
		array( 'unlimited', '', '', 'TEST Unlimited unknown meta', 'Unlimited' ),
		array( 'fixed', '', '', 'TEST Fixed', '10 GB' ),
		array( 'fixed', '', '512 kbps', 'TEST Fixed then throttled', '10 GB' ),
		array( 'unknown', '', '', 'TEST Unknown', '' ),
	);
	$html = '<div class="cpui cpui-test-plan-terms">';
	foreach ( $cards as $c ) {
		// data-cpui-terms: terms already rendered below; injector skips.
		$html .= '<div data-cpui-terms="1" data-plan-type="' . esc_attr( $c[0] ) . '"'
			. ( '' !== $c[1] ? ' data-daily="' . esc_attr( $c[1] ) . '"' : '' )
			. ( '' !== $c[2] ? ' data-fup="' . esc_attr( $c[2] ) . '"' : '' )
			. '><strong>' . esc_html( $c[3] ) . '</strong>'
			. '<p class="cpui-plan-terms">' . esc_html( cpui_plan_terms_notice( $c[4], $c[2], $c[1] ) ) . '</p></div>';
	}
	return $html . '</div>';
}

/**
 * Seed clearly-marked TEST draft plans so QA can verify unlimited vs
 * fixed disclosure. Staging host test.blackbyte.net ONLY (siteurl, not
 * the Host header — live chilly.red can never trigger this), draft +
 * hidden + no price (not purchasable), idempotent by SKU, once only.
 */
function cpui_seed_test_plan_drafts() {
	if ( ! function_exists( 'wc_get_product_id_by_sku' ) || ! class_exists( 'WC_Product_Simple' ) ) {
		return;
	}
	$host = function_exists( 'wp_parse_url' )
		? wp_parse_url( get_option( 'siteurl' ), PHP_URL_HOST )
		: '';
	if ( 'test.blackbyte.net' !== $host || get_option( 'cpui_test_plan_drafts_seeded_v2' ) ) {
		return;
	}
	$defs = array(
		array(
			'sku'   => 'cpui-test-unlimited-draft',
			'name'  => 'TEST DRAFT Unlimited 1 GB/day then 512 kbps — do not buy',
			'attrs' => array(
				'Data'            => 'Unlimited',
				'Daily allowance' => '1 GB/day',
				'FUP speed'       => '512 kbps',
			),
		),
		array(
			'sku'   => 'cpui-test-fixed-draft',
			'name'  => 'TEST DRAFT Fixed 10 GB — do not buy',
			'attrs' => array( 'Data' => '10 GB' ),
		),
		array(
			'sku'   => 'cpui-test-unknown-draft',
			'name'  => 'TEST DRAFT Unknown terms — do not buy',
			'attrs' => array(),
		),
	);
	foreach ( $defs as $def ) {
		if ( wc_get_product_id_by_sku( $def['sku'] ) ) {
			continue;
		}
		$product = new WC_Product_Simple();
		$product->set_name( $def['name'] );
		$product->set_sku( $def['sku'] );
		$product->set_status( 'draft' );
		$product->set_catalog_visibility( 'hidden' );
		$product->set_virtual( true );
		// Deliberately no price: draft TEST plans are never purchasable.
		$attributes = array();
		foreach ( $def['attrs'] as $label => $value ) {
			$attribute = new WC_Product_Attribute();
			$attribute->set_name( $label );
			$attribute->set_options( array( $value ) );
			$attribute->set_visible( true );
			$attributes[] = $attribute;
		}
		$product->set_attributes( $attributes );
		$product->save();
	}
	// ALP-58 reopen: guest-verifiable TEST terms surface (catalog has no
	// unlimited product yet). Staging-only page, clearly labelled, no
	// price/order path; terms rendered by shortcode so kses cannot strip data-plan-type.
	if ( function_exists( 'get_page_by_path' ) && function_exists( 'wp_insert_post' )
		&& ! get_page_by_path( 'cpui-test-plan-terms' ) ) {
		wp_insert_post( array(
			'post_title'   => 'TEST plan terms — do not buy',
			'post_name'    => 'cpui-test-plan-terms',
			'post_status'  => 'publish',
			'post_type'    => 'page',
			'post_content' => '[cpui_test_plan_terms]',
		) );
	}
	update_option( 'cpui_test_plan_drafts_seeded_v2', 1 );
}

/**
 * Published products, optionally within a category slug.
 *
 * @return WC_Product[]
 */
function cpui_products( $category_slug = '', $limit = 12, $orderby = 'popularity' ) {
	if ( ! cpui_has_woo() ) {
		return array();
	}
	$args = array(
		'status'  => 'publish',
		'limit'   => $limit,
		'orderby' => $orderby,
		'order'   => 'DESC',
	);
	if ( '' !== $category_slug ) {
		$args['category'] = array( $category_slug );
	}
	$products = function_exists( 'wc_get_products' ) ? wc_get_products( $args ) : array();
	return is_array( $products ) ? $products : array();
}

/** One plan card (used by home, destination_plans, ip_hotspot). */
function cpui_plan_card( $product ) {
	$bundle   = cpui_plan_terms_for_product( $product );
	$data     = $bundle['data'];
	$validity = cpui_plan_validity( $product );
	$cats     = function_exists( 'wc_get_product_category_list' )
		? wp_strip_all_tags( wc_get_product_category_list( $product->get_id(), ', ' ) )
		: '';

	$html  = '<article class="cpui-card cpui-plan-card">';
	$html .= '<h3 class="cpui-plan-name"><a href="' . esc_url( $product->get_permalink() ) . '">'
		. esc_html( $product->get_name() ) . '</a></h3>';
	if ( '' !== $cats ) {
		$html .= '<p class="cpui-plan-cat">' . esc_html( $cats ) . '</p>';
	}
	$html .= '<ul class="cpui-plan-facts">';
	$html .= '<li><span>' . esc_html__( 'Data', 'chilly-premium-ui' ) . '</span><strong>'
		. esc_html( '' !== $data ? $data : __( 'See plan details', 'chilly-premium-ui' ) ) . '</strong></li>';
	$html .= '<li><span>' . esc_html__( 'Validity', 'chilly-premium-ui' ) . '</span><strong>'
		. esc_html( '' !== $validity ? $validity : __( 'See plan details', 'chilly-premium-ui' ) ) . '</strong></li>';
	$html .= '</ul>';
	// US-002/ALP-58: honest unlimited/FUP/hard-stop terms before checkout.
	$terms = cpui_plan_terms_notice( $data, $bundle['fup'], $bundle['daily'] );
	$html .= '<p class="cpui-plan-terms" data-cpui-plan-class="' . esc_attr( $bundle['class'] ) . '">'
		. esc_html( $terms ) . '</p>';
	$html .= '<p class="cpui-plan-price">' . wp_kses_post( $product->get_price_html() ) . '</p>';
	$html .= '<div class="cpui-plan-actions">';
	if ( $product->is_purchasable() && $product->is_in_stock() ) {
		// Plain WooCommerce add-to-cart link only — no order is placed here.
		$html .= '<a class="cpui-btn cpui-btn-primary" href="' . esc_url( $product->add_to_cart_url() ) . '">'
			. esc_html__( 'Add to cart', 'chilly-premium-ui' ) . '</a>';
	}
	$html .= '<a class="cpui-btn cpui-btn-ghost" href="' . esc_url( $product->get_permalink() ) . '">'
		. esc_html__( 'View plan', 'chilly-premium-ui' ) . '</a>';
	$html .= '</div></article>';
	return $html;
}

/**
 * ALP-60/US-001: side-by-side plan comparison, derived live from the
 * published WooCommerce products passed in (create/delete propagates;
 * nothing hardcoded). Sorted by price ascending. Every fact comes from
 * product attributes/name via the ALP-58 helpers; a missing fact says
 * "Not stated" — never a fabricated network/IP/hotspot/price claim.
 * Daily-unlimited rows state daily allowance + fair-use speed, or
 * "not stated" for whichever is missing.
 */
function cpui_compare_table_html( $products ) {
	if ( ! is_array( $products ) || ! $products ) {
		return '';
	}
	$rows = array_values( $products );
	usort(
		$rows,
		function ( $a, $b ) {
			return (float) $a->get_price() <=> (float) $b->get_price();
		}
	);
	$not_stated = __( 'Not stated', 'chilly-premium-ui' );
	$cell       = function ( $label, $value ) use ( $not_stated ) {
		$value = trim( (string) $value );
		return '<td data-label="' . esc_attr( $label ) . '">'
			. esc_html( '' !== $value ? $value : $not_stated ) . '</td>';
	};
	$cols = array(
		__( 'Plan', 'chilly-premium-ui' ),
		__( 'Type', 'chilly-premium-ui' ),
		__( 'Data', 'chilly-premium-ui' ),
		__( 'Validity', 'chilly-premium-ui' ),
		__( 'Network', 'chilly-premium-ui' ),
		__( 'IP country', 'chilly-premium-ui' ),
		__( 'Hotspot', 'chilly-premium-ui' ),
		__( 'Price', 'chilly-premium-ui' ),
	);
	$html  = '<section class="cpui cpui-compare" aria-label="'
		. esc_attr__( 'Compare plans', 'chilly-premium-ui' ) . '">';
	$html .= '<h2>' . esc_html__( 'Compare plans', 'chilly-premium-ui' ) . '</h2>';
	$html .= '<div class="cpui-compare-scroll"><table class="cpui-table cpui-table-cards"><thead><tr>';
	foreach ( $cols as $col ) {
		$html .= '<th scope="col">' . esc_html( $col ) . '</th>';
	}
	$html .= '</tr></thead><tbody>';
	foreach ( $rows as $product ) {
		$bundle = cpui_plan_terms_for_product( $product );
		$type   = 'unlimited' === $bundle['class']
			? __( 'Daily unlimited', 'chilly-premium-ui' )
			: ( 'fixed' === $bundle['class']
				? __( 'Fixed', 'chilly-premium-ui' ) : $not_stated );
		$data = $bundle['data'];
		if ( 'unlimited' === $bundle['class'] ) {
			$data .= ' (' . sprintf(
				/* translators: 1: daily allowance or not stated, 2: fair-use speed or not stated */
				__( 'daily allowance %1$s, fair-use speed %2$s', 'chilly-premium-ui' ),
				'' !== $bundle['daily'] ? $bundle['daily'] : $not_stated,
				'' !== $bundle['fup'] ? $bundle['fup'] : $not_stated
			) . ')';
		}
		$html .= '<tr>';
		$html .= '<td data-label="' . esc_attr( $cols[0] ) . '"><a href="'
			. esc_url( $product->get_permalink() ) . '">'
			. esc_html( $product->get_name() ) . '</a></td>';
		$html .= $cell( $cols[1], $type );
		$html .= $cell( $cols[2], $data );
		$html .= $cell( $cols[3], cpui_plan_validity( $product ) );
		$html .= $cell( $cols[4], cpui_plan_fact( $product, array( 'network', 'carrier', 'operator' ) ) );
		$html .= $cell( $cols[5], cpui_plan_fact( $product, array( 'ip country', 'ip location', 'ip' ) ) );
		$html .= $cell( $cols[6], cpui_plan_fact( $product, array( 'hotspot', 'tethering' ) ) );
		$price = $product->get_price_html();
		$html .= '<td data-label="' . esc_attr( $cols[7] ) . '">'
			. ( '' !== trim( wp_strip_all_tags( $price ) )
				? wp_kses_post( $price ) : esc_html( $not_stated ) )
			. '</td>';
		$html .= '</tr>';
	}
	$html .= '</tbody></table></div></section>';
	return $html;
}

function cpui_destination_aliases( $term ) {
	$map = array(
		'united-arab-emirates' => 'uae emirates',
		'united-states'        => 'usa us america',
		'united-kingdom'       => 'uk britain england',
		'india'                => 'india bharat',
	);
	return $map[ $term->slug ] ?? '';
}
/** One destination card (category name, plan count, from-price). */
function cpui_destination_card( $term, $from_prices = null ) {
	$flag       = cpui_flag_url( $term );
	$from_price = cpui_from_price_label( $term->term_id, $from_prices );
	$link       = get_term_link( $term );
	$link       = is_wp_error( $link ) ? home_url( '/destinations/' ) : $link;

	$html  = '<article class="cpui-card cpui-dest-card" data-cpui-name="' . esc_attr( strtolower( $term->name . ' ' . $term->slug . ' ' . cpui_destination_aliases( $term ) ) ) . '">';
	$html .= '<a class="cpui-dest-link" href="' . esc_url( $link ) . '">';
	if ( '' !== $flag ) {
		$html .= '<img class="cpui-dest-flag" src="' . esc_url( $flag ) . '" alt="" width="40" height="30" loading="lazy" />';
	} else {
		$html .= '<span class="cpui-dest-initial" aria-hidden="true">'
			. esc_html( strtoupper( function_exists( 'mb_substr' ) ? mb_substr( $term->name, 0, 1 ) : substr( $term->name, 0, 1 ) ) ) . '</span>';
	}
	$html .= '<span class="cpui-dest-name">' . esc_html( $term->name ) . '</span>';
	$html .= '<span class="cpui-dest-meta">';
	/* translators: %d: number of plans */
	$html .= esc_html( sprintf( _n( '%d plan', '%d plans', (int) $term->count, 'chilly-premium-ui' ), (int) $term->count ) );
	if ( '' !== $from_price ) {
		$html .= ' · ' . esc_html( $from_price );
	}
	$html .= '</span></a></article>';
	return $html;
}

/** Does the current user hold a role containing $needle (or manage_options)? */
function cpui_user_has_role_like( $needle ) {
	if ( ! is_user_logged_in() ) {
		return false;
	}
	if ( current_user_can( 'manage_options' ) ) {
		return true;
	}
	$user = wp_get_current_user();
	foreach ( (array) $user->roles as $role ) {
		if ( false !== stripos( $role, $needle ) ) {
			return true;
		}
	}
	return false;
}

/**
 * DEMO KPI card. $value/$delta are illustrative only and the card is
 * always labelled DEMO.
 */
function cpui_kpi_card( $label, $value, $delta = '' ) {
	$html  = '<div class="cpui-card cpui-kpi"><div class="cpui-kpi-top"><span class="cpui-kpi-label">'
		. esc_html( $label ) . '</span>' . cpui_demo_badge() . '</div>';
	$html .= '<div class="cpui-kpi-value">' . esc_html( $value ) . '</div>';
	if ( '' !== $delta ) {
		$html .= '<div class="cpui-kpi-delta">' . esc_html( $delta ) . '</div>';
	}
	return $html . '</div>';
}

/**
 * DEMO CSS bar chart. $rows: label => 0-100 percent.
 * Always labelled DEMO; values are illustrative, never live data.
 */
function cpui_bar_chart( $title, $rows ) {
	$html  = '<div class="cpui-card cpui-chart"><div class="cpui-kpi-top"><h3>' . esc_html( $title )
		. '</h3>' . cpui_demo_badge() . '</div>';
	foreach ( $rows as $label => $pct ) {
		$pct   = max( 0, min( 100, (int) $pct ) );
		$html .= '<div class="cpui-bar-row"><span class="cpui-bar-label">' . esc_html( $label ) . '</span>'
			. '<span class="cpui-bar-track"><span class="cpui-bar-fill" style="width:' . $pct . '%"></span></span>'
			. '<span class="cpui-bar-value">' . $pct . '%</span></div>';
	}
	return $html . '</div>';
}
