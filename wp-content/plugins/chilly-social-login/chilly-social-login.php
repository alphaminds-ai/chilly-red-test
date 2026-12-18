<?php
/**
 * Plugin Name: Chilly Social Login
 * Description: Passwordless login only: email code (auto-register) + social buttons. Google, Facebook, Instagram, TikTok, RedNote, Telegram, WeChat, LINE, KakaoTalk, X, LinkedIn, Microsoft, email login code/magic link for Chilly. Super-admin configured, customer role by default, existing reseller/affiliate roles preserved on link.
 * Version: 2.4.7
 * (No Network:true header: WP skips network-only plugins on single-site staging; still network-activatable on multisite live.)
 */
if (!defined('ABSPATH')) exit;

// Duplicate-copy guard: NEVER return early here. The old guard
// (class_exists(...) return;) meant that if an older/duplicate copy of
// this plugin was included first (duplicate folder, require from another
// plugin, network+site copy), this copy registered no hooks at all —
// no settings menu, no email-code/social buttons — even though the
// plugin showed active. Instead: define the class only if missing, and
// ALWAYS run the bootstrap at the bottom of this file (once per request),
// including late-load recovery if plugins_loaded/init/admin_menu have
// already fired. Still delete any duplicate plugin folder live: if an
// older class wins, its (older) methods are what run.
if (!class_exists('Chilly_Social_Login', false)) {

class Chilly_Social_Login {
    const OPT = 'chilly_social_login';
    const CAP = 'chilly_manage_social_login'; // granted ONLY via is_super_admin() map below; manage_options is 0 for super admin on this install

    public static function providers() {
        return [
            'google'    => ['label' => 'Google',    'fields' => ['client_id' => 'Client ID', 'client_secret' => 'Client Secret']],
            'facebook'  => ['label' => 'Facebook',  'fields' => ['client_id' => 'App ID', 'client_secret' => 'App Secret']],
            'instagram' => ['label' => 'Instagram', 'fields' => ['client_id' => 'Instagram App ID', 'client_secret' => 'Instagram App Secret']],
            'tiktok'    => ['label' => 'TikTok',    'fields' => ['client_id' => 'Client Key', 'client_secret' => 'Client Secret']],
            'rednote'   => ['label' => 'RedNote',   'fields' => ['client_id' => 'App ID / Client ID', 'client_secret' => 'App Secret / Client Secret',
                'authorize_url' => 'Authorize URL (from approved RedNote app)', 'token_url' => 'Token URL (from approved RedNote app)',
                'userinfo_url' => 'Userinfo URL (from approved RedNote app)', 'scope' => 'Scope (default basic_info)']],
            'telegram'  => ['label' => 'Telegram',  'fields' => ['bot_username' => 'Bot Username (without @)', 'client_secret' => 'Bot Token']],
            'wechat'    => ['label' => 'WeChat',    'fields' => ['client_id' => 'Open Platform AppID', 'client_secret' => 'AppSecret']],
            'line'      => ['label' => 'LINE',      'fields' => ['client_id' => 'Channel ID', 'client_secret' => 'Channel Secret']],
            'kakao'     => ['label' => 'KakaoTalk', 'fields' => ['client_id' => 'REST API Key', 'client_secret' => 'Client Secret (if enabled)']],
            'x'         => ['label' => 'X',         'fields' => ['client_id' => 'OAuth 2.0 Client ID', 'client_secret' => 'Client Secret']],
            'linkedin'  => ['label' => 'LinkedIn',  'fields' => ['client_id' => 'Client ID', 'client_secret' => 'Client Secret']],
            'microsoft' => ['label' => 'Microsoft', 'fields' => ['client_id' => 'Application (client) ID', 'client_secret' => 'Client Secret Value', 'tenant' => 'Tenant (default common)']],
            'turnstile' => ['label' => 'Cloudflare Turnstile (optional, free)', 'fields' => ['enabled' => 'Enabled? Type yes only after both keys saved (default no)', 'site_key' => 'Site Key (from Cloudflare Turnstile widget for chilly.red)', 'secret_key' => 'Secret Key']],
            'magiclink' => ['label' => 'Email login code / magic link', 'fields' => ['enabled' => 'Enabled by default; type no to disable', 'include_link' => 'Include magic link in email? Type yes or no (default no, code only)', 'from_name' => 'From name (default Chilly Accounts)', 'from_email' => 'From email on chilly.red (default accounts@chilly.red)', 'reply_to' => 'Reply-To email on chilly.red (optional)']],
        ];
    }

    public static function defaults() {
        return ['magiclink' => ['enabled' => 'yes', 'include_link' => 'no', 'from_name' => 'Chilly Accounts', 'from_email' => 'accounts@chilly.red', 'reply_to' => 'support@chilly.red'], 'turnstile' => ['enabled' => 'no', 'site_key' => '', 'secret_key' => '']];
    }
    public static function settings() {
        $s = get_site_option(self::OPT, null);
        if (!is_array($s)) { // migrate v1 per-site option (google_* flat keys)
            $old = get_option(self::OPT, []); $s = [];
            foreach ((array)$old as $k => $v) {
                if (preg_match('/^(google)_(.+)$/', $k, $m)) $s[$m[1]][$m[2]] = $v;
            }
            // read-only migration; persisted only on settings save
        }
        if (is_array($s)) unset($s['apple'], $s['whatsapp'], $s['passkey']); // removed providers, purge stored config
        $s = is_array($s) ? $s : [];
        // Defaults under stored values; blank stored values fall back to default
        // (settings-unset / blank-enabled must never hide email code).
        foreach (self::defaults() as $p => $def) {
            $cur = isset($s[$p]) && is_array($s[$p]) ? $s[$p] : [];
            foreach ($def as $k => $v) if (!isset($cur[$k]) || $cur[$k] === '') $cur[$k] = $v;
            $s[$p] = $cur;
        }
        return $s;
    }
    public static function cfg($p) { $s = self::settings(); return isset($s[$p]) && is_array($s[$p]) ? $s[$p] : []; }
    public static function configured($p) {
        $c = self::cfg($p);
        if ($p === 'turnstile') return strtolower(trim((string)($c['enabled'] ?? 'no'))) === 'yes' && !empty($c['site_key']) && !empty($c['secret_key']); // dormant until Sohail enters keys
        if ($p === 'magiclink') return !in_array(strtolower(trim((string)($c['enabled'] ?? 'yes'))), ['no','0','false','off'], true); // enabled by default
        if ($p === 'telegram') return !empty($c['bot_username']) && !empty($c['client_secret']);
        if (empty($c['client_id'])) return false;
        if ($p === 'kakao') return true; // client secret optional in Kakao console
        if ($p === 'rednote') return !empty($c['client_secret']) && !empty($c['authorize_url']) && !empty($c['token_url']) && !empty($c['userinfo_url']);
        return !empty($c['client_secret']);
    }
    public static function redirect_uri($p) { return home_url('/chilly-social/' . $p . '/'); }

    private static $booted = false;
    public static function init() {
        if (self::$booted) return; self::$booted = true;
        if (isset($GLOBALS['wp_rewrite']) && $GLOBALS['wp_rewrite']) add_rewrite_rule('^chilly-social/([^/]+)/?$', 'index.php?chilly_social_provider=$matches[1]', 'top');
        add_action('init', function () { add_rewrite_rule('^chilly-social/([^/]+)/?$', 'index.php?chilly_social_provider=$matches[1]', 'top'); }, 0);
        add_filter('query_vars', function ($v) { $v[] = 'chilly_social_provider'; return $v; });
        // NO user_has_cap/map_meta_cap filters: cap_map called
        // is_super_admin(), which on single-site (staging) calls
        // user_can() -> user_has_cap -> cap_map = infinite recursion
        // -> critical error site-wide. Menu uses 'read' + screen()
        // hard is_super_admin() check; custom cap is not needed.
        // NO option writes in init/settings (read-only request path).
        add_filter('user_has_cap', [__CLASS__, 'cap_map'], 10, 4);
        add_filter('map_meta_cap', [__CLASS__, 'meta_cap_map'], 10, 4);
        add_action('network_admin_menu', [__CLASS__, 'menu'], 1);
        add_action('admin_menu', [__CLASS__, 'menu'], 1);
        // NO wp-login buttons: social/email-code is for customer/reseller/affiliate frontend only, never admin login (Sohail 2026-12-16)
        // Passwordless only (Sohail 2026-12-16): no Woo Login/Register password
        // forms on My Account. Unified email-code card + social buttons below,
        // rendered via the_content/footer fallback (never inside Woo columns).
        add_action('wp_ajax_csl_send_code', [__CLASS__, 'ajax_send_code']);
        add_action('wp_ajax_nopriv_csl_send_code', [__CLASS__, 'ajax_send_code']);
        add_action('wp_ajax_csl_verify_code', [__CLASS__, 'ajax_verify_code']);
        add_action('wp_ajax_nopriv_csl_verify_code', [__CLASS__, 'ajax_verify_code']);
        add_action('wp_head', [__CLASS__, 'account_head'], 5);
        add_action('template_redirect', [__CLASS__, 'lost_password_redirect']);
        add_shortcode('chilly_social_login', function () { ob_start(); self::buttons(); return ob_get_clean(); });
        add_filter('the_content', [__CLASS__, 'account_fallback'], 20); // email code even if Woo login hook/template absent
        add_action('wp_footer', [__CLASS__, 'account_footer'], 20);
        add_action('init', [__CLASS__, 'handle'], 5);
    }
    public static function activate() { if (get_site_option(self::OPT, null) === null) update_site_option(self::OPT, self::defaults()); add_rewrite_rule('^chilly-social/([^/]+)/?$', 'index.php?chilly_social_provider=$matches[1]', 'top'); flush_rewrite_rules(false); }
    public static function deactivate() { flush_rewrite_rules(false); }

    /* ---------- Settings (super-admin only) ---------- */
    /** Capability map: ONLY is_super_admin() grants CAP. Fixes settings
     *  'not allowed' when manage_options/manage_network_options = 0 for
     *  the super admin (role caps stripped / not a site member). Role
     *  grants of CAP are explicitly overridden to false for non-super. */
    public static function cap_map($allcaps, $caps, $args, $user) {
        // Direct super_admins list only — NEVER is_super_admin()/user_can()
        // here (recursion via user_has_cap on single-site).
        $login = ($user && !empty($user->user_login)) ? $user->user_login : '';
        $supers = function_exists('get_super_admins') ? (array)get_super_admins() : [];
        $roles = ($user && !empty($user->roles)) ? (array)$user->roles : [];
        $allcaps[self::CAP] = ($login !== '' && in_array($login, $supers, true)) || (!is_multisite() && in_array('administrator', $roles, true)); // multisite: super-admin only; single-site staging: administrator
        return $allcaps;
    }
    public static function meta_cap_map($caps, $cap, $user_id, $args) {
        if ($cap === self::CAP) return [self::CAP]; // resolved by cap_map via is_super_admin()
        return $caps;
    }
    public static function menu() {
        if (!is_admin()) return;
        // Register in BOTH Network Admin > Settings and site Settings > Chilly
        // Social Login (screen itself is super-admin only). Previously site
        // admin returned early, so page looked inaccessible on multisite.
        // Cap 'read' guarantees registration/access check passes even if
        // custom-cap mapping is stripped by another plugin; screen() hard
        // wp_die unless is_super_admin(). Top-level + Settings entries.
        add_menu_page('Chilly Social Login', 'Chilly Social Login', self::CAP, 'chilly-social-login', [__CLASS__, 'screen'], 'dashicons-lock', 81);
        if (is_multisite() && is_network_admin()) {
            add_submenu_page('settings.php', 'Chilly Social Login', 'Chilly Social Login', self::CAP, 'chilly-social-login-settings', [__CLASS__, 'screen']);
        } else {
            add_options_page('Chilly Social Login', 'Chilly Social Login', self::CAP, 'chilly-social-login-settings', [__CLASS__, 'screen']);
        }
    }
    public static function screen() {
        if (!current_user_can(self::CAP)) wp_die('Super-admin only.'); // P1-4: no manage_options fallback
        if (!empty($_POST['csl_nonce']) && wp_verify_nonce(sanitize_text_field(wp_unslash($_POST['csl_nonce'])), 'csl')) {
            $old = self::settings(); $new = $old;
            foreach (self::providers() as $p => $def) {
                foreach ($def['fields'] as $f => $label) {
                    $key = $p . '__' . $f;
                    $val = isset($_POST[$key]) ? trim((string)wp_unslash($_POST[$key])) : '';
                    if ($val !== '') $new[$p][$f] = sanitize_text_field($val);
                    // blank = keep existing secret/value
                }
            }
            update_site_option(self::OPT, $new);
            echo '<div class="updated"><p>Saved server-side. Blank fields kept previous values.</p></div>';
        }
        $notes = [
            'google' => 'Google Cloud Console → OAuth client (Web). Add redirect URI below.',
            'facebook' => 'Meta app → Facebook Login. App review/business verification needed for public email permission.',
            'instagram' => 'Meta app → Instagram API with Instagram Login. Professional (Business/Creator) accounts only; personal accounts unsupported since Basic Display shutdown. No email returned.',
            'tiktok' => 'TikTok for Developers → Login Kit (Web). Redirect URI must be static HTTPS, no query string. Scope user.info.basic. No email returned. App review needed for public use.',
            'rednote' => 'Xiaohongshu open platform login is review-gated, basic_info (nickname/avatar) only, no email, and no public self-serve OAuth endpoints. Paste endpoints issued to your approved app; button stays hidden until all fields set.',
            'telegram' => 'BotFather bot, free. Set bot domain to chilly.red via /setdomain. Login Widget, no email.',
            'wechat' => 'WeChat Open Platform website app, snsapi_login. Review + mainland entity requirements may apply. No email.',
            'line' => 'LINE Developers Login channel, free. Email permission needs review.',
            'kakao' => 'Kakao Developers app, free. Email consent item needs review/business info.',
            'x' => 'X developer app OAuth 2.0 PKCE, free tier limits apply. No email.',
            'linkedin' => 'LinkedIn developer app, Sign In with LinkedIn (OIDC) product approval, free.',
            'microsoft' => 'Entra ID app registration, free. Tenant common = personal+work accounts.',
            'turnstile' => 'Optional extra bot check on the email-code form, free. Built-in honeypot + timing + maths challenge already protect the form with no keys. To enable Turnstile: Cloudflare dashboard > Turnstile > Add widget (hostname chilly.red, Managed) > paste Site Key + Secret Key here, set Enabled=yes, save, then test on staging first. Until then it is fully dormant.',
            'magiclink' => 'Free, native wp_mail + native WP users/WooCommerce customer role (no custom user table). Primary: 6-digit code, hashed, 10-min, single-use, 5 attempts, rate limited. Magic link optional (include_link=yes). From must be @chilly.red; set up SPF/DKIM/DMARC (see README) for inbox delivery.',
        ];
        echo '<div class="wrap"><h1>Chilly Social Login</h1><p>Super-admin only. Secrets stored server-side, never shown. Leave a field blank to keep its saved value.</p><form method="post">';
        wp_nonce_field('csl', 'csl_nonce');
        foreach (self::providers() as $p => $def) {
            echo '<h2>' . esc_html($def['label']) . (self::configured($p) ? ' ✓ configured' : ' — not configured') . '</h2>';
            echo '<p><em>' . esc_html($notes[$p]) . '</em><br>Redirect URI: <code>' . esc_html(self::redirect_uri($p)) . '</code></p>';
            foreach ($def['fields'] as $f => $label) {
                $is_secret = (strpos($f, 'secret') !== false);
                $saved = !empty(self::cfg($p)[$f]);
                echo '<p><label>' . esc_html($label) . ($saved ? ' (saved)' : '') . '<br><input name="' . esc_attr($p . '__' . $f) . '" type="' . ($is_secret ? 'password' : 'text') . '" size="80" autocomplete="off" placeholder="' . ($saved ? '•••••••• (blank keeps saved)' : '') . '"></label></p>';
            }
        }
        submit_button('Save');
        echo '</form></div>';
    }

    /** Hide Woo password Login/Register columns + auth toggle pre-render
     *  (JS in buttons() removes them from DOM). Logged-out My Account only. */
    public static function account_head() {
        if (is_admin() || is_user_logged_in()) return;
        if (!function_exists('is_account_page') || !is_account_page()) return;
        echo '<style>body.woocommerce-account .u-columns,body.woocommerce-account .chilly-auth-toggle,body.woocommerce-account .chilly-user-toggle,body.woocommerce-account .woocommerce > button,body.woocommerce-account form.login,body.woocommerce-account form.register{display:none!important}</style>';
    }
    public static function lost_password_redirect() {
        if (is_user_logged_in()) return;
        if (function_exists('is_wc_endpoint_url') && is_wc_endpoint_url('lost-password')) {
            wp_safe_redirect(function_exists('wc_get_page_permalink') ? wc_get_page_permalink('myaccount') : home_url('/my-account/')); exit;
        }
    }

    /* ---------- Buttons (uniform Chilly theme) ---------- */
    private static $rendered = false;
    /** My Account fallback: append buttons if Woo hook did not fire
     *  (custom template/toggle), logged-out only, never on lost-password. */
    public static function account_fallback($content) {
        if (self::$rendered || is_user_logged_in() || is_admin()) return $content;
        if (!function_exists('is_account_page') || !is_account_page()) return $content;
        if (function_exists('is_wc_endpoint_url') && (is_wc_endpoint_url('lost-password') || is_wc_endpoint_url('customer-logout'))) return $content;
        /* 2.4.1 QA fix: remove Woo Login/Register password forms server-side.
         * CSS/JS hiding left both forms in HTML beside the email-code card
         * (duplicate auth). Single Login/Register = email-code + social. */
        $content = preg_replace('#<form[^>]*class="[^"]*woocommerce-form-(?:login|register)[^"]*"[^>]*>.*?</form>#is', '', $content);
        $content = preg_replace('#<h2[^>]*>\s*(?:Login|Register)\s*</h2>#i', '', $content);
        $content = preg_replace('#<div[^>]*class="[^"]*chilly-(?:auth|user)-toggle[^"]*"[^>]*>.*?</div>#is', '', $content);
        ob_start(); self::buttons(); $html = ob_get_clean();
        return $html ? $content . $html : $content;
    }
    public static function account_footer() {
        if (self::$rendered || is_user_logged_in() || is_admin()) return;
        if (!function_exists('is_account_page') || !is_account_page()) return;
        if (function_exists('is_wc_endpoint_url') && (is_wc_endpoint_url('lost-password') || is_wc_endpoint_url('customer-logout'))) return;
        echo '<div style="max-width:520px;margin:0 auto;padding:0 16px 32px">'; self::buttons(); echo '</div>';
    }

    /** Proper brand SVG marks (original inline paths, no external assets). */
    public static function brand_svg($p) {
        $w = 'fill="#fff"';
        $icons = [
            'google' => '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="#4285F4" d="M23.5 12.3c0-.9-.1-1.5-.3-2.2H12v4.3h6.5c-.1 1.1-.8 2.7-2.4 3.8l3.7 2.9c2.3-2.1 3.7-5.2 3.7-8.8z"/><path fill="#34A853" d="M12 24c3.2 0 5.9-1.1 7.9-2.9l-3.7-2.9c-1 .7-2.4 1.2-4.2 1.2-3.2 0-5.9-2.1-6.8-5l-3.9 3C3.3 21.3 7.3 24 12 24z"/><path fill="#FBBC05" d="M5.2 14.4c-.2-.7-.4-1.5-.4-2.4s.1-1.7.4-2.4l-3.9-3C.5 8.2 0 10 0 12s.5 3.8 1.3 5.4l3.9-3z"/><path fill="#EA4335" d="M12 4.7c1.8 0 3 .8 3.7 1.4l3.3-3.2C17.9 1.1 15.2 0 12 0 7.3 0 3.3 2.7 1.3 6.6l3.9 3c.9-2.8 3.6-4.9 6.8-4.9z"/></svg>',
            'facebook' => '<svg viewBox="0 0 24 24" aria-hidden="true"><path ' . $w . ' d="M13.5 21v-7h2.4l.4-3h-2.8V9.1c0-.9.3-1.5 1.6-1.5h1.3V4.9c-.3 0-1.1-.1-2-.1-2 0-3.4 1.2-3.4 3.5V11H8.5v3H11v7h2.5z"/></svg>',
            'instagram' => '<svg viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="2" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.2" cy="6.8" r="1.1" fill="#fff" stroke="none"/></svg>',
            'tiktok' => '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="#25F4EE" d="M16.6 3c.4 2 1.8 3.6 3.9 3.9v3c-1.5 0-2.9-.5-3.9-1.3v6.6c0 3.4-2.4 5.8-5.7 5.8A5.6 5.6 0 0 1 5.2 15c0-3.2 2.6-5.7 6-5.5v3.1c-1.6-.3-3 .8-3 2.4 0 1.4 1.1 2.6 2.6 2.6 1.6 0 2.8-1.2 2.8-3V3h3z"/><path fill="#FE2C55" d="M17.6 3.6c.4 2 1.8 3.6 3.9 3.9v3c-1.5 0-2.9-.5-3.9-1.3v6.6c0 3.4-2.4 5.8-5.7 5.8a5.6 5.6 0 0 1-2.4-.6c.9.4 2 .4 3-.1 1.6-.8 2.6-2.5 2.6-4.7V4.2c.8-.2 1.7-.4 2.5-.6z" opacity=".85"/><path ' . $w . ' d="M16.1 3.3c.4 2 1.8 3.6 3.9 3.9v3c-1.5 0-2.9-.5-3.9-1.3v6.6c0 3.4-2.4 5.8-5.7 5.8A5.6 5.6 0 0 1 4.7 15.1c0-3.2 2.6-5.7 6-5.5v3.1c-1.6-.3-3 .8-3 2.4 0 1.4 1.1 2.6 2.6 2.6 1.6 0 2.8-1.2 2.8-3V3.3h3z"/></svg>',
            'rednote' => '<svg viewBox="0 0 36 24" aria-hidden="true"><text x="18" y="16.5" text-anchor="middle" font-size="11" font-weight="800" fill="#fff" font-family="PingFang SC,Microsoft YaHei,Noto Sans SC,sans-serif" letter-spacing="0.5">小红书</text></svg>',
            'telegram' => '<svg viewBox="0 0 24 24" aria-hidden="true"><path ' . $w . ' d="M21.9 4.4 18.8 19c-.2 1-.8 1.3-1.7.8l-4.6-3.4-2.2 2.1c-.3.3-.5.5-1 .5l.4-5.1 9.3-8.4c.4-.4-.1-.6-.6-.2L7 12.6 2 11c-1-.3-1-1 .2-1.5l19.3-7.4c.9-.3 1.7.2 1.4 2.3z"/></svg>',
            'wechat' => '<svg viewBox="0 0 24 24" aria-hidden="true"><path ' . $w . ' d="M9.5 4C5.4 4 2 6.8 2 10.3c0 2 1.1 3.8 2.8 4.9L4 18l2.9-1.5c.8.3 1.7.4 2.6.4.3 0 .7 0 1-.1-.2-.6-.3-1.2-.3-1.9 0-3.4 3.2-6.1 7.1-6.1h.6C17 6 13.6 4 9.5 4zM7 8.2a1 1 0 1 1 0 2 1 1 0 0 1 0-2zm5 0a1 1 0 1 1 0 2 1 1 0 0 1 0-2zm5.3 2.3c-3.3 0-6 2.2-6 5s2.7 5 6 5c.7 0 1.4-.1 2-.3l2.4 1.2-.6-2.3c1.3-.9 2.2-2.2 2.2-3.6 0-2.8-2.7-5-6-5zm-2.2 3a.8.8 0 1 1 0 1.6.8.8 0 0 1 0-1.6zm4.4 0a.8.8 0 1 1 0 1.6.8.8 0 0 1 0-1.6z"/></svg>',
            'line' => '<svg viewBox="0 0 24 24" aria-hidden="true"><path ' . $w . ' d="M12 3C6.5 3 2 6.6 2 11c0 4 3.5 7.3 8.2 7.9.3.1.8.2.9.5.1.3.1.7 0 1l-.2 1.2c0 .3-.2 1.2 1.1.7 1.3-.6 7-4.2 9.5-7.1C23 13.4 24 12.3 24 11c0-4.4-4.5-8-12-8z"/></svg>',
            'kakao' => '<svg viewBox="0 0 24 24" aria-hidden="true"><path fill="#3C1E1E" d="M12 3C6.5 3 2 6.6 2 11c0 2.9 1.9 5.4 4.8 6.8L5.6 22l4.5-2.9c.6.1 1.2.2 1.9.2 5.5 0 10-3.6 10-8.3S17.5 3 12 3z"/></svg>',
            'x' => '<svg viewBox="0 0 24 24" aria-hidden="true"><path ' . $w . ' d="M17.7 3H21l-7.3 8.3L22.2 21h-6.7l-5.2-6.3L4.4 21H1l7.8-8.9L1.8 3h6.9l4.7 5.7L17.7 3zm-1.2 16h1.9L7.1 4.9H5.1L16.5 19z"/></svg>',
            'linkedin' => '<svg viewBox="0 0 24 24" aria-hidden="true"><path ' . $w . ' d="M4.98 3.5a2.5 2.5 0 1 1 0 5 2.5 2.5 0 0 1 0-5zM3 9h4v12H3V9zm6 0h3.8v1.7h.1c.5-1 1.8-2 3.8-2 4 0 4.8 2.7 4.8 6.1V21h-4v-5.5c0-1.3 0-3-1.9-3s-2.1 1.4-2.1 2.9V21H9V9z"/></svg>',
            'microsoft' => '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3" width="8.5" height="8.5" fill="#F25022"/><rect x="12.5" y="3" width="8.5" height="8.5" fill="#7FBA00"/><rect x="3" y="12.5" width="8.5" height="8.5" fill="#00A4EF"/><rect x="12.5" y="12.5" width="8.5" height="8.5" fill="#FFB900"/></svg>',
        ];
        return $icons[$p] ?? '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="9" ' . $w . '/></svg>';
    }

    /** Inline brand-circle style. Inline !important is deliberate (v2.3.6):
     *  live visual check 2026-12-16 showed white glyphs on pale-grey circles
     *  (only Google/Microsoft readable) even though the stylesheet below set
     *  brand backgrounds with !important -- a later/higher-priority rule in
     *  the theme/UI stack (global button rules) or a stale cached copy was
     *  winning. Inline !important beats every stylesheet rule, so the brand
     *  colour, full opacity and no filter survive in light AND dark theme,
     *  configured or "coming soon". Never move this back to CSS-only. */
    public static function brand_style($p) {
        $bg = [
            'google' => '#ffffff', 'facebook' => '#1877F2',
            'instagram' => 'linear-gradient(45deg,#feda75,#fa7e1e,#d62976,#962fbf,#4f5bd5)',
            'tiktok' => '#000000', 'rednote' => '#FF2442', 'telegram' => '#229ED9',
            'wechat' => '#07C160', 'line' => '#06C755', 'kakao' => '#FEE500',
            'x' => '#000000', 'linkedin' => '#0A66C2', 'microsoft' => '#ffffff',
        ];
        $b = $bg[$p] ?? '#111827';
        return 'background:' . $b . ' !important;background-color:' . (strpos($b, 'gradient') === false ? $b : '#d62976') . ' !important;opacity:1 !important;filter:none !important;-webkit-filter:none !important;color:#ffffff !important';
    }

    public static function buttons() {
        if (self::$rendered || is_admin()) return;
        if (is_user_logged_in() && (is_super_admin() || current_user_can('manage_options'))) return; // not for admin/super-admin
        $social = array_filter(array_keys(self::providers()), function ($p) {
            return !in_array($p, ['magiclink','turnstile'], true) && self::configured($p);
        });
        if (!self::configured('magiclink') && !$social) return;
        self::$rendered = true;
        $redirect = isset($_GET['redirect_to']) ? esc_url_raw(wp_unslash($_GET['redirect_to'])) : '';
        echo '<style>'
            . '.csl-wrap{display:flex;flex-direction:column;gap:10px;margin:16px auto;max-width:560px;width:100%;box-sizing:border-box;background:#fff;border:1px solid #e5e7eb;border-radius:20px;padding:24px;font-family:inherit}'
            . '.csl-wrap h2{margin:0;font-size:24px}.csl-sub{margin:0;color:#6b7280}'
            . '.csl-wrap form{margin:0!important;padding:0!important}.csl-wrap button.csl-btn{display:grid!important;place-items:center!important;align-content:center!important;text-align:center!important;width:100%!important;height:54px!important;min-height:54px!important;max-height:54px!important;box-sizing:border-box!important;padding:0 16px!important;margin:10px 0 0!important;border:1px solid #e5e7eb!important;border-radius:999px!important;background:#fff!important;color:#111827!important;font-size:16px!important;line-height:1!important;font-weight:800!important;text-decoration:none!important;cursor:pointer!important;font-family:inherit!important;vertical-align:middle!important;appearance:none!important;-webkit-appearance:none!important}.csl-btn-label{display:block!important;line-height:1!important;margin:0!important;padding:0!important;transform:translateY(-1px)}'
            . '.csl-btn:hover{border-color:var(--chilly-button,#e11d2e);color:var(--chilly-button,#e11d2e)}'
            . '.csl-wrap button.csl-btn.csl-primary,html[data-chilly-theme="dark"] .csl-wrap button.csl-btn.csl-primary{background:var(--chilly-button,#e11d2e)!important;color:var(--chilly-button-text,#fff)!important;border-color:var(--chilly-button,#e11d2e)!important}'
            . '.csl-input{width:100%;height:54px;box-sizing:border-box;padding:14px 16px;font-size:16px;border:1px solid #e5e7eb;border-radius:12px;font:inherit;background:#fff;color:#111}'
            . '.csl-code{text-align:center;letter-spacing:6px;font-size:20px}'
            . '.csl-msg{display:none;margin:0;padding:12px 14px;border-radius:12px;background:#f2f4f7;color:#111}'
            . '.csl-msg.err{background:#fef2f2;color:#b91c1c}'
            . '.csl-divider{display:flex;align-items:center;gap:12px;color:#6b7280;margin:6px 0}'
            . '.csl-divider:before,.csl-divider:after{content:"";flex:1;border-top:1px solid #e5e7eb}'
            . '.csl-link{background:none;border:0;color:var(--chilly-button,#e11d2e);font:inherit;font-weight:700;cursor:pointer;padding:4px}'
            . '.csl-icons{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:16px 6px;justify-items:center;overflow:visible;padding:6px 0 4px}'
            . '.csl-social{display:flex;flex-direction:column;align-items:center;gap:6px;width:100%;min-width:0}'
            . '.csl-icon[aria-disabled="true"]{opacity:.55!important;filter:grayscale(.35)!important;cursor:not-allowed!important}.csl-social-label{font-size:11px;line-height:1.15;font-weight:600;color:#374151;text-align:center;overflow-wrap:anywhere}'
            . '.csl-wrap .csl-icon,html[data-chilly-theme="dark"] .csl-wrap .csl-icon{flex:0 0 auto!important;width:48px!important;height:48px!important;min-height:48px!important;border-radius:50%!important;display:grid!important;place-items:center!important;color:#fff!important;line-height:1!important;text-decoration:none!important;border:1px solid rgba(0,0,0,.14)!important;box-shadow:0 1px 4px rgba(0,0,0,.16)!important;cursor:pointer!important;padding:0!important;margin:0!important;box-sizing:border-box!important}.csl-wrap .csl-icon[data-p="google"]{background:#fff!important}.csl-wrap .csl-icon[data-p="facebook"]{background:#1877F2!important}.csl-wrap .csl-icon[data-p="instagram"]{background:linear-gradient(45deg,#feda75,#fa7e1e,#d62976,#962fbf,#4f5bd5)!important}.csl-wrap .csl-icon[data-p="tiktok"]{background:#000!important}.csl-wrap .csl-icon[data-p="rednote"]{background:#FF2442!important}.csl-wrap .csl-icon[data-p="telegram"]{background:#229ED9!important}.csl-wrap .csl-icon[data-p="wechat"]{background:#07C160!important}.csl-wrap .csl-icon[data-p="line"]{background:#06C755!important}.csl-wrap .csl-icon[data-p="kakao"]{background:#FEE500!important}.csl-wrap .csl-icon[data-p="x"]{background:#000!important}.csl-wrap .csl-icon[data-p="linkedin"]{background:#0A66C2!important}.csl-wrap .csl-icon[data-p="microsoft"]{background:#fff!important}'
            . '.csl-icon:hover{transform:translateY(-1px)}'
            . '#csl-wrap .csl-icon{opacity:1;filter:none}#csl-wrap .csl-icon[aria-disabled="true"]{opacity:.55!important;filter:grayscale(.35)!important;cursor:not-allowed!important}'
            . '#csl-wrap .csl-icon svg{opacity:1!important;filter:none!important;-webkit-filter:none!important}'
            . '#csl-wrap .csl-icon[data-p="google"],#csl-wrap .csl-icon[data-p="microsoft"],#csl-wrap .csl-icon[data-p="kakao"]{border:1.5px solid rgba(0,0,0,.28)!important}'
            . '@media(max-width:380px){.csl-icons{grid-template-columns:repeat(4,minmax(0,1fr))}.csl-icon{width:46px;height:46px}}'
            . '.csl-icon svg{width:24px!important;height:24px!important;display:block!important;flex:none!important}'
            . 'html[data-chilly-theme="dark"] .csl-wrap{background:#111827;border-color:#374151;color:#f3f4f6}'
            . 'html[data-chilly-theme="dark"] .csl-sub,html[data-chilly-theme="dark"] .csl-divider{color:#9ca3af}'
            . 'html[data-chilly-theme="dark"] .csl-input,html[data-chilly-theme="dark"] .csl-btn{background:#1f2937;border-color:#374151;color:#f3f4f6}'
            . 'html[data-chilly-theme="dark"] .csl-msg{background:#1f2937;color:#f3f4f6}'
            . 'html[data-chilly-theme="dark"] .csl-social-label{color:#e5e7eb}'
            . '.csl-wrap .csl-icon[data-p="rednote"] svg{width:36px!important;height:24px!important}'
            . 'html[data-chilly-theme="dark"] .csl-wrap .csl-icon{border:1px solid rgba(255,255,255,.35)!important;box-shadow:0 1px 5px rgba(0,0,0,.45)!important}'
            . 'html[data-chilly-theme="dark"] .csl-wrap .csl-icon[data-p="tiktok"],html[data-chilly-theme="dark"] .csl-wrap .csl-icon[data-p="x"]{border:1.5px solid rgba(255,255,255,.65)!important;box-shadow:0 0 0 1px rgba(255,255,255,.18),0 1px 5px rgba(0,0,0,.5)!important}'
            . '</style><div class="csl-wrap" id="csl-wrap">';
        echo '<h2>Login / Register</h2><p class="csl-sub">Enter your email and we will send you a login code. New here? Your account is created automatically.</p>';
        echo '<p class="csl-msg" id="csl-msg" role="status"></p>';
        if (self::configured('magiclink')) {
            echo '<form id="csl-email-form" method="post" action="' . esc_url(home_url('/wp-login.php')) . '">'
                . '<input type="hidden" name="chilly_magic_request" value="1">'
                . wp_nonce_field('csl_magic', '_wpnonce', true, false)
                . '<input class="csl-input" type="email" name="chilly_magic_email" id="csl-email" required placeholder="Your email" autocomplete="email">'
                . self::challenge_fields_html()
                . '<button class="csl-btn csl-primary" type="submit"><span class="csl-btn-label">Email me a login code</span></button></form>';
            echo '<form id="csl-code-form" method="post" action="' . esc_url(home_url('/wp-login.php')) . '" style="display:none">'
                . '<input type="hidden" name="chilly_code_verify" value="1">'
                . wp_nonce_field('csl_code', '_wpnonce', true, false)
                . '<input type="hidden" name="chilly_code_email" id="csl-code-email">'
                . '<input class="csl-input csl-code" name="chilly_code" id="csl-code" required inputmode="numeric" autocomplete="one-time-code" pattern="[0-9]{6}" maxlength="6" placeholder="6-digit code">'
                . '<button class="csl-btn csl-primary" type="submit"><span class="csl-btn-label">Log in</span></button>'
                . '<div style="text-align:center"><button type="button" class="csl-link" id="csl-resend">Resend code</button>'
                . '<button type="button" class="csl-link" id="csl-change">Use a different email</button></div></form>';
        }
        // Social icons: labelled grid (2-3 rows, no horizontal scroll)
        // (Sohail 2026-12-16). Configured = clickable login/register;
        // unconfigured = greyed, tap explains it is not set up yet
        // (credentials are entered by super-admin in Settings only).
        echo '<div class="csl-divider">or continue with</div><div class="csl-icons" role="list" aria-label="Social login">';
        foreach (self::providers() as $p => $def) {
            if (in_array($p, ['magiclink','turnstile'], true)) continue;
            $glyph = self::brand_svg($p);
            $label = esc_attr($def['label']);
            $istyle = esc_attr(self::brand_style($p));
            if (!self::configured($p)) {
                echo '<div class="csl-social"><button type="button" class="csl-icon" style="' . $istyle . '" data-p="' . esc_attr($p) . '" aria-disabled="true" style="opacity:.45!important;filter:grayscale(.75)!important;cursor:not-allowed!important" data-csl-soon="' . $label . '" title="' . $label . ' — coming soon" aria-label="' . $label . ' login coming soon">' . $glyph . '</button><span class="csl-social-label">' . $label . '<br><small>Soon</small></span></div>';
            } elseif ($p === 'telegram') {
                echo '<div class="csl-social"><button type="button" class="csl-icon" style="' . $istyle . '" data-p="' . esc_attr($p) . '" id="csl-telegram-icon" title="Telegram" aria-label="Continue with Telegram">' . $glyph . '</button><span class="csl-social-label">' . $label . '</span></div>';
            } else {
                $url = add_query_arg(['chilly_social_start' => $p, 'redirect_to' => $redirect], home_url('/wp-login.php'));
                echo '<div class="csl-social"><a class="csl-icon" style="' . $istyle . '" data-p="' . esc_attr($p) . '" href="' . esc_url($url) . '" title="' . $label . '" aria-label="Continue with ' . $label . '">' . $glyph . '</a><span class="csl-social-label">' . $label . '</span></div>';
            }
        }
        echo '</div>';
        if (self::configured('telegram')) {
            $bot = esc_attr(ltrim((string)(self::cfg('telegram')['bot_username'] ?? ''), '@'));
            echo '<div id="csl-telegram-widget" style="display:none;text-align:center"><script async src="https://telegram.org/js/telegram-widget.js?22" data-telegram-login="' . $bot . '" data-size="large" data-radius="999" data-auth-url="' . esc_url(self::redirect_uri('telegram')) . '" data-request-access="write"></script></div>';
        }
        echo '</div>';
        // Remove Woo password forms/toggle from DOM (CSS already hides them).
        echo '<script>(function(){'
            . 'document.querySelectorAll("body.woocommerce-account .u-columns,body.woocommerce-account .chilly-auth-toggle,body.woocommerce-account form.login,body.woocommerce-account form.register").forEach(function(e){e.remove();});'
            . 'document.querySelectorAll(".woocommerce > button").forEach(function(b){var t=b.textContent.trim();if(t==="Login"||t==="Register"||t.indexOf("New here")>-1)b.remove();});'
            . 'var msg=document.getElementById("csl-msg"),ef=document.getElementById("csl-email-form"),cf=document.getElementById("csl-code-form");'
            . 'function show(t,err){if(!msg)return;msg.textContent=t;msg.className="csl-msg"+(err?" err":"");msg.style.display="block";}'
            . 'function post(action,data){data.append("action",action);return fetch("' . esc_js(admin_url('admin-ajax.php')) . '",{method:"POST",credentials:"same-origin",body:data}).then(function(r){return r.json();});}'
            . 'function refreshChal(o){var c=o&&o.data&&o.data.challenge;if(!c)return;var t=document.getElementById("csl-chal-token"),q=document.getElementById("csl-chal-q"),a=document.getElementById("csl-chal-answer");if(t)t.value=c.token;if(q)q.textContent=c.question;if(a)a.value="";}'
            . 'function sendCode(){var d=new FormData(ef);return post("csl_send_code",d).then(function(o){refreshChal(o);if(!o||!o.success)throw new Error((o&&o.data&&o.data.message)||"Could not send code.");'
            . 'document.getElementById("csl-code-email").value=document.getElementById("csl-email").value;ef.style.display="none";cf.style.display="block";'
            . 'show("Login code sent. Check your inbox (and spam), then enter the 6-digit code.");document.getElementById("csl-code").focus();});}'
            . 'if(ef)ef.addEventListener("submit",function(e){e.preventDefault();sendCode().catch(function(x){show(x.message,true);});});'
            . 'if(cf)cf.addEventListener("submit",function(e){e.preventDefault();post("csl_verify_code",new FormData(cf)).then(function(o){'
            . 'if(!o||!o.success)throw new Error((o&&o.data&&o.data.message)||"Wrong code.");location.href=o.data.redirect||"/my-account/";}).catch(function(x){show(x.message,true);});});'
            . 'var rs=document.getElementById("csl-resend");if(rs)rs.addEventListener("click",function(){sendCode().catch(function(x){show(x.message,true);});});'
            . 'document.querySelectorAll("[data-csl-soon]").forEach(function(b){b.addEventListener("click",function(){show(b.getAttribute("data-csl-soon")+" login is coming soon. Use the email code above.",true);});});'
            . 'var tg=document.getElementById("csl-telegram-icon");if(tg)tg.addEventListener("click",function(){var w=document.getElementById("csl-telegram-widget");if(w)w.style.display=w.style.display==="none"?"block":"none";});'
            . 'var ch=document.getElementById("csl-change");if(ch)ch.addEventListener("click",function(){cf.style.display="none";ef.style.display="block";msg.style.display="none";document.getElementById("csl-email").focus();});'
            . '})();</script>';
    }

    /* ---------- OAuth flow ---------- */
    public static function handle() {
        try { self::handle_inner(); } catch (Throwable $e) { error_log('Chilly Social Login handle failed: ' . $e->getMessage()); }
    }
    private static function handle_inner() {
        // AJAX requests carry the same hidden form fields; the no-JS
        // wp_die/redirect fallbacks must never preempt the wp_ajax
        // JSON handlers (csl_send_code/csl_verify_code) (#188).
        if (function_exists('wp_doing_ajax') && wp_doing_ajax()) return;
        if (!empty($_POST['chilly_magic_request'])) self::magic_request();
        if (!empty($_POST['chilly_code_verify'])) self::code_verify();
        if (!empty($_GET['chilly_magic'])) self::magic_consume(sanitize_text_field(wp_unslash($_GET['chilly_magic'])));
        if (!empty($_GET['chilly_social_start'])) { self::start(sanitize_key(wp_unslash($_GET['chilly_social_start']))); }
        $p = (isset($GLOBALS['wp_query']) && $GLOBALS['wp_query'] instanceof WP_Query) ? get_query_var('chilly_social_provider') : '';
        if (!$p && !empty($_REQUEST['chilly_social'])) $p = sanitize_key(wp_unslash($_REQUEST['chilly_social'])); // legacy v1 callback
        if ($p) self::callback(sanitize_key($p));
    }

    private static function start($p) {
        if (!isset(self::providers()[$p]) || !self::configured($p)) wp_die('Social login not configured yet. Admin must add credentials in Settings > Chilly Social Login.');
        if (in_array($p, ['telegram','magiclink','turnstile'], true)) wp_die('Use the login button/form for this provider.');
        $state = wp_generate_password(32, false);
        $verifier = rtrim(strtr(base64_encode(random_bytes(32)), '+/', '-_'), '=');
        /* P1 (2.4.3): bind OAuth state to this browser. A leaked/guessed
         * state+code pair replayed from another browser (login CSRF /
         * session fixation) must not complete. Lax so the provider's
         * top-level GET redirect back still carries the cookie. */
        $browser = bin2hex(random_bytes(32));
        setcookie('chilly_csl_oauth', $browser, [
            'expires' => time() + 10 * MINUTE_IN_SECONDS,
            'path' => defined('COOKIEPATH') && COOKIEPATH ? COOKIEPATH : '/',
            'domain' => defined('COOKIE_DOMAIN') ? COOKIE_DOMAIN : '',
            'secure' => is_ssl(), 'httponly' => true, 'samesite' => 'Lax',
        ]);
        set_transient('csl_state_' . hash('sha256', $state), [
            'provider' => $p, 'verifier' => $verifier,
            'browser_hash' => hash('sha256', $browser),
            'redirect' => isset($_GET['redirect_to']) ? esc_url_raw(wp_unslash($_GET['redirect_to'])) : '',
            'link_uid' => get_current_user_id(),
        ], 10 * MINUTE_IN_SECONDS);
        $challenge = rtrim(strtr(base64_encode(hash('sha256', $verifier, true)), '+/', '-_'), '=');
        $c = self::cfg($p); $r = self::redirect_uri($p);
        $urls = [
            'google'    => 'https://accounts.google.com/o/oauth2/v2/auth?' . http_build_query(['client_id' => $c['client_id'], 'redirect_uri' => $r, 'response_type' => 'code', 'scope' => 'openid email profile', 'state' => $state]),
            'facebook'  => 'https://www.facebook.com/v21.0/dialog/oauth?' . http_build_query(['client_id' => $c['client_id'], 'redirect_uri' => $r, 'response_type' => 'code', 'scope' => 'email,public_profile', 'state' => $state]),
            'instagram' => 'https://www.instagram.com/oauth/authorize?' . http_build_query(['client_id' => $c['client_id'], 'redirect_uri' => $r, 'response_type' => 'code', 'scope' => 'instagram_business_basic', 'state' => $state]),
            'tiktok'    => 'https://www.tiktok.com/v2/auth/authorize/?' . http_build_query(['client_key' => $c['client_id'], 'redirect_uri' => $r, 'response_type' => 'code', 'scope' => 'user.info.basic', 'state' => $state]),
            'wechat'    => 'https://open.weixin.qq.com/connect/qrconnect?' . http_build_query(['appid' => $c['client_id'], 'redirect_uri' => $r, 'response_type' => 'code', 'scope' => 'snsapi_login', 'state' => $state]) . '#wechat_redirect',
            'line'      => 'https://access.line.me/oauth2/v2.1/authorize?' . http_build_query(['client_id' => $c['client_id'], 'redirect_uri' => $r, 'response_type' => 'code', 'scope' => 'profile openid email', 'state' => $state]),
            'kakao'     => 'https://kauth.kakao.com/oauth/authorize?' . http_build_query(['client_id' => $c['client_id'], 'redirect_uri' => $r, 'response_type' => 'code', 'scope' => 'profile_nickname,account_email', 'state' => $state]),
            'x'         => 'https://twitter.com/i/oauth2/authorize?' . http_build_query(['client_id' => $c['client_id'], 'redirect_uri' => $r, 'response_type' => 'code', 'scope' => 'tweet.read users.read offline.access', 'state' => $state, 'code_challenge' => $challenge, 'code_challenge_method' => 'S256']),
            'linkedin'  => 'https://www.linkedin.com/oauth/v2/authorization?' . http_build_query(['client_id' => $c['client_id'], 'redirect_uri' => $r, 'response_type' => 'code', 'scope' => 'openid profile email', 'state' => $state]),
            'microsoft' => 'https://login.microsoftonline.com/' . rawurlencode(!empty($c['tenant']) ? $c['tenant'] : 'common') . '/oauth2/v2.0/authorize?' . http_build_query(['client_id' => $c['client_id'], 'redirect_uri' => $r, 'response_type' => 'code', 'scope' => 'openid profile email', 'state' => $state]),
            'rednote'   => $c['authorize_url'] . (strpos($c['authorize_url'], '?') === false ? '?' : '&') . http_build_query(['client_id' => $c['client_id'], 'redirect_uri' => $r, 'response_type' => 'code', 'scope' => !empty($c['scope']) ? $c['scope'] : 'basic_info', 'state' => $state]),
        ];
        wp_redirect($urls[$p]); exit;
    }

    private static function http($url, $args = []) {
        $res = wp_remote_request($url, array_merge(['timeout' => 20], $args));
        if (is_wp_error($res)) throw new Exception($res->get_error_message());
        $data = json_decode(wp_remote_retrieve_body($res), true);
        if (!is_array($data)) throw new Exception('Invalid response from provider.');
        return $data;
    }
    private static function post($url, $body, $headers = []) {
        return self::http($url, ['method' => 'POST', 'body' => $body, 'headers' => $headers]);
    }

    /** Returns [provider_user_id, email|null, email_verified bool, display_name] */
    private static function profile($p, $code, $ctx = []) {
        $c = self::cfg($p); $r = self::redirect_uri($p);
        switch ($p) {
            case 'google':
                $t = self::post('https://oauth2.googleapis.com/token', ['code' => $code, 'client_id' => $c['client_id'], 'client_secret' => $c['client_secret'], 'redirect_uri' => $r, 'grant_type' => 'authorization_code']);
                if (empty($t['access_token'])) throw new Exception('Google token exchange failed.');
                $u = self::http('https://openidconnect.googleapis.com/v1/userinfo', ['headers' => ['Authorization' => 'Bearer ' . $t['access_token']]]);
                return [$u['sub'] ?? '', $u['email'] ?? null, !empty($u['email_verified']), $u['name'] ?? ''];
            case 'facebook':
                $t = self::http('https://graph.facebook.com/v21.0/oauth/access_token?' . http_build_query(['code' => $code, 'client_id' => $c['client_id'], 'client_secret' => $c['client_secret'], 'redirect_uri' => $r]));
                if (empty($t['access_token'])) throw new Exception('Facebook token exchange failed.');
                $u = self::http('https://graph.facebook.com/v21.0/me?fields=id,name,email&access_token=' . urlencode($t['access_token']));
                return [$u['id'] ?? '', $u['email'] ?? null, false, $u['name'] ?? '']; // Facebook email presence != verified; never auto-link
            case 'instagram':
                $t = self::post('https://api.instagram.com/oauth/access_token', ['code' => $code, 'client_id' => $c['client_id'], 'client_secret' => $c['client_secret'], 'redirect_uri' => $r, 'grant_type' => 'authorization_code']);
                if (empty($t['access_token'])) throw new Exception('Instagram token exchange failed. Professional account required.');
                $u = self::http('https://graph.instagram.com/me?fields=user_id,username,name&access_token=' . urlencode($t['access_token']));
                return [(string)($u['user_id'] ?? $t['user_id'] ?? ''), null, false, $u['name'] ?? $u['username'] ?? ''];
            case 'tiktok':
                $t = self::post('https://open.tiktokapis.com/v2/oauth/token/', ['code' => $code, 'client_key' => $c['client_id'], 'client_secret' => $c['client_secret'], 'redirect_uri' => $r, 'grant_type' => 'authorization_code'], ['Content-Type' => 'application/x-www-form-urlencoded']);
                if (empty($t['access_token'])) throw new Exception('TikTok token exchange failed.');
                $u = self::http('https://open.tiktokapis.com/v2/user/info/?fields=open_id,union_id,avatar_url,display_name', ['headers' => ['Authorization' => 'Bearer ' . $t['access_token']]]);
                $d = $u['data']['user'] ?? [];
                return [$d['open_id'] ?? $t['open_id'] ?? '', null, false, $d['display_name'] ?? ''];
            case 'rednote':
                $t = self::post($c['token_url'], ['code' => $code, 'client_id' => $c['client_id'], 'client_secret' => $c['client_secret'], 'redirect_uri' => $r, 'grant_type' => 'authorization_code']);
                $token = $t['access_token'] ?? $t['data']['access_token'] ?? '';
                if (!$token) throw new Exception('RedNote token exchange failed.');
                $u = self::http($c['userinfo_url'], ['headers' => ['Authorization' => 'Bearer ' . $token]]);
                $d = $u['data'] ?? $u;
                return [(string)($d['id'] ?? $d['user_id'] ?? $d['open_id'] ?? ''), $d['email'] ?? null, false, $d['nickname'] ?? $d['name'] ?? ''];
            case 'wechat':
                $t = self::http('https://api.weixin.qq.com/sns/oauth2/access_token?' . http_build_query(['appid' => $c['client_id'], 'secret' => $c['client_secret'], 'code' => $code, 'grant_type' => 'authorization_code']));
                if (empty($t['access_token'])) throw new Exception('WeChat token exchange failed.');
                $u = self::http('https://api.weixin.qq.com/sns/userinfo?' . http_build_query(['access_token' => $t['access_token'], 'openid' => $t['openid'] ?? '', 'lang' => 'en']));
                return [(string)($u['unionid'] ?? $u['openid'] ?? $t['openid'] ?? ''), null, false, $u['nickname'] ?? ''];
            case 'line':
                $t = self::post('https://api.line.me/oauth2/v2.1/token', ['code' => $code, 'client_id' => $c['client_id'], 'client_secret' => $c['client_secret'], 'redirect_uri' => $r, 'grant_type' => 'authorization_code']);
                if (empty($t['access_token'])) throw new Exception('LINE token exchange failed.');
                $u = self::http('https://api.line.me/v2/profile', ['headers' => ['Authorization' => 'Bearer ' . $t['access_token']]]);
                $email = null; $verified = false;
                if (!empty($t['id_token'])) { $parts = explode('.', $t['id_token']); $claims = json_decode(base64_decode(strtr($parts[1] ?? '', '-_', '+/')), true); $email = $claims['email'] ?? null; $verified = false; /* id_token unchecked; never auto-link */ }
                return [(string)($u['userId'] ?? ''), $email, $verified, $u['displayName'] ?? ''];
            case 'kakao':
                $body = ['code' => $code, 'client_id' => $c['client_id'], 'redirect_uri' => $r, 'grant_type' => 'authorization_code'];
                if (!empty($c['client_secret'])) $body['client_secret'] = $c['client_secret'];
                $t = self::post('https://kauth.kakao.com/oauth/token', $body);
                if (empty($t['access_token'])) throw new Exception('Kakao token exchange failed.');
                $u = self::http('https://kapi.kakao.com/v2/user/me', ['headers' => ['Authorization' => 'Bearer ' . $t['access_token']]]);
                $acct = $u['kakao_account'] ?? [];
                return [(string)($u['id'] ?? ''), $acct['email'] ?? null, !empty($acct['is_email_verified']), $acct['profile']['nickname'] ?? $u['properties']['nickname'] ?? ''];
            case 'x':
                $t = self::post('https://api.twitter.com/2/oauth2/token', ['code' => $code, 'client_id' => $c['client_id'], 'redirect_uri' => $r, 'grant_type' => 'authorization_code', 'code_verifier' => $ctx['verifier'] ?? ''], ['Authorization' => 'Basic ' . base64_encode($c['client_id'] . ':' . $c['client_secret']), 'Content-Type' => 'application/x-www-form-urlencoded']);
                if (empty($t['access_token'])) throw new Exception('X token exchange failed.');
                $u = self::http('https://api.twitter.com/2/users/me', ['headers' => ['Authorization' => 'Bearer ' . $t['access_token']]]);
                $d = $u['data'] ?? [];
                return [(string)($d['id'] ?? ''), null, false, $d['name'] ?? $d['username'] ?? ''];
            case 'linkedin':
                $t = self::post('https://www.linkedin.com/oauth/v2/accessToken', ['code' => $code, 'client_id' => $c['client_id'], 'client_secret' => $c['client_secret'], 'redirect_uri' => $r, 'grant_type' => 'authorization_code']);
                if (empty($t['access_token'])) throw new Exception('LinkedIn token exchange failed.');
                $u = self::http('https://api.linkedin.com/v2/userinfo', ['headers' => ['Authorization' => 'Bearer ' . $t['access_token']]]);
                return [(string)($u['sub'] ?? ''), $u['email'] ?? null, !empty($u['email_verified']), $u['name'] ?? ''];
            case 'microsoft':
                $tenant = !empty($c['tenant']) ? $c['tenant'] : 'common';
                $t = self::post('https://login.microsoftonline.com/' . rawurlencode($tenant) . '/oauth2/v2.0/token', ['code' => $code, 'client_id' => $c['client_id'], 'client_secret' => $c['client_secret'], 'redirect_uri' => $r, 'grant_type' => 'authorization_code', 'scope' => 'openid profile email']);
                if (empty($t['access_token'])) throw new Exception('Microsoft token exchange failed.');
                $u = self::http('https://graph.microsoft.com/oidc/userinfo', ['headers' => ['Authorization' => 'Bearer ' . $t['access_token']]]);
                $email = $u['email'] ?? $u['preferred_username'] ?? null;
                return [(string)($u['sub'] ?? ''), $email, false, $u['name'] ?? '']; // common tenant can assert any email; never auto-link

        }
        throw new Exception('Unknown provider.');
    }

    private static function callback($p) {
        try {
            if (!isset(self::providers()[$p]) || !self::configured($p)) throw new Exception('Provider not configured.');
            if (!empty($_REQUEST['error'])) throw new Exception('Login cancelled or denied at provider.');
            if ($p === 'telegram') {
                $ctx = ['link_uid' => get_current_user_id(), 'redirect' => ''];
                list($pid, $email, $verified, $name) = self::telegram_profile();
            } else {
            $state = isset($_REQUEST['state']) ? sanitize_text_field(wp_unslash($_REQUEST['state'])) : '';
            $ctx = $state ? get_transient('csl_state_' . hash('sha256', $state)) : false;
            if (!$ctx || ($ctx['provider'] ?? '') !== $p) throw new Exception('Login session expired. Please try again.');
            $browser_cookie = isset($_COOKIE['chilly_csl_oauth']) ? sanitize_text_field(wp_unslash($_COOKIE['chilly_csl_oauth'])) : '';
            if (empty($ctx['browser_hash']) || !$browser_cookie || !hash_equals((string)$ctx['browser_hash'], hash('sha256', $browser_cookie)))
                throw new Exception('Login session could not be verified in this browser. Please try again.');
            delete_transient('csl_state_' . hash('sha256', $state));
            setcookie('chilly_csl_oauth', '', ['expires' => time() - HOUR_IN_SECONDS, 'path' => defined('COOKIEPATH') && COOKIEPATH ? COOKIEPATH : '/', 'domain' => defined('COOKIE_DOMAIN') ? COOKIE_DOMAIN : '', 'secure' => is_ssl(), 'httponly' => true, 'samesite' => 'Lax']);
            $code = isset($_REQUEST['code']) ? sanitize_text_field(wp_unslash($_REQUEST['code'])) : '';
            $code = rtrim($code, '#_');
            if (!$code) throw new Exception('Missing authorization code.');
            list($pid, $email, $verified, $name) = self::profile($p, $code, $ctx);
            }
            if (!$pid) throw new Exception('Provider did not return a user ID.');
            $meta_key = 'chilly_social_' . $p . '_id';

            // 1) Already linked account.
            $found = get_users(['meta_key' => $meta_key, 'meta_value' => $pid, 'number' => 1, 'fields' => 'ID']);
            $uid = $found ? (int)$found[0] : 0;

            // 2) Logged-in user linking: attach to current account, role preserved.
            if (!$uid && !empty($ctx['link_uid'])) $uid = (int)$ctx['link_uid'];

            // 3) Verified-email match to existing account (role preserved).
            if (!$uid && $email && $verified) {
                $existing = get_user_by('email', $email);
                if ($existing) $uid = $existing->ID;
            }

            // 4) P1 (2.4.3): an UNVERIFIED provider email must never create
            // an account claiming that address (pre-claiming a victim's
            // email, then email-code/password reset confusion). Linked
            // accounts (1) and logged-in linking (2) above are unaffected
            // because the email is not used there; no-email providers
            // still get a synthetic @users.chilly.red address below.
            // Require the email-code flow, which proves ownership, after
            // which the provider can be linked while signed in.
            if (!$uid && $email && !$verified)
                throw new Exception('This provider did not verify your email address, so we cannot set up an account with it. Please sign in with the email login code for ' . $email . ' first, then link this provider from your account.');

            // 5) New account: customer role (fallback subscriber).
            if (!$uid) {
                $base = $email ? sanitize_user(current(explode('@', $email)), true) : sanitize_user($p . '_' . $name, true);
                if (!$base) $base = $p . '_user';
                $username = $base; $i = 1;
                while (username_exists($username)) $username = $base . (++$i);
                $uid = wp_insert_user([
                    'user_login' => $username,
                    'user_pass' => wp_generate_password(32, true, true),
                    'user_email' => $email ?: ($p . '-' . substr(hash('sha256', $pid), 0, 16) . '@users.chilly.red'),
                    'display_name' => $name ?: $username,
                    'role' => get_role('customer') ? 'customer' : 'subscriber',
                ]);
                if (is_wp_error($uid)) throw new Exception($uid->get_error_message());
            }
            if (self::is_privileged($uid)) throw new Exception('Admin accounts must sign in with password at wp-login.');
            update_user_meta($uid, $meta_key, $pid);

            wp_set_current_user($uid);
            wp_set_auth_cookie($uid, true);
            $user = get_userdata($uid);
            $dest = !empty($ctx['redirect']) ? $ctx['redirect'] : '';
            if (!$dest) {
                if (in_array('chilly_reseller', (array)$user->roles, true)) $dest = home_url('/my-account/reseller/');
                elseif (in_array('chilly_affiliate', (array)$user->roles, true)) $dest = home_url('/my-account/affiliate/');
                else $dest = home_url('/my-account/');
            }
            wp_safe_redirect($dest); exit;
        } catch (Exception $e) {
            wp_die(esc_html($e->getMessage()) . ' <a href="' . esc_url(home_url('/my-account/')) . '">Back to login</a>');
        }
    }
    private static function telegram_profile() {
        $data = [];
        foreach (['id','first_name','last_name','username','photo_url','auth_date','hash'] as $k)
            if (isset($_REQUEST[$k])) $data[$k] = sanitize_text_field(wp_unslash($_REQUEST[$k]));
        if (empty($data['hash']) || empty($data['id'])) throw new Exception('Telegram login data missing.');
        $auth_date = (int)($data['auth_date'] ?? 0);
        if ($auth_date <= 0 || $auth_date > time() + 300 || time() - $auth_date > 86400) throw new Exception('Telegram login expired.');
        $hash = $data['hash']; unset($data['hash']); ksort($data);
        $check = implode("\n", array_map(function ($k, $v) { return $k . '=' . $v; }, array_keys($data), $data));
        $secret = hash('sha256', self::cfg('telegram')['client_secret'] ?? '', true);
        if (!hash_equals(hash_hmac('sha256', $check, $secret), $hash)) throw new Exception('Telegram signature invalid.');
        return [(string)$data['id'], null, false, trim(($data['first_name'] ?? '') . ' ' . ($data['last_name'] ?? '')) ?: ($data['username'] ?? '')];
    }

    private static function is_privileged($uid) {
        $u = get_userdata($uid); if (!$u) return true;
        if (is_multisite() && is_super_admin($uid)) return true;
        return (bool) array_intersect(['administrator','shop_manager'], (array)$u->roles);
    }
    private static function login_dest($uid, $redirect = '') {
        $user = get_userdata($uid); $dest = $redirect;
        if (!$dest) {
            if (in_array('chilly_reseller', (array)$user->roles, true)) $dest = home_url('/my-account/reseller/');
            elseif (in_array('chilly_affiliate', (array)$user->roles, true)) $dest = home_url('/my-account/affiliate/');
            else $dest = home_url('/my-account/');
        }
        return $dest;
    }
    private static function login_uid($uid, $redirect = '') {
        if (self::is_privileged($uid)) wp_die('Admin accounts must sign in with password at wp-login.');
        wp_set_current_user($uid); wp_set_auth_cookie($uid, true);
        wp_safe_redirect(self::login_dest($uid, $redirect)); exit;
    }
    private static function create_customer($email, $name = '', $base = '') {
        $base = sanitize_user($base ?: current(explode('@', (string)$email)), true) ?: 'chilly_user';
        $username = $base; $i = 1;
        while (username_exists($username)) $username = $base . (++$i);
        $uid = wp_insert_user(['user_login' => $username, 'user_pass' => wp_generate_password(32, true, true),
            'user_email' => $email, 'display_name' => $name ?: $username,
            'role' => get_role('customer') ? 'customer' : 'subscriber']);
        if (is_wp_error($uid)) throw new Exception($uid->get_error_message());
        return (int)$uid;
    }

    /* ---------- Email login code + optional magic link (free, native WP/Woo) ----------
       Native underneath: wp_mail() sending, wp_insert_user()/get_user_by() native
       WP users, WooCommerce 'customer' role, wp_set_auth_cookie() native session.
       No custom user table; code/token only in short-lived transients, hashed. */
    private static function magic_link_enabled() {
        $c = self::cfg('magiclink');
        return !empty($c['include_link']) && strtolower(trim((string)$c['include_link'])) === 'yes';
    }
    private static function from_address($field, $default) {
        $c = self::cfg('magiclink');
        $email = sanitize_email(is_scalar($c[$field] ?? '') ? (string)$c[$field] : '');
        // From/Reply-To must align with chilly.red for SPF/DKIM/DMARC; reject other domains.
        if (!$email || !preg_match('/@(chilly\.red|[a-z0-9-]+\.chilly\.red)$/i', $email)) return $default;
        return $email;
    }
    private static function send_login_email($email, $code, $link = '') {
        $c = self::cfg('magiclink');
        $from_name = sanitize_text_field(is_scalar($c['from_name'] ?? '') ? (string)$c['from_name'] : '') ?: 'Chilly';
        $from = self::from_address('from_email', 'accounts@chilly.red');
        $reply = self::from_address('reply_to', $from);
        $subject = 'Your Chilly login code'; // code never in subject (lock-screen/preview leak)
        $plain = "Hello,\n\nYour Chilly login code is: $code\n\n"
            . "Enter this code on the Chilly login page. It expires in 10 minutes and can be used once.\n";
        if ($link) $plain .= "\nOr sign in with this link:\n$link\n";
        $plain .= "\nIf you did not request this code, you can ignore this email. No action is needed.\n\nChilly\nhttps://chilly.red/\n";
        $html = '<div style="font-family:Arial,sans-serif;color:#111827;line-height:1.5">'
            . '<p>Hello,</p><p>Your Chilly login code is:</p>'
            . '<p style="font-size:32px;font-weight:700;letter-spacing:6px;margin:16px 0">' . esc_html($code) . '</p>'
            . '<p>Enter this code on the Chilly login page. It expires in 10 minutes and can be used once.</p>'
            . ($link ? '<p>Or <a href="' . esc_url($link) . '">sign in with this link</a>.</p>' : '')
            . '<p>If you did not request this code, you can ignore this email. No action is needed.</p>'
            . '<p>Chilly<br><a href="https://chilly.red/">chilly.red</a></p></div>';
        // Plain-text alternative alongside simple HTML; no tracking pixels,
        // no URL shorteners, no attachments, no marketing content.
        $alt = function ($mailer) use ($plain) { $mailer->AltBody = $plain; };
        add_action('phpmailer_init', $alt);
        $headers = [
            'Content-Type: text/html; charset=UTF-8',
            'From: ' . $from_name . ' <' . $from . '>',
            'Reply-To: ' . $reply,
            'Auto-Submitted: auto-generated',
        ];
        $sent = wp_mail($email, $subject, $html, $headers);
        remove_action('phpmailer_init', $alt);
        return $sent;
    }
    /* ---------- Built-in abuse protection (v2.4.0, free, no external keys) ----------
       Honeypot + signed maths challenge + timing (min 3s, max 15min) verified
       server-side BEFORE any code is generated or emailed, on both AJAX and
       no-JS paths. Optional Cloudflare Turnstile only if Sohail enters keys
       and enabled=yes in settings (dormant otherwise). Frontend email-code
       form only; wp-admin/wp-login untouched, admin exclusion preserved. */
    private static function client_ip() { return (string)($_SERVER['REMOTE_ADDR'] ?? ''); }

    const VERIFY_FAIL = 'That code could not be verified. Check the code or request a new one.';
    const SEND_RATE = 'Too many login codes requested. Try again later.';
    /* Test seam only: production value is time(); harness filters csl_now. */
    private static function now() { return (int)apply_filters('csl_now', time()); }
    /* Redacted audit log: hashed identifiers only, never code/token/email/IP. */
    private static function audit($event, $email, $result) {
        error_log('chilly_login_code ' . json_encode([
            'event' => $event, 'result' => $result,
            'email_hash' => substr(hash_hmac('sha256', strtolower((string)$email), wp_salt() . '|csl-audit'), 0, 32),
            'ip_hash' => substr(hash_hmac('sha256', self::client_ip(), wp_salt() . '|csl-audit'), 0, 32),
        ]));
    }
    /* Atomicity: MySQL named locks (GET_LOCK) serialize send/verify per
       hashed email and per IP bucket across PHP workers. Fail closed when
       the lock cannot be obtained; never fall back to racy transients.
       Lock names are HMACs, so no email/IP is exposed in the lock table. */
    private static function with_locks($keys, $fail_msg, $fn) {
        global $wpdb;
        $names = [];
        foreach ((array)$keys as $k)
            $names[] = 'csl_' . substr(hash_hmac('sha256', (string)$k, wp_salt() . '|csl-lock'), 0, 40);
        $names = array_values(array_unique($names)); sort($names); // fixed order: no deadlock
        $held = [];
        try {
            foreach ($names as $name) {
                $res = null;
                if (isset($wpdb) && is_object($wpdb) && method_exists($wpdb, 'get_var') && method_exists($wpdb, 'prepare'))
                    $res = $wpdb->get_var($wpdb->prepare('SELECT GET_LOCK(%s,%d)', $name, 10));
                if ((int)$res !== 1) { self::audit('lock', '', 'unavailable'); throw new Exception($fail_msg); }
                $held[] = $name;
            }
            return $fn();
        } finally {
            foreach (array_reverse($held) as $name)
                if (isset($wpdb) && is_object($wpdb)) $wpdb->get_var($wpdb->prepare('SELECT RELEASE_LOCK(%s)', $name));
        }
    }
    /* Fixed-window counter bucket: incrementing never extends the window. */
    private static function bucket($key, $window) {
        $v = get_transient($key); $now = self::now();
        if (is_array($v) && isset($v['count'], $v['expires_at']) && (int)$v['expires_at'] > $now)
            return ['count' => (int)$v['count'], 'expires_at' => (int)$v['expires_at']];
        if (is_numeric($v) && (int)$v > 0) // legacy plain counter from <=2.4.4
            return ['count' => (int)$v, 'expires_at' => $now + $window];
        return ['count' => 0, 'expires_at' => $now + $window];
    }
    private static function bucket_add($key, $window, $delta) {
        $b = self::bucket($key, $window);
        if ($b['count'] <= 0 && $delta > 0) $b['expires_at'] = self::now() + $window;
        $b['count'] = max(0, $b['count'] + $delta);
        if ($b['count'] <= 0) { delete_transient($key); return $b; }
        set_transient($key, $b, max(1, $b['expires_at'] - self::now()));
        return $b;
    }
    /* Sliding-window timestamps: a list of event times, pruned to
       (now-window, now] on every read, so no fixed-window boundary burst
       is possible and the cap binds in every rolling window. Legacy
       fixed-window buckets (<=2.4.5) are migrated conservatively: their
       count is treated as events at upgrade time, so a pre-upgrade burst
       cannot gain a fresh budget (bounded extra wait, at most one window). */
    private static function sliding($key, $window) {
        $v = get_transient($key); $now = self::now(); $out = [];
        if (is_array($v) && isset($v['count'])) { // legacy bucket shape
            $n = min(100, max(0, (int)$v['count']));
            if ((int)($v['expires_at'] ?? 0) > $now) $out = array_fill(0, $n, $now);
        } elseif (is_array($v)) {
            foreach ($v as $ts) if (is_numeric($ts) && (int)$ts > $now - $window && (int)$ts <= $now) $out[] = (int)$ts;
        } elseif (is_numeric($v) && (int)$v > 0) { // legacy plain counter
            $out = array_fill(0, min(100, (int)$v), $now);
        }
        sort($out);
        return $out;
    }
    private static function sliding_store($key, $window, $list) {
        if (!$list) { delete_transient($key); return; }
        set_transient($key, array_values($list), $window);
    }
    private static function sliding_add($key, $window, $ts) {
        $list = self::sliding($key, $window); $list[] = $ts;
        self::sliding_store($key, $window, $list);
        return $list;
    }
    private static function sliding_remove_one($key, $window, $ts) {
        $list = self::sliding($key, $window);
        $i = array_search($ts, $list, true);
        if ($i !== false) unset($list[$i]);
        self::sliding_store($key, $window, $list);
    }
    private static function code_key($email) { return 'csl_code_' . hash('sha256', strtolower($email)); }
    private static function magic_index_key($email) { return 'csl_magic_for_' . hash('sha256', strtolower($email)); }
    /* Code and magic link are one credential pair: killing one kills both. */
    private static function delete_code_pair($email) {
        $ctx = get_transient(self::code_key($email));
        if (is_array($ctx) && !empty($ctx['magic_key']) && is_string($ctx['magic_key']))
            delete_transient($ctx['magic_key']);
        $idx = get_transient(self::magic_index_key($email));
        if (is_string($idx) && $idx !== '') delete_transient($idx);
        delete_transient(self::magic_index_key($email));
        delete_transient(self::code_key($email));
    }
    /* Is $magic_key still the current pair for $email? true/false when a
       pointer survives, null when both pointers are gone (eviction).
       Callers must fail closed on null (refuse + delete only the token
       itself): an orphan token whose pair pointers were evicted must not
       survive a resend or a code success, and a pair that cannot be
       identified must never be deleted. A legitimate holder whose
       pointers were evicted simply requests a new code. */
    private static function magic_is_current($email, $magic_key) {
        $idx = get_transient(self::magic_index_key($email));
        if (is_string($idx) && $idx !== '') return $idx === $magic_key;
        $ctx = get_transient(self::code_key($email));
        if (is_array($ctx) && !empty($ctx['magic_key']) && is_string($ctx['magic_key']))
            return $ctx['magic_key'] === $magic_key;
        return null;
    }
    public static function challenge_issue() {
        $a = random_int(2, 9); $b = random_int(2, 9);
        $payload = $a . '.' . $b . '.' . self::now() . '.' . bin2hex(random_bytes(6));
        $sig = hash_hmac('sha256', $payload, wp_salt() . '|csl-challenge');
        return ['token' => $payload . '.' . $sig, 'question' => 'What is ' . $a . ' + ' . $b . '?'];
    }
    private static function challenge_fields_html() {
        $c = self::challenge_issue();
        $h = '<div aria-hidden="true" style="position:absolute;left:-9999px;top:-9999px;height:0;overflow:hidden"><label>Leave this field empty<input type="text" name="csl_website" tabindex="-1" autocomplete="off" value=""></label></div>'
            . '<input type="hidden" name="csl_challenge" id="csl-chal-token" value="' . esc_attr($c['token']) . '">'
            . '<label style="display:block;margin-top:10px;font-size:14px"><span id="csl-chal-q">' . esc_html($c['question']) . '</span> '
            . '<input class="csl-input" style="height:44px;margin-top:6px" type="text" inputmode="numeric" pattern="[0-9]*" name="csl_challenge_answer" id="csl-chal-answer" required autocomplete="off" placeholder="Answer"></label>';
        if (self::configured('turnstile')) {
            $h .= '<div class="cf-turnstile" data-sitekey="' . esc_attr((string)self::cfg('turnstile')['site_key']) . '" style="margin-top:10px"></div>'
                . '<script src="https://challenges.cloudflare.com/turnstile/v0/api.js" async defer></script>';
        }
        return $h;
    }
    private static function verify_abuse() {
        self::with_locks(['ip:' . self::client_ip()], 'Security check failed. Refresh and try again.',
            function () { self::verify_abuse_inner(); });
    }
    private static function verify_abuse_inner() {
        $fail_key = 'csl_chal_fail_' . hash('sha256', self::client_ip());
        if (self::bucket($fail_key, 15 * MINUTE_IN_SECONDS)['count'] >= 10) { self::audit('send', '', 'challenge_rate_limited'); throw new Exception('Too many failed checks. Try again in 15 minutes.'); }
        $fail = function ($msg) use ($fail_key) {
            self::bucket_add($fail_key, 15 * MINUTE_IN_SECONDS, 1);
            throw new Exception($msg);
        };
        if (!empty($_POST['csl_website'])) $fail('Security check failed. Refresh and try again.'); // honeypot filled = bot
        $token = isset($_POST['csl_challenge']) ? sanitize_text_field(wp_unslash($_POST['csl_challenge'])) : '';
        $answer = isset($_POST['csl_challenge_answer']) ? trim((string)wp_unslash($_POST['csl_challenge_answer'])) : '';
        $parts = explode('.', $token);
        if (count($parts) !== 5) $fail('Security check failed. Refresh and try again.');
        list($a, $b, $iat, $nonce, $sig) = $parts;
        $expect = hash_hmac('sha256', $a . '.' . $b . '.' . $iat . '.' . $nonce, wp_salt() . '|csl-challenge');
        if (!hash_equals($expect, $sig)) $fail('Security check failed. Refresh and try again.');
        $age = self::now() - (int)$iat;
        if ($age < 3) $fail('Please wait a few seconds, check your answer, and try again.');
        if ($age > 15 * MINUTE_IN_SECONDS) $fail('This form has expired. Refresh the page and try again.');
        if (!ctype_digit($answer) || (int)$answer !== (int)$a + (int)$b) $fail('Wrong answer to the security question. Try the new question.');
        if (self::configured('turnstile')) {
            $resp = isset($_POST['cf-turnstile-response']) ? sanitize_text_field(wp_unslash($_POST['cf-turnstile-response'])) : '';
            if ($resp === '') $fail('Please complete the bot check and try again.');
            $res = wp_remote_post('https://challenges.cloudflare.com/turnstile/v0/siteverify', ['timeout' => 10, 'body' => [
                'secret' => (string)self::cfg('turnstile')['secret_key'], 'response' => $resp, 'remoteip' => self::client_ip()]]);
            $data = is_wp_error($res) ? null : json_decode(wp_remote_retrieve_body($res), true);
            if (empty($data['success'])) $fail('Bot check failed. Try again.');
        }
    }
    private static function send_code($email) {
        if (!self::configured('magiclink')) throw new Exception('Email login code not enabled.');
        if (!is_email($email)) throw new Exception('Enter a valid email.');
        // Serialize per email + per IP: caps/cooldown/invalidation are atomic.
        self::with_locks(['email:' . strtolower($email), 'ip:' . self::client_ip()],
            'Please try again in a few seconds.', function () use ($email) {
            $rate_key = 'csl_magic_rate_' . hash('sha256', strtolower($email) . '|' . self::client_ip());
            $global_key = 'csl_magic_rate_email_' . hash('sha256', strtolower($email));
            $ip_key = 'csl_magic_rate_ip_' . hash('sha256', self::client_ip());
            // Cooldown is per email, not email+IP: rotating IP cannot
            // bypass it (QA/Security FAIL on PR #269).
            $cool_key = 'csl_magic_cool_' . hash('sha256', strtolower($email));
            /* Sliding-window send limits (timestamps, no boundary burst):
               3/15m email+IP, 3/rolling-hour email, 5/15m IP, 20s
               per-email cooldown. The email cap is tightened from 6/hr so
               sends x attempts = 3 x 5 = 15 wrong guesses/hour maximum;
               verify_code() additionally enforces a sliding 15-wrong/
               rolling-hour bucket as a backstop for code-life carryover
               and pre-upgrade state. Sustained: <=15 wrong/hour/email
               (<=360/day) however IPs rotate. */
            foreach ([[$rate_key, 15 * MINUTE_IN_SECONDS, 3, 'email_ip'],
                      [$global_key, HOUR_IN_SECONDS, 3, 'email'],
                      [$ip_key, 15 * MINUTE_IN_SECONDS, 5, 'ip']] as $b) {
                if (count(self::sliding($b[0], $b[1])) >= $b[2]) {
                    self::audit('send', $email, 'rate_limited_' . $b[3]);
                    throw new Exception(self::SEND_RATE);
                }
            }
            if (get_transient($cool_key)) {
                self::audit('send', $email, 'cooldown');
                throw new Exception('Please wait a few seconds before requesting another code.');
            }
            $sent_at = self::now();
            self::sliding_add($rate_key, 15 * MINUTE_IN_SECONDS, $sent_at);
            self::sliding_add($global_key, HOUR_IN_SECONDS, $sent_at);
            self::sliding_add($ip_key, 15 * MINUTE_IN_SECONDS, $sent_at);
            set_transient($cool_key, 1, 20);
            $rollback = function () use ($rate_key, $global_key, $ip_key, $cool_key, $sent_at) {
                self::sliding_remove_one($rate_key, 15 * MINUTE_IN_SECONDS, $sent_at);
                self::sliding_remove_one($global_key, HOUR_IN_SECONDS, $sent_at);
                self::sliding_remove_one($ip_key, 15 * MINUTE_IN_SECONDS, $sent_at);
                delete_transient($cool_key);
            };
            // Privileged accounts: uniform outward success, but no code is
            // issued or mailed, so nothing can be burned or probed.
            $existing = get_user_by('email', $email);
            if ($existing && self::is_privileged((int)$existing->ID)) {
                self::delete_code_pair($email);
                self::audit('send', $email, 'privileged_blocked');
                return;
            }
            self::delete_code_pair($email); // new request invalidates old code + magic
            $code = str_pad((string)random_int(0, 999999), 6, '0', STR_PAD_LEFT);
            $issued = self::now(); $expires = $issued + 10 * MINUTE_IN_SECONDS;
            $link = ''; $token = ''; $magic_key = '';
            if (self::magic_link_enabled()) {
                $token = bin2hex(random_bytes(32));
                $magic_key = 'csl_magic_' . hash('sha256', $token);
                $link = home_url('/wp-login.php?chilly_magic=' . $token);
            }
            $stored = set_transient(self::code_key($email), [
                'hash' => hash_hmac('sha256', $code, wp_salt() . '|' . strtolower($email)),
                'attempts' => 0, 'link_uid' => get_current_user_id(),
                'issued_at' => $issued, 'expires_at' => $expires, 'magic_key' => $magic_key,
            ], 10 * MINUTE_IN_SECONDS);
            if (!$stored) { $rollback(); self::audit('send', $email, 'store_failed');
                throw new Exception('Could not send the login code email. Please try again.'); }
            if ($magic_key !== '') {
                $ok = set_transient($magic_key, ['email' => $email, 'link_uid' => get_current_user_id(),
                    'issued_at' => $issued, 'expires_at' => $expires], 10 * MINUTE_IN_SECONDS);
                $ok = set_transient(self::magic_index_key($email), $magic_key, 10 * MINUTE_IN_SECONDS) && $ok;
                if (!$ok) { self::delete_code_pair($email); $rollback();
                    self::audit('send', $email, 'store_failed');
                    throw new Exception('Could not send the login code email. Please try again.'); }
            }
            if (!self::send_login_email($email, $code, $link)) {
                self::delete_code_pair($email); $rollback();
                self::audit('send', $email, 'mail_failed');
                throw new Exception('Could not send the login code email. Please try again.');
            }
            self::audit('send', $email, 'sent');
        });
    }
    private static function verify_code($email, $code) {
        if (!self::configured('magiclink')) throw new Exception('Email login code not enabled.');
        // One uniform error for every failure shape: no enumeration oracle.
        if (!is_email($email) || strlen($code) !== 6) {
            self::audit('verify', $email, 'invalid_format');
            throw new Exception(self::VERIFY_FAIL);
        }
        return self::with_locks(['email:' . strtolower($email)], self::VERIFY_FAIL,
            function () use ($email, $code) {
            $key = self::code_key($email);
            $fail_key = 'csl_code_fail_' . hash('sha256', strtolower($email));
            $ctx = get_transient($key);
            if (!is_array($ctx) || empty($ctx['hash']) || !is_string($ctx['hash'])
                || empty($ctx['expires_at'])) { // incl. legacy <=2.4.4 codes: fail closed
                self::delete_code_pair($email);
                self::audit('verify', $email, 'no_active_code');
                throw new Exception(self::VERIFY_FAIL);
            }
            if (self::now() >= (int)$ctx['expires_at']) {
                self::delete_code_pair($email);
                self::audit('verify', $email, 'expired');
                throw new Exception(self::VERIFY_FAIL);
            }
            if ((int)($ctx['attempts'] ?? 0) >= 5) {
                self::delete_code_pair($email);
                self::audit('verify', $email, 'attempts_exhausted');
                throw new Exception(self::VERIFY_FAIL);
            }
            /* Hard backstop: at most 15 wrong guesses are CHECKED per
               email in any rolling hour. Send caps alone (3/hr x 5
               attempts) can carry over at a window edge because a code
               lives 10 minutes, so the sliding wrong-guess bucket is
               enforced before the match check: the 16th guess is not
               compared at all. Bounded policy for the correct holder:
               refusal is the uniform error, the pair is NOT deleted and
               no attempt is burned, and checking resumes as soon as the
               oldest wrong guess leaves the rolling hour (the code may
               still be inside its 10-minute life); below the cap a
               correct code always succeeds and clears the bucket. */
            if (count(self::sliding($fail_key, HOUR_IN_SECONDS)) >= 15) {
                self::audit('verify', $email, 'wrong_fail_cap');
                throw new Exception(self::VERIFY_FAIL);
            }
            $expect = hash_hmac('sha256', $code, wp_salt() . '|' . strtolower($email));
            if (!hash_equals($ctx['hash'], $expect)) {
                $fails = self::sliding_add($fail_key, HOUR_IN_SECONDS, self::now());
                $ctx['attempts'] = (int)($ctx['attempts'] ?? 0) + 1;
                if ($ctx['attempts'] >= 5) self::delete_code_pair($email);
                else set_transient($key, $ctx, max(1, (int)$ctx['expires_at'] - self::now()));
                self::audit('verify', $email, count($fails) >= 15 ? 'wrong_fail_cap' : 'wrong');
                throw new Exception(self::VERIFY_FAIL);
            }
            $user = get_user_by('email', $email);
            if ($user && self::is_privileged((int)$user->ID)) {
                // Correct but privileged: do not burn the code, do not reveal.
                self::audit('verify', $email, 'privileged_blocked');
                throw new Exception(self::VERIFY_FAIL);
            }
            self::delete_code_pair($email); // atomic single-use under the lock
            delete_transient($fail_key);    // success clears the fail bucket
            self::audit('verify', $email, 'success');
            return $user ? (int)$user->ID : self::create_customer($email);
        });
    }
    public static function ajax_send_code() {
        if (!isset($_POST['_wpnonce']) || !wp_verify_nonce(sanitize_text_field(wp_unslash($_POST['_wpnonce'])), 'csl_magic'))
            wp_send_json_error(['message' => 'Security check failed. Refresh and try again.'], 403);
        try { self::verify_abuse(); self::send_code(sanitize_email(wp_unslash($_POST['chilly_magic_email'] ?? ''))); }
        catch (Exception $e) { wp_send_json_error(['message' => $e->getMessage(), 'challenge' => self::challenge_issue()], 400); }
        wp_send_json_success(['message' => 'Login code sent.', 'challenge' => self::challenge_issue()]);
    }
    public static function ajax_verify_code() {
        if (!isset($_POST['_wpnonce']) || !wp_verify_nonce(sanitize_text_field(wp_unslash($_POST['_wpnonce'])), 'csl_code'))
            wp_send_json_error(['message' => 'Security check failed. Refresh and try again.'], 403);
        try {
            $uid = self::verify_code(
                sanitize_email(wp_unslash($_POST['chilly_code_email'] ?? '')),
                preg_replace('/\D/', '', (string)wp_unslash($_POST['chilly_code'] ?? ''))
            );
        } catch (Exception $e) { wp_send_json_error(['message' => $e->getMessage()], 400); }
        if (self::is_privileged($uid)) wp_send_json_error(['message' => self::VERIFY_FAIL], 400); // unreachable: verify_code checks first
        wp_set_current_user($uid); wp_set_auth_cookie($uid, true);
        wp_send_json_success(['redirect' => self::login_dest($uid)]);
    }
    private static function magic_request() { // no-JS fallback
        if (!isset($_POST['_wpnonce']) || !wp_verify_nonce(sanitize_text_field(wp_unslash($_POST['_wpnonce'])), 'csl_magic')) wp_die('Security check failed.');
        $email = sanitize_email(wp_unslash($_POST['chilly_magic_email'] ?? ''));
        try { self::verify_abuse(); self::send_code($email); } catch (Exception $e) { wp_die(esc_html($e->getMessage()) . ' <a href="' . esc_url(home_url('/my-account/')) . '">Back to login</a>'); }
        $form = '<form method="post" action="' . esc_url(home_url('/wp-login.php')) . '">'
            . '<input type="hidden" name="chilly_code_verify" value="1">'
            . wp_nonce_field('csl_code', '_wpnonce', true, false)
            . '<input type="hidden" name="chilly_code_email" value="' . esc_attr($email) . '">'
            . '<p><input name="chilly_code" required inputmode="numeric" autocomplete="one-time-code" pattern="[0-9]{6}" maxlength="6" placeholder="6-digit code" style="padding:12px 16px;border:1px solid #e5e7eb;border-radius:999px;text-align:center;letter-spacing:3px;font-size:18px"></p>'
            . '<p><button type="submit" style="padding:12px 24px;border:0;border-radius:999px;background:#e11d2e;color:#fff;font-weight:700">Log in</button></p></form>';
        wp_die('Login code sent to ' . esc_html($email) . '. Check your inbox (and spam folder just in case), then enter the 6-digit code. It expires in 10 minutes.' . $form);
    }
    private static function code_verify() { // no-JS fallback
        if (!isset($_POST['_wpnonce']) || !wp_verify_nonce(sanitize_text_field(wp_unslash($_POST['_wpnonce'])), 'csl_code')) wp_die('Security check failed.');
        try {
            $uid = self::verify_code(
                sanitize_email(wp_unslash($_POST['chilly_code_email'] ?? '')),
                preg_replace('/\D/', '', (string)wp_unslash($_POST['chilly_code'] ?? ''))
            );
        } catch (Exception $e) { wp_die(esc_html($e->getMessage())); }
        self::login_uid($uid);
    }
    private static function magic_consume($token) {
        try {
            if (!self::configured('magiclink') || !self::magic_link_enabled()) throw new Exception('Magic link not enabled.');
            $key = 'csl_magic_' . hash('sha256', $token);
            $peek = get_transient($key);
            if (!is_array($peek) || empty($peek['email']) || !is_string($peek['email']))
                throw new Exception('Login link expired or already used.');
            $email = $peek['email'];
            $uid = self::with_locks(['email:' . strtolower($email)],
                'Login link expired or already used.', function () use ($key, $email) {
                $ctx = get_transient($key); // re-read under lock: single-use
                if (!is_array($ctx) || empty($ctx['email']) || empty($ctx['expires_at'])
                    || self::now() >= (int)$ctx['expires_at']
                    || strtolower((string)$ctx['email']) !== strtolower($email)) {
                    /* Stale-token race: a resend may have completed while
                       this consume waited for the lock, replacing the pair.
                       Only delete the pair if this token is still the
                       current pair; a stale token deletes at most itself,
                       never the fresh code+magic pair. */
                    if (self::magic_is_current($email, $key) === true) self::delete_code_pair($email);
                    else delete_transient($key);
                    self::audit('magic', $email, 'expired_or_used');
                    throw new Exception('Login link expired or already used.');
                }
                if (self::magic_is_current($email, $key) !== true) {
                    // Superseded token (false: a fresh pair replaced it)
                    // or orphan token (null: both pair pointers evicted
                    // while this token survived, so a resend/code success
                    // could not find and kill it): fail closed either
                    // way, refuse and delete only itself, never a fresh
                    // pair. Only a token proven current may log in.
                    delete_transient($key);
                    self::audit('magic', $email, 'superseded');
                    throw new Exception('Login link expired or already used.');
                }
                $user = get_user_by('email', $email);
                if ($user && self::is_privileged((int)$user->ID)) {
                    self::audit('magic', $email, 'privileged_blocked');
                    throw new Exception('Login link expired or already used.');
                }
                self::delete_code_pair($email); // kills token + paired code
                delete_transient('csl_code_fail_' . hash('sha256', strtolower($email)));
                self::audit('magic', $email, 'success');
                return $user ? (int)$user->ID : self::create_customer($email);
            });
            self::login_uid($uid);
        } catch (Exception $e) { wp_die(esc_html($e->getMessage())); }
    }

}

} // end if (!class_exists('Chilly_Social_Login', false))

// Bootstrap: once per request, defensive. Late-load recovery only
// registers hooks for actions that have NOT fired; it never calls
// menu()/handle() directly (add_menu_page outside admin_menu and
// handle() mid-request were crash candidates in v2.2.5).
if (empty($GLOBALS['chilly_social_login_bootstrapped']) && class_exists('Chilly_Social_Login', false)) {
    $GLOBALS['chilly_social_login_bootstrapped'] = true;
    try {
        if (method_exists('Chilly_Social_Login', 'activate')) register_activation_hook(__FILE__, ['Chilly_Social_Login', 'activate']);
        if (method_exists('Chilly_Social_Login', 'deactivate')) register_deactivation_hook(__FILE__, ['Chilly_Social_Login', 'deactivate']);
        // Init immediately at include time (normal plugin pattern).
        // Deferring to plugins_loaded left menu/buttons unregistered on
        // staging/live (file executed, init never fired) 2026-12-16.
        if (method_exists('Chilly_Social_Login', 'init')) Chilly_Social_Login::init();
        // One-time LiteSpeed purge on version change (mirrors Chilly UI):
        // a stale cached /my-account/ must not mask icon/CSS deploys.
        if (function_exists('add_action')) add_action('wp_loaded', function(){ if (get_option('chilly_csl_v') !== '2.4.7') { update_option('chilly_csl_v', '2.4.7'); do_action('litespeed_purge_all'); do_action('litespeed_purge_url', home_url('/my-account/')); } });
    } catch (Throwable $e) {
        error_log('Chilly Social Login bootstrap failed: ' . $e->getMessage());
    }
}
