<?php
/**
 * Title: Chilly Destinations
 * Slug: chilly-premium/destinations
 * Categories: chilly-premium
 * Description: Destination browser — live search filter over the companion destination grid ([chilly_premium_destinations], product-category fallback). Cards must carry data-chilly-filter-item / data-search for the JS filter.
 *
 * @package Chilly_Premium
 */

defined( 'ABSPATH' ) || exit;
?>
<section class="chilly-section chilly-destinations">
	<div class="chilly-section__head">
		<h2><?php esc_html_e( 'Where to next?', 'chilly-premium' ); ?></h2>
		<p><?php esc_html_e( 'Browse eSIM plans by destination. Prices and availability update from the live catalogue.', 'chilly-premium' ); ?></p>
	</div>
	<div class="chilly-filter-bar">
		<label class="screen-reader-text" for="chilly-dest-filter"><?php esc_html_e( 'Filter destinations', 'chilly-premium' ); ?></label>
		<input id="chilly-dest-filter" type="search" data-chilly-search placeholder="<?php esc_attr_e( 'Search destinations…', 'chilly-premium' ); ?>" autocomplete="off">
		<span class="chilly-filter-count" data-chilly-filter-count aria-live="polite"></span>
	</div>
	<?php echo do_shortcode( '[chilly_premium_destinations]' ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped -- companion/fallback output. ?>
</section>
