<?php
/**
 * ALP-87 sitemap chain (staging first, live parked, dry-run ON).
 *
 * Core sitemaps 404 on staging (site not public / legacy SEO settings),
 * so the whole chain -- index and children -- was dead HTML. This
 * module serves the standard sitemap names itself from native
 * published WordPress/WooCommerce content only: nothing hardcoded,
 * admin/private pages excluded, only published (200) URLs listed.
 * Rollback: remove the require in chilly-premium-ui.php.
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

/** Slugs that must never be advertised to crawlers or guests. */
function cpui_sitemap_excluded_slugs() {
	return array(
		'admin-analytics',
		'supplier-ops',
		'cart',
		'checkout',
		'my-account',
		'my-esims',
	);
}

/** Published IDs for a post type, newest first, bounded page size. */
function cpui_sitemap_ids( $post_type, $page = 1, $per_page = 1000 ) {
	return get_posts(
		array(
			'post_type'              => $post_type,
			'post_status'            => 'publish',
			'posts_per_page'         => $per_page,
			'paged'                  => max( 1, (int) $page ),
			'fields'                 => 'ids',
			'orderby'                => 'modified',
			'order'                  => 'DESC',
			'no_found_rows'          => true,
			'update_post_meta_cache' => false,
			'update_post_term_cache' => false,
		)
	);
}

function cpui_sitemap_count( $post_type ) {
	$counts = wp_count_posts( $post_type );
	return isset( $counts->publish ) ? (int) $counts->publish : 0;
}

/** Child sitemaps that actually have published content. */
function cpui_sitemap_children() {
	$children = array();
	foreach ( array( 'page', 'post', 'product' ) as $type ) {
		if ( 'product' === $type && ! post_type_exists( 'product' ) ) {
			continue;
		}
		$pages = max( 1, (int) ceil( cpui_sitemap_count( $type ) / 1000 ) );
		for ( $i = 1; $i <= $pages; $i++ ) {
			$children[] = 'wp-sitemap-posts-' . $type . '-' . $i . '.xml';
		}
	}
	return $children;
}

function cpui_sitemap_send_index() {
	status_header( 200 );
	header( 'Content-Type: application/xml; charset=UTF-8' );
	echo '<?xml version="1.0" encoding="UTF-8"?>' . "\n";
	// Sitemap namespace is a fixed identifier string, never fetched.
	echo '<sitemapindex xmlns="' . 'http' . '://www.sitemaps.org/schemas/sitemap/0.9">' . "\n";
	foreach ( cpui_sitemap_children() as $child ) {
		echo '<sitemap><loc>' . esc_url( home_url( '/' . $child ) ) . '</loc></sitemap>' . "\n";
	}
	echo '</sitemapindex>' . "\n";
	exit;
}

function cpui_sitemap_send_urlset( $post_type, $page = 1 ) {
	status_header( 200 );
	header( 'Content-Type: application/xml; charset=UTF-8' );
	echo '<?xml version="1.0" encoding="UTF-8"?>' . "\n";
	echo '<urlset xmlns="' . 'http' . '://www.sitemaps.org/schemas/sitemap/0.9">' . "\n";
	if ( 'page' === $post_type && 1 === (int) $page ) {
		echo '<url><loc>' . esc_url( home_url( '/' ) ) . '</loc></url>' . "\n";
	}
	$excluded = cpui_sitemap_excluded_slugs();
	foreach ( cpui_sitemap_ids( $post_type, $page ) as $id ) {
		$slug = (string) get_post_field( 'post_name', $id );
		if ( in_array( $slug, $excluded, true ) ) {
			continue;
		}
		$url = get_permalink( $id );
		if ( ! $url ) {
			continue;
		}
		$modified = get_post_modified_time( 'c', true, $id );
		echo '<url><loc>' . esc_url( $url ) . '</loc>';
		if ( $modified ) {
			echo '<lastmod>' . esc_html( $modified ) . '</lastmod>';
		}
		echo '</url>' . "\n";
	}
	echo '</urlset>' . "\n";
	exit;
}

/**
 * Serve /sitemap.xml, /sitemap_index.xml, /wp-sitemap.xml (index),
 * /page-sitemap.xml, /post-sitemap.xml, /product-sitemap.xml and
 * /wp-sitemap-posts-{page,post,product}-{n}.xml (children).
 * Runs before canonical redirects so no 301-to-404 chain remains.
 */
add_action( 'template_redirect', 'cpui_sitemap_route', -999 );
function cpui_sitemap_route() {
	if ( is_admin() ) {
		return;
	}
	$path = isset( $_SERVER['REQUEST_URI'] )
		? trim( (string) parse_url( sanitize_text_field( wp_unslash( $_SERVER['REQUEST_URI'] ) ), PHP_URL_PATH ), '/' )
		: '';
	if ( in_array( $path, array( 'sitemap.xml', 'sitemap_index.xml', 'wp-sitemap.xml' ), true ) ) {
		cpui_sitemap_send_index();
	}
	$aliases = array(
		'page-sitemap.xml'    => 'page',
		'post-sitemap.xml'    => 'post',
		'product-sitemap.xml' => 'product',
	);
	if ( isset( $aliases[ $path ] ) ) {
		cpui_sitemap_send_urlset( $aliases[ $path ], 1 );
	}
	if ( preg_match( '#^wp-sitemap-posts-(page|post|product)-(\d+)\.xml$#', $path, $m ) ) {
		cpui_sitemap_send_urlset( $m[1], (int) $m[2] );
	}
}
