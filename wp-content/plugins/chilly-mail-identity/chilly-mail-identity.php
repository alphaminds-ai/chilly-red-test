<?php
/**
 * Plugin Name: Chilly Mail Identity
 * Description: Role-mail From/Reply-To identity per issue #105 (T-INT-C06/T-INT-X03). Native WordPress filters only; role addresses only, never a personal address.
 * Version: 1.0.0
 * Author: Chilly
 */

if (!defined('ABSPATH')) {
    exit;
}

/**
 * Role map (docs/support-role-mail-identity-105.md):
 *   accounts  From accounts@chilly.red  Reply-To support@chilly.red  (email-code login)
 *   orders    From orders@chilly.red    Reply-To support@chilly.red  (order / QR delivery)
 *   support   From support@chilly.red   Reply-To support@chilly.red
 *   partners  From partners@chilly.red  Reply-To partners@chilly.red
 *   marketing gated: no send until DKIM/SPF/DMARC alignment is verified
 *             and the chilly_mail_identity_marketing_enabled option is "yes".
 *
 * Senders tag mail with an X-Chilly-Mail-Type header (accounts|orders|
 * support|partners|marketing); the tag is stripped before sending.
 * Untagged mail keeps a role From (support@) via wp_mail_from, and
 * WooCommerce mail sends as orders@ with Reply-To support@.
 */
final class Chilly_Mail_Identity {
    private const ROLE_MAP = [
        'accounts' => ['from' => 'accounts@chilly.red', 'reply_to' => 'support@chilly.red', 'name' => 'Chilly Accounts'],
        'orders'   => ['from' => 'orders@chilly.red',   'reply_to' => 'support@chilly.red', 'name' => 'Chilly Orders'],
        'support'  => ['from' => 'support@chilly.red',  'reply_to' => 'support@chilly.red', 'name' => 'Chilly Support'],
        'partners' => ['from' => 'partners@chilly.red', 'reply_to' => 'partners@chilly.red', 'name' => 'Chilly Partners'],
        'marketing' => ['from' => 'support@chilly.red', 'reply_to' => 'support@chilly.red', 'name' => 'Chilly'],
    ];

    public static function register(): void {
        add_filter('wp_mail_from', [self::class, 'default_from']);
        add_filter('wp_mail_from_name', [self::class, 'default_from_name']);
        add_filter('wp_mail', [self::class, 'apply_role_identity']);
        add_filter('pre_wp_mail', [self::class, 'marketing_gate'], 10, 2);
        add_filter('woocommerce_email_from_address', [self::class, 'woo_from']);
        add_filter('woocommerce_email_from_name', [self::class, 'woo_from_name']);
        add_filter('woocommerce_email_headers', [self::class, 'woo_headers'], 10, 3);
    }

    public static function role(string $type): ?array {
        return self::ROLE_MAP[strtolower(trim($type))] ?? null;
    }

    public static function default_from($from) {
        return self::ROLE_MAP['support']['from'];
    }

    public static function default_from_name($name) {
        return 'Chilly';
    }

    public static function woo_from($from) {
        return self::ROLE_MAP['orders']['from'];
    }

    public static function woo_from_name($name) {
        return self::ROLE_MAP['orders']['name'];
    }

    public static function woo_headers($headers, $email_id = '', $object = null) {
        $headers = is_string($headers) ? explode("\n", $headers) : (array) $headers;
        $headers = self::set_header($headers, 'Reply-To', self::ROLE_MAP['orders']['reply_to']);
        return implode("\n", array_filter(array_map('trim', $headers)));
    }

    /** Marketing sends stay blocked until alignment is verified (US-X03). */
    public static function marketing_gate($short_circuit, $atts) {
        $type = self::mail_type((array) ($atts['headers'] ?? []));
        if ($type === 'marketing'
            && get_option('chilly_mail_identity_marketing_enabled', 'no') !== 'yes') {
            return false; // pre_wp_mail: false blocks the send
        }
        return $short_circuit;
    }

    public static function apply_role_identity($atts) {
        $headers = isset($atts['headers']) ? (array) $atts['headers'] : [];
        $type = self::mail_type($headers);
        $headers = self::strip_header($headers, 'X-Chilly-Mail-Type');

        if ($type === null) {
            // Untagged mail from a known role sender (e.g. login-code mail
            // already From accounts@) still gets the mapped Reply-To.
            $from = self::header_value($headers, 'From');
            foreach (self::ROLE_MAP as $role) {
                if ($from !== null && stripos($from, $role['from']) !== false) {
                    $headers = self::set_header($headers, 'Reply-To', $role['reply_to']);
                    break;
                }
            }
            $atts['headers'] = $headers;
            return $atts;
        }

        $role = self::role($type);
        if ($role === null) {
            $atts['headers'] = $headers;
            return $atts;
        }
        $headers = self::set_header($headers, 'From', $role['name'] . ' <' . $role['from'] . '>');
        $headers = self::set_header($headers, 'Reply-To', $role['reply_to']);
        $atts['headers'] = $headers;
        return $atts;
    }

    private static function mail_type(array $headers): ?string {
        $value = self::header_value($headers, 'X-Chilly-Mail-Type');
        return $value === null ? null : strtolower(trim($value));
    }

    private static function header_value(array $headers, string $name): ?string {
        foreach ($headers as $header) {
            if (is_string($header) && stripos($header, $name . ':') === 0) {
                return trim(substr($header, strlen($name) + 1));
            }
        }
        return null;
    }

    private static function strip_header(array $headers, string $name): array {
        return array_values(array_filter($headers, static function ($header) use ($name) {
            return !(is_string($header) && stripos($header, $name . ':') === 0);
        }));
    }

    private static function set_header(array $headers, string $name, string $value): array {
        $headers = self::strip_header($headers, $name);
        $headers[] = $name . ': ' . $value;
        return $headers;
    }
}

Chilly_Mail_Identity::register();
