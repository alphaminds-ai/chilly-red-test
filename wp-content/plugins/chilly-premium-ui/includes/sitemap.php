<?php
/**
 * ALP-87: XML sitemap chain.
 *
 * Staging (test.blackbyte.net) is intentionally noindex: the Reading
 * setting discourages search engines (blog_public = 0) and the physical
 * robots.txt carries "Disallow: /". WordPress core sitemaps default to
 * disabled when blog_public is 0, so /wp-sitemap.xml returned a clean
 * 404 HTML page and /sitemap.xml 301-redirected into that dead route.
 *
 * This file re-enables the core sitemap only. It deliberately does NOT
 * touch blog_public, the noindex meta, or robots.txt: staging stays
 * unindexed and disallowed until launch, while the sitemap chain itself
 * (index -> children -> listed URLs) works and is testable. On a public
 * site the filter is a no-op (core sitemaps are already enabled).
 *
 * Hardening: the users provider is removed (no author enumeration) and
 * transactional/private pages are kept out of the page sitemap.
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

// Late priority so a default-priority "disable" elsewhere cannot
// silently re-break the chain; registered at plugin load, before init,
// which is when core reads this filter.
add_filter( 'wp_sitemaps_enabled', '__return_true', 999 );

/**
 * Remove the users sitemap provider (author archive enumeration).
 *
 * @param WP_Sitemaps_Provider|false $provider Provider instance.
 * @param string                     $name     Provider name.
 * @return WP_Sitemaps_Provider|false
 */
function cpui_sitemap_remove_users_provider( $provider, $name ) {
	return 'users' === $name ? false : $provider;
}
add_filter( 'wp_sitemaps_add_provider', 'cpui_sitemap_remove_users_provider', 10, 2 );

/**
 * Exclude attachment pages (they redirect to the file/parent).
 *
 * @param array $post_types Post type objects keyed by name.
 * @return array
 */
function cpui_sitemap_post_types( $post_types ) {
	unset( $post_types['attachment'] );
	return $post_types;
}
add_filter( 'wp_sitemaps_post_types', 'cpui_sitemap_post_types' );

/**
 * Exclude transactional/private pages from the page sitemap: cart,
 * checkout and my-account (WooCommerce page IDs when available, slug
 * fallback) plus the admin-analytics gate page. These must never be
 * advertised to crawlers and do not return a plain 200 for guests.
 * Also exclude redirect-only pages (QV 2026-12-18 09:20): shop
 * (302 -> /all-destinations/), affiliate (301 -> /my-account/affiliate/,
 * a private account area) and esim-for-hotspot (302 -> /local-ip/).
 * Listed locs must be canonical direct-200 URLs; the redirect targets
 * that are public are already listed under their own slugs.
 *
 * @param array  $args      Query args for the sitemap posts query.
 * @param string $post_type Post type being queried.
 * @return array
 */
function cpui_sitemap_posts_query_args( $args, $post_type ) {
	if ( 'page' !== $post_type ) {
		return $args;
	}
	$exclude = array();
	if ( function_exists( 'wc_get_page_id' ) ) {
		foreach ( array( 'cart', 'checkout', 'myaccount', 'shop' ) as $key ) {
			$id = (int) wc_get_page_id( $key );
			if ( $id > 0 ) {
				$exclude[] = $id;
			}
		}
	}
	foreach ( array( 'cart', 'checkout', 'my-account', 'admin-analytics', 'my-esims', 'supplier-ops', 'cpui-test-plan-terms', 'shop', 'affiliate', 'esim-for-hotspot' ) as $slug ) {
		$page = get_page_by_path( $slug );
		if ( $page ) {
			$exclude[] = (int) $page->ID;
		}
	}
	$exclude = array_merge( $exclude, cpui_sitemap_duplicate_page_ids() );
	if ( $exclude ) {
		$existing          = isset( $args['post__not_in'] ) ? (array) $args['post__not_in'] : array();
		$args['post__not_in'] = array_values( array_unique( array_merge( $existing, $exclude ) ) );
	}
	return $args;
}
add_filter( 'wp_sitemaps_posts_query_args', 'cpui_sitemap_posts_query_args', 10, 2 );

/**
 * IDs of duplicate landing pages: slug "<base>-2" where a published
 * page "<base>" also exists (ALP-84 seed duplicates). The duplicates
 * are shadowed by legacy routing (some 404) and are duplicate content;
 * the base page stays listed. Live smoke 2026-12-18: esim-for-whatsapp-2,
 * esim-for-business-2 and esim-for-hajj-umrah-2 were listed but 404.
 *
 * @return int[]
 */
function cpui_sitemap_duplicate_page_ids() {
	$pages = get_posts(
		array(
			'post_type'      => 'page',
			'post_status'    => 'publish',
			'posts_per_page' => -1,
			'fields'         => 'ids',
			'no_found_rows'  => true,
		)
	);
	$by_slug = array();
	foreach ( $pages as $id ) {
		$by_slug[ get_post_field( 'post_name', $id ) ][] = (int) $id;
	}
	$duplicates = array();
	foreach ( $by_slug as $slug => $ids ) {
		if ( preg_match( '/^(.+)-2$/', $slug, $m ) && isset( $by_slug[ $m[1] ] ) ) {
			$duplicates = array_merge( $duplicates, $ids );
		}
	}
	return $duplicates;
}

/**
 * Dedupe identical <loc> entries (duplicate pages can share one URL;
 * live smoke listed /esim-for-5g/, /europe-esim/ and /asia-esim/ twice).
 *
 * @param array $entry Sitemap entry with 'loc'.
 * @return array|false Empty/false excludes the entry in core.
 */
function cpui_sitemap_dedupe_entry( $entry ) {
	static $seen = array();
	if ( empty( $entry['loc'] ) ) {
		return $entry;
	}
	if ( isset( $seen[ $entry['loc'] ] ) ) {
		return false;
	}
	$seen[ $entry['loc'] ] = true;
	return $entry;
}
add_filter( 'wp_sitemaps_posts_entry', 'cpui_sitemap_dedupe_entry' );

/**
 * ALP-87 alias follow-up: SEO-plugin style sitemap names must not 404.
 * Redirect them into the canonical core chain. No published posts or
 * products are in the core sitemap yet, so those aliases land on the
 * index, which truthfully lists the children that exist.
 */
add_action( 'template_redirect', 'cpui_sitemap_alias_redirect', -999 );
function cpui_sitemap_alias_redirect() {
	if ( is_admin() ) {
		return;
	}
	$path = isset( $_SERVER['REQUEST_URI'] )
		? trim( (string) parse_url( sanitize_text_field( wp_unslash( $_SERVER['REQUEST_URI'] ) ), PHP_URL_PATH ), '/' )
		: '';
	$aliases = array(
		'sitemap_index.xml'   => '/wp-sitemap.xml',
		'page-sitemap.xml'    => '/wp-sitemap-posts-page-1.xml',
		'post-sitemap.xml'    => '/wp-sitemap.xml',
		'product-sitemap.xml' => '/wp-sitemap.xml',
	);
	if ( isset( $aliases[ $path ] ) ) {
		wp_safe_redirect( home_url( $aliases[ $path ] ), 301 );
		exit;
	}
}
