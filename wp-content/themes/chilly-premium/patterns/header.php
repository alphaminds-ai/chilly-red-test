<?php
/**
 * Title: Chilly Header
 * Slug: chilly-premium/header
 * Categories: chilly-premium
 * Description: Universal header — logo (light/dark swap), primary nav, currency pill, theme toggle, cart, language, login, mobile drawer and bottom nav. Rendered via PHP so asset URLs, cart count and login state stay correct on any install path.
 *
 * @package Chilly_Premium
 */

defined( 'ABSPATH' ) || exit;

$chilly_uri       = get_template_directory_uri();
$chilly_logged_in = is_user_logged_in();
$chilly_cart_n    = function_exists( 'chilly_premium_cart_count' ) ? chilly_premium_cart_count() : 0;
$chilly_cart_url  = function_exists( 'chilly_premium_cart_url' ) ? chilly_premium_cart_url() : home_url( '/cart/' );
$chilly_acct_url  = function_exists( 'chilly_premium_account_url' ) ? chilly_premium_account_url() : home_url( '/my-account/' );
// ALP-69: server-side active route for bottom nav + More drawer (no-JS correct;
// theme JS keeps it in sync). Home is exact-match, others prefix-match so
// /destinations/<country>/ keeps eSIM active.
$chilly_req_path  = isset( $_SERVER['REQUEST_URI'] ) ? (string) wp_parse_url( sanitize_text_field( wp_unslash( $_SERVER['REQUEST_URI'] ) ), PHP_URL_PATH ) : '/';
$chilly_req_path  = '/' . trim( $chilly_req_path, '/' );
$chilly_is_active = static function ( $chilly_url ) use ( $chilly_req_path ) {
	$chilly_path = '/' . trim( (string) wp_parse_url( $chilly_url, PHP_URL_PATH ), '/' );
	return '/' === $chilly_path ? '/' === $chilly_req_path : ( $chilly_req_path === $chilly_path || 0 === strpos( $chilly_req_path, $chilly_path . '/' ) );
};
$chilly_nav       = array(
	array( __( 'Destinations', 'chilly-premium' ), home_url( '/destinations/' ) ),
	array( __( 'Guides', 'chilly-premium' ), home_url( '/guides/' ) ),
	array( __( 'Support', 'chilly-premium' ), home_url( '/support/' ) ),
);
?>
<header class="chilly-header" data-chilly-header>
	<div class="chilly-header__inner">

		<a class="chilly-logo" href="<?php echo esc_url( home_url( '/' ) ); ?>" rel="home" aria-label="<?php esc_attr_e( 'Chilly — home', 'chilly-premium' ); ?>">
			<img class="chilly-logo__img" data-chilly-logo data-logo-light="<?php echo esc_url( $chilly_uri . '/assets/img/chilly-red-logo-light.svg' ); ?>" data-logo-dark="<?php echo esc_url( $chilly_uri . '/assets/img/chilly-red-logo-dark.svg' ); ?>" src="<?php echo esc_url( $chilly_uri . '/assets/img/chilly-red-logo-light.svg' ); ?>" alt="Chilly.RED" width="196" height="44" fetchpriority="high">
		</a>

		<nav class="chilly-nav" aria-label="<?php esc_attr_e( 'Primary', 'chilly-premium' ); ?>">
			<?php
			if ( has_nav_menu( 'primary' ) ) {
				wp_nav_menu( array(
					'theme_location' => 'primary',
					'container'      => false,
					'menu_class'     => 'chilly-nav__list',
					'depth'          => 1,
					'fallback_cb'    => false,
				) );
			} else {
				echo '<ul class="chilly-nav__list">';
				foreach ( $chilly_nav as $chilly_item ) {
					printf( '<li><a href="%s">%s</a></li>', esc_url( $chilly_item[1] ), esc_html( $chilly_item[0] ) );
				}
				echo '</ul>';
			}
			?>
		</nav>

		<div class="chilly-header__actions">
			<button class="chilly-pill chilly-currency-pill" type="button" data-chilly-currency aria-label="<?php esc_attr_e( 'Change currency', 'chilly-premium' ); ?>">
				<?php echo do_shortcode( '[chilly_premium_currency]' ); // phpcs:ignore WordPress.Security.EscapeOutput.OutputNotEscaped -- companion/fallback output. ?>
			</button>

			<button class="chilly-icon-btn chilly-theme-toggle" type="button" data-theme-toggle aria-pressed="false" aria-label="<?php esc_attr_e( 'Switch to dark mode', 'chilly-premium' ); ?>">
				<svg class="chilly-icon-moon" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M21 12.8A9 9 0 1 1 11.2 3 7 7 0 0 0 21 12.8z"/></svg>
				<svg class="chilly-icon-sun" viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="12" cy="12" r="4"/><path d="M12 2v2m0 16v2M4.9 4.9l1.4 1.4m11.4 11.4 1.4 1.4M2 12h2m16 0h2M4.9 19.1l1.4-1.4M17.7 6.3l1.4-1.4"/></svg>
			</button>

			<button class="chilly-pill chilly-lang-pill" type="button" data-chilly-language aria-label="<?php esc_attr_e( 'Change language (English, US)', 'chilly-premium' ); ?>">
				<img src="<?php echo esc_url( $chilly_uri . '/assets/flags/us.svg' ); ?>" alt="" width="20" height="15" loading="lazy">
				<span>EN</span>
			</button>

			<a class="chilly-icon-btn chilly-cart-link" href="<?php echo esc_url( $chilly_cart_url ); ?>" aria-label="<?php esc_attr_e( 'Cart', 'chilly-premium' ); ?>">
				<svg viewBox="0 0 24 24" width="21" height="21" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="9" cy="20" r="1.6"/><circle cx="17" cy="20" r="1.6"/><path d="M3 3h2l2.4 12.4a1 1 0 0 0 1 .6h8.9a1 1 0 0 0 1-.8L20 7H6"/></svg>
				<span class="chilly-cart-count"<?php echo $chilly_cart_n ? '' : ' hidden'; ?>><?php echo esc_html( $chilly_cart_n ); ?></span>
			</a>

			<a class="chilly-btn chilly-btn--primary chilly-login-btn" href="<?php echo esc_url( $chilly_acct_url ); ?>">
				<?php echo $chilly_logged_in ? esc_html__( 'My account', 'chilly-premium' ) : esc_html__( 'Log in', 'chilly-premium' ); ?>
			</a>
		</div>
	</div>

</header>

	<?php // ALP-69: drawer OUTSIDE header (header backdrop-filter creates containing block, fixed drawer positioned vs header => y=-213). Drawer CSS scoped here until main.css lanes clear; class renamed so legacy staging JS removing .chilly-mobile-menu cannot delete the configured More drawer. ?>
	<style>#chilly-more-drawer.chilly-more-drawer{transform:none!important;position:fixed!important;z-index:230!important;top:auto!important;left:12px!important;right:12px!important;bottom:calc(var(--bottomnav-h,76px) + 18px)!important;width:auto!important;max-height:60dvh!important;border-radius:18px;border-top:1px solid var(--border);background:var(--surface);padding:8px var(--gutter) 16px;max-height:calc(100dvh - var(--header-h));overflow-y:auto}.chilly-more-drawer__list{list-style:none;margin:0;padding:0}.chilly-more-drawer__list a{display:flex;align-items:center;min-height:52px;padding:10px 6px;color:var(--ink);font-weight:600;border-bottom:1px solid var(--border)}.chilly-more-drawer__list a:hover{text-decoration:none;color:var(--chilly-red)}.chilly-more-drawer__list a[aria-current="page"]{color:var(--chilly-red)}.chilly-more-drawer__list--secondary a{font-weight:500;color:var(--muted)}</style>
	<div class="chilly-more-drawer" id="chilly-more-drawer" data-chilly-mobile-menu hidden>
		<nav aria-label="<?php esc_attr_e( 'Mobile', 'chilly-premium' ); ?>">
			<?php
			if ( has_nav_menu( 'mobile' ) || has_nav_menu( 'primary' ) ) {
				wp_nav_menu( array(
					'theme_location' => has_nav_menu( 'mobile' ) ? 'mobile' : 'primary',
					'container'      => false,
					'menu_class'     => 'chilly-more-drawer__list',
					'depth'          => 1,
					'fallback_cb'    => false,
				) );
			} else {
				echo '<ul class="chilly-more-drawer__list">';
				foreach ( $chilly_nav as $chilly_item ) {
					printf( '<li><a href="%s"%s>%s</a></li>', esc_url( $chilly_item[1] ), $chilly_is_active( $chilly_item[1] ) ? ' aria-current="page"' : '', esc_html( $chilly_item[0] ) );
				}
				echo '</ul>';
			}
			?>
			<ul class="chilly-more-drawer__list chilly-more-drawer__list--secondary">
				<li><a href="<?php echo esc_url( $chilly_acct_url ); ?>"<?php echo $chilly_is_active( $chilly_acct_url ) ? ' aria-current="page"' : ''; ?>><?php echo $chilly_logged_in ? esc_html__( 'My account', 'chilly-premium' ) : esc_html__( 'Log in / Register', 'chilly-premium' ); ?></a></li>
				<li><a href="<?php echo esc_url( $chilly_cart_url ); ?>"<?php echo $chilly_is_active( $chilly_cart_url ) ? ' aria-current="page"' : ''; ?>><?php esc_html_e( 'Cart', 'chilly-premium' ); ?></a></li>
			</ul>
		</nav>
	</div>

<nav class="chilly-bottom-nav" aria-label="<?php esc_attr_e( 'Quick navigation', 'chilly-premium' ); ?>">
	<a class="chilly-bottom-nav__item<?php echo $chilly_is_active( home_url( '/' ) ) ? ' is-active' : ''; ?>" href="<?php echo esc_url( home_url( '/' ) ); ?>"<?php echo $chilly_is_active( home_url( '/' ) ) ? ' aria-current="page"' : ''; ?>>
		<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 10.5 12 3l9 7.5"/><path d="M5 9.5V21h14V9.5"/></svg>
		<span><?php esc_html_e( 'Home', 'chilly-premium' ); ?></span>
	</a>
	<a class="chilly-bottom-nav__item<?php echo $chilly_is_active( home_url( '/destinations/' ) ) ? ' is-active' : ''; ?>" href="<?php echo esc_url( home_url( '/destinations/' ) ); ?>"<?php echo $chilly_is_active( home_url( '/destinations/' ) ) ? ' aria-current="page"' : ''; ?>>
		<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="7" y="2.5" width="10" height="19" rx="2"/><path d="M11 18.5h2"/></svg>
		<span><?php esc_html_e( 'eSIM', 'chilly-premium' ); ?></span>
	</a>
	<a class="chilly-bottom-nav__item<?php echo $chilly_is_active( $chilly_acct_url ) ? ' is-active' : ''; ?>" href="<?php echo esc_url( $chilly_acct_url ); ?>"<?php echo $chilly_is_active( $chilly_acct_url ) ? ' aria-current="page"' : ''; ?>>
		<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 3.6-6.5 8-6.5s8 2.5 8 6.5"/></svg>
		<span><?php echo $chilly_logged_in ? esc_html__( 'Account', 'chilly-premium' ) : esc_html__( 'Login', 'chilly-premium' ); ?></span>
	</a>
	<button class="chilly-bottom-nav__item" type="button" data-chilly-menu-toggle aria-expanded="false" aria-controls="chilly-more-drawer">
		<svg viewBox="0 0 24 24" width="22" height="22" fill="currentColor" aria-hidden="true"><circle cx="5" cy="12" r="1.8"/><circle cx="12" cy="12" r="1.8"/><circle cx="19" cy="12" r="1.8"/></svg>
		<span><?php esc_html_e( 'More', 'chilly-premium' ); ?></span>
	</button>
</nav>
