<?php
/**
 * Title: Chilly Footer
 * Slug: chilly-premium/footer
 * Categories: chilly-premium
 * Description: Universal footer — brand + role emails, link columns, muted SEO chip groups (Deals / Regional / Plans by IP / Budget), legal links, and the chatbot hook (companion renders its own launcher via the chilly_premium_chatbot action/shortcode when present).
 *
 * @package Chilly_Premium
 */

defined( 'ABSPATH' ) || exit;

$chilly_uri = get_template_directory_uri();

/* SEO chip groups. Slugs are the planned landing-page routes from the
   UI/UX requirements — verify each page exists before deploy (see report). */
$chilly_chip_groups = array(
	__( 'Deals', 'chilly-premium' ) => array(
		array( __( 'Cheap eSIM', 'chilly-premium' ), '/cheap-esim/' ),
		array( __( 'Unlimited eSIM', 'chilly-premium' ), '/unlimited-esim/' ),
		array( __( 'eSIM deals', 'chilly-premium' ), '/esim-deals/' ),
		array( __( 'Long-validity eSIM', 'chilly-premium' ), '/long-validity-esim/' ),
	),
	__( 'Regional', 'chilly-premium' ) => array(
		array( __( 'Europe eSIM', 'chilly-premium' ), '/europe-esim/' ),
		array( __( 'Asia eSIM', 'chilly-premium' ), '/asia-esim/' ),
		array( __( 'Middle East eSIM', 'chilly-premium' ), '/middle-east-esim/' ),
		array( __( 'Global eSIM', 'chilly-premium' ), '/global-esim/' ),
	),
	__( 'Plans by IP', 'chilly-premium' ) => array(
		array( __( 'Local IP eSIM', 'chilly-premium' ), '/local-ip-esim/' ),
		array( __( 'UAE IP eSIM', 'chilly-premium' ), '/uae-ip-esim/' ),
		array( __( 'USA IP eSIM', 'chilly-premium' ), '/usa-ip-esim/' ),
		array( __( 'UK IP eSIM', 'chilly-premium' ), '/uk-ip-esim/' ),
		array( __( 'eSIM for hotspot', 'chilly-premium' ), '/esim-for-hotspot/' ),
	),
	__( 'Budget', 'chilly-premium' ) => array(
		array( __( 'eSIM under $10', 'chilly-premium' ), '/esim-under-10/' ),
		array( __( 'eSIM under $20', 'chilly-premium' ), '/esim-under-20/' ),
		array( __( 'eSIM under $50', 'chilly-premium' ), '/esim-under-50/' ),
		array( __( 'eSIM compatibility', 'chilly-premium' ), '/compatibility/' ),
	),
);
?>
<footer class="chilly-footer">
	<div class="chilly-footer__inner">
		<div class="chilly-footer__top">
			<div class="chilly-footer__brand">
				<a class="chilly-logo" href="<?php echo esc_url( home_url( '/' ) ); ?>" aria-label="<?php esc_attr_e( 'Chilly — home', 'chilly-premium' ); ?>">
					<img class="chilly-logo__img chilly-logo__img--light" src="<?php echo esc_url( $chilly_uri . '/assets/img/chilly-red-logo-light.svg' ); ?>" alt="Chilly.RED" width="176" height="40" loading="lazy">
					<img class="chilly-logo__img chilly-logo__img--dark" src="<?php echo esc_url( $chilly_uri . '/assets/img/chilly-red-logo-dark.svg' ); ?>" alt="" aria-hidden="true" width="176" height="40" loading="lazy">
				</a>
				<p class="chilly-footer__tagline"><?php esc_html_e( 'Travel eSIM data for your next trip — pick a destination, install by QR, and land connected.', 'chilly-premium' ); ?></p>
				<p class="chilly-footer__emails">
					<a href="mailto:support@chilly.red">support@chilly.red</a><br>
					<a href="mailto:partners@chilly.red">partners@chilly.red</a>
				</p>
			</div>

		</div>

		<div class="chilly-footer__chips">
			<?php foreach ( $chilly_chip_groups as $chilly_group => $chilly_chips ) : ?>
				<div class="chilly-chip-group">
					<span class="chilly-chip-group__label"><?php echo esc_html( $chilly_group ); ?></span>
					<span class="chilly-chip-group__items">
						<?php foreach ( $chilly_chips as $chilly_chip ) : ?>
							<a class="chilly-chip" href="<?php echo esc_url( home_url( $chilly_chip[1] ) ); ?>"><?php echo esc_html( $chilly_chip[0] ); ?></a>
						<?php endforeach; ?>
					</span>
				</div>
			<?php endforeach; ?>
		</div>

		<div class="chilly-footer__legal">
			<p>&copy; <?php echo esc_html( wp_date( 'Y' ) ); ?> Chilly. <?php esc_html_e( 'All rights reserved.', 'chilly-premium' ); ?></p>
			<?php
			if ( has_nav_menu( 'footer' ) ) {
				wp_nav_menu( array(
					'theme_location' => 'footer',
					'container'      => false,
					'menu_class'     => 'chilly-footer__legal-list',
					'depth'          => 1,
					'fallback_cb'    => false,
				) );
			} else {
				?>
				<ul class="chilly-footer__legal-list">
					<li><a href="<?php echo esc_url( home_url( '/privacy-policy/' ) ); ?>"><?php esc_html_e( 'Privacy policy', 'chilly-premium' ); ?></a></li>
					<li><a href="<?php echo esc_url( home_url( '/terms/' ) ); ?>"><?php esc_html_e( 'Terms', 'chilly-premium' ); ?></a></li>
					<li><a href="<?php echo esc_url( home_url( '/refund-policy/' ) ); ?>"><?php esc_html_e( 'Refund policy', 'chilly-premium' ); ?></a></li>
					<li><a href="<?php echo esc_url( home_url( '/cookie-policy/' ) ); ?>"><?php esc_html_e( 'Cookie policy', 'chilly-premium' ); ?></a></li>
				</ul>
				<?php
			}
			?>
		</div>
	</div>
</footer>

<?php
/* Chatbot: companion wins. If it hooks the action or registers a real
   shortcode, render that; otherwise show a quiet support launcher. */
if ( has_action( 'chilly_premium_chatbot' ) ) {
	do_action( 'chilly_premium_chatbot' );
} elseif ( shortcode_exists( 'chilly_premium_chatbot' ) && '' !== trim( $chilly_chatbot_html = do_shortcode( '[chilly_premium_chatbot]' ) ) ) {
	echo $chilly_chatbot_html; // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped -- companion output.
} else {
	?>
	<div class="chilly-chatbot" data-chilly-chatbot>
		<div class="chilly-chatbot__panel" data-chilly-chatbot-panel hidden role="dialog" aria-label="<?php esc_attr_e( 'Support chat', 'chilly-premium' ); ?>">
			<p><strong><?php esc_html_e( 'Need a hand?', 'chilly-premium' ); ?></strong></p>
			<p><?php esc_html_e( 'Check the support guides, or email us and we will help you get connected.', 'chilly-premium' ); ?></p>
			<p>
				<a class="chilly-btn chilly-btn--primary" href="<?php echo esc_url( home_url( '/support/' ) ); ?>"><?php esc_html_e( 'Support', 'chilly-premium' ); ?></a>
				<a class="chilly-btn chilly-btn--ghost" href="mailto:support@chilly.red">support@chilly.red</a>
			</p>
		</div>
		<button class="chilly-chatbot__toggle" type="button" data-chilly-chatbot-toggle aria-expanded="false" aria-label="<?php esc_attr_e( 'Open support chat', 'chilly-premium' ); ?>">
			<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 11.5a8.5 8.5 0 0 1-12.4 7.5L3 21l2-5.6A8.5 8.5 0 1 1 21 11.5z"/></svg>
		</button>
	</div>
	<?php
}
