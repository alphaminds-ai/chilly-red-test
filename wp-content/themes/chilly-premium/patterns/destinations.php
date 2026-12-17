<?php
/**
 * Title: Chilly Destinations
 * Slug: chilly-premium/destinations
 * Categories: chilly-premium
 * Description: Destination browser — companion destination grid ([chilly_premium_destinations]) is the single source for heading, filter and grid (ALP-57: no second filter bar here).
 *
 * @package Chilly_Premium
 */

defined( 'ABSPATH' ) || exit;
?>
<section class="chilly-section chilly-destinations">
	<?php echo do_shortcode( '[chilly_premium_destinations]' ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped -- companion/fallback output. ?>
</section>
