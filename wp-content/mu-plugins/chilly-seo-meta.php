<?php
/**
 * Plugin Name: Chilly SEO Meta (ALP-89)
 * Description: Emits the meta description and og/twitter image tags that
 *              no other component emits, derived from existing content.
 *              Standalone mu-plugin: auto-loads on deploy, no activation
 *              step, touches no theme or companion-plugin files.
 * Version:     1.0.1
 *
 * Legacy chilly-ui (host-only) already emits og:type/site_name/title/
 * description/url and twitter:card/title/description on every page, plus
 * a meta description on the front page only (probed 2026-12-18). This
 * plugin therefore emits ONLY the missing tags -- meta description off
 * the front page, og:image and twitter:image everywhere -- so no tag is
 * ever duplicated. Staging indexing settings are left exactly as found.
 * Dry-run guardrails unchanged: no supplier calls, no orders.
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/**
 * Trim derived text to a meta-description length on a word boundary.
 */
function chilly_seo_meta_trim( $text, $limit = 155 ) {
	$text = trim( preg_replace( '/\s+/', ' ', wp_strip_all_tags( (string) $text ) ) );
	if ( strlen( $text ) <= $limit ) {
		return $text;
	}
	$cut = substr( $text, 0, $limit );
	$pos = strrpos( $cut, ' ' );
	return rtrim( false === $pos ? $cut : substr( $cut, 0, $pos ), " \t\n\r\0\x0B.,;:" ) . '...';
}

/**
 * Description derived from existing content only -- no hardcoded
 * product data (no prices, destinations or plan terms).
 */
function chilly_seo_meta_description() {
	$description = '';

	if ( is_singular() ) {
		$post = get_queried_object();
		if ( $post instanceof WP_Post ) {
			if ( has_excerpt( $post ) ) {
				$description = get_the_excerpt( $post );
			} else {
				$description = strip_shortcodes( (string) $post->post_content );
			}
		}
	} elseif ( is_tax() || is_category() || is_tag() ) {
		$description = term_description();
	} elseif ( is_post_type_archive() ) {
		$description = get_the_archive_description();
	}

	$description = chilly_seo_meta_trim( $description );
	if ( strlen( $description ) >= 40 ) {
		return $description;
	}

	// Shortcode-only or empty pages: unique fallback from the page's own
	// title plus the site name, mirroring the existing og copy.
	$title = is_singular()
		? get_the_title( get_queried_object_id() )
		: get_the_archive_title();
	$title = trim( wp_strip_all_tags( (string) $title ) );
	$site  = get_bloginfo( 'name' );
	if ( '' === $title ) {
		$title = $site;
	}
	return chilly_seo_meta_trim(
		sprintf(
			/* translators: 1: page title, 2: site name. */
			__( '%1$s at %2$s: compare prepaid travel eSIM data plans by destination, price, validity and fair-use speed.', 'chilly-seo-meta' ),
			$title,
			$site
		)
	);
}

/**
 * Share image derived from existing media: featured image first, then
 * the custom logo, then the site icon. Absolute URL or empty string.
 */
function chilly_seo_meta_image() {
	if ( is_singular() ) {
		$thumb_id = get_post_thumbnail_id( get_queried_object_id() );
		if ( $thumb_id ) {
			$url = wp_get_attachment_image_url( $thumb_id, 'full' );
			if ( $url ) {
				return $url;
			}
		}
	}
	$logo_id = (int) get_theme_mod( 'custom_logo' );
	if ( $logo_id ) {
		$url = wp_get_attachment_image_url( $logo_id, 'full' );
		if ( $url ) {
			return $url;
		}
	}
	$icon = get_site_icon_url( 512 );
	if ( $icon ) {
		return $icon;
	}
	// Staging has no site icon/custom logo set; the existing brand
	// favicon legacy chilly-ui serves as the page icon is the share
	// image of last resort, only when the file is actually present.
	$favicon = WP_CONTENT_DIR . '/plugins/chilly-ui/chilly-red-favicon.png';
	return file_exists( $favicon )
		? content_url( 'plugins/chilly-ui/chilly-red-favicon.png' )
		: '';
}

function chilly_seo_meta_head() {
	if ( is_admin() || is_feed() || is_search() || is_404() ) {
		return;
	}

	// Legacy chilly-ui emits the front-page description; emitting ours
	// too would duplicate the tag.
	if ( ! is_front_page() ) {
		$description = apply_filters(
			'chilly_seo_meta_description',
			chilly_seo_meta_description()
		);
		if ( '' !== $description ) {
			echo '<meta name="description" content="'
				. esc_attr( $description ) . '">' . "\n";
		}
	}

	$image = apply_filters( 'chilly_seo_meta_image', chilly_seo_meta_image() );
	if ( '' !== $image ) {
		$alt = is_singular()
			? get_the_title( get_queried_object_id() )
			: get_bloginfo( 'name' );
		echo '<meta property="og:image" content="'
			. esc_url( $image ) . '">' . "\n";
		echo '<meta property="og:image:alt" content="'
			. esc_attr( $alt ) . '">' . "\n";
		echo '<meta name="twitter:image" content="'
			. esc_url( $image ) . '">' . "\n";
		echo '<meta name="twitter:image:alt" content="'
			. esc_attr( $alt ) . '">' . "\n";
	}
}
add_action( 'wp_head', 'chilly_seo_meta_head', 5 );
