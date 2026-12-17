<?php
/**
 * Title: Chilly Hero
 * Slug: chilly-premium/hero
 * Categories: chilly-premium
 * Description: Home hero — headline, companion destination search ([chilly_premium_hero_search], Woo search fallback), trust line and responsive hero imagery.
 *
 * @package Chilly_Premium
 */

defined( 'ABSPATH' ) || exit;

$chilly_uri = get_template_directory_uri();
?>
<section class="chilly-hero">
	<picture class="chilly-hero__media" aria-hidden="true">
		<source media="(max-width: 768px)" srcset="<?php echo esc_url( $chilly_uri . '/assets/img/chilly-hero-mobile.webp' ); ?>">
		<img src="<?php echo esc_url( $chilly_uri . '/assets/img/chilly-hero-desktop.webp' ); ?>" alt="" width="1600" height="900" fetchpriority="high">
	</picture>
	<div class="chilly-hero__inner">
		<p class="chilly-eyebrow"><?php esc_html_e( 'Travel eSIM', 'chilly-premium' ); ?></p>
		<h1><?php esc_html_e( 'Land connected, anywhere.', 'chilly-premium' ); ?></h1>
		<p class="chilly-hero__sub"><?php esc_html_e( 'Pick your destination, choose a data plan, install by QR code — no roaming bill shock, no hunting for a local SIM.', 'chilly-premium' ); ?></p>
		<?php echo do_shortcode( '[chilly_premium_hero_search]' ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped -- companion/fallback output. ?>
		<ul class="chilly-hero__trust">
			<li><?php esc_html_e( 'QR delivery after checkout', 'chilly-premium' ); ?></li>
			<li><?php esc_html_e( 'Keep your home number', 'chilly-premium' ); ?></li>
			<li><?php esc_html_e( 'Plans by destination & validity', 'chilly-premium' ); ?></li>
		</ul>
	</div>
</section>
