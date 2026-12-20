<?php
/**
 * Plugin Name: Chilly Mail Identity
 * Description: Role-mail From/Reply-To identity per issue #105 (T-INT-C06/T-INT-X03). Native WordPress filters only; role addresses only, never a personal address.
 * Version: 1.1.1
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
 * wp_mail headers may be a string, an array of lines, or an array whose
 * elements embed newlines: every shape is normalized to single lines
 * before parsing, in both the marketing gate and the identity filter,
 * so the tag can never hide behind another header line.
 * Unknown type or untagged mail fails closed: a From that is not exactly
 * a known role address (and any non-role Reply-To) is replaced with the
 * support@ role identity. Untagged mail already From an exact role
 * address keeps that identity and gets the mapped Reply-To.
 * WooCommerce mail sends as orders@ with Reply-To support@.
 *
 * Accounts-type mail only (issue #105 SMTP wiring) is sent over
 * authenticated SMTP mail.chilly.red:587 STARTTLS as accounts@chilly.red
 * with envelope Sender accounts@chilly.red, so Exim DKIM-signs with an
 * aligned envelope. This applies only when the CHILLY_SMTP_PASS constant
 * is defined, normally by the private config outside public_html at
 * /home/xdev/.chilly-private/staging-mail.php (included lazily below if
 * it exists; wp-config may include it first, or point
 * CHILLY_SMTP_PRIVATE_CONFIG_FILE at it). The password never comes from
 * the repository, a database option, or logs. Without the constant the
 * existing transport is untouched, as it is for every other mail type.
 * From/Reply-To are never changed by the SMTP wiring.
 */
final class Chilly_Mail_Identity {
    private const ROLE_MAP = [
        'accounts' => ['from' => 'accounts@chilly.red', 'reply_to' => 'support@chilly.red', 'name' => 'Chilly Accounts'],
        'orders'   => ['from' => 'orders@chilly.red',   'reply_to' => 'support@chilly.red', 'name' => 'Chilly Orders'],
        'support'  => ['from' => 'support@chilly.red',  'reply_to' => 'support@chilly.red', 'name' => 'Chilly Support'],
        'partners' => ['from' => 'partners@chilly.red', 'reply_to' => 'partners@chilly.red', 'name' => 'Chilly Partners'],
        'marketing' => ['from' => 'support@chilly.red', 'reply_to' => 'support@chilly.red', 'name' => 'Chilly'],
    ];

    private const SMTP_HOST = 'mail.chilly.red';
    private const SMTP_PORT = 587;
    private const SMTP_SECURE = 'tls'; // STARTTLS

    /** True only between an accounts identity resolution and its send. */
    private static $pending_accounts_smtp = false;
    /** Role resolved for the in-flight send, if any. WP core applies
     *  wp_mail_from/wp_mail_from_name AFTER parsing the From header, so
     *  those filters must return the resolved role, never a blanket
     *  support@ override (issue #105 Gmail FAIL 2026-12-20). */
    private static $pending_role = null;
    private static $private_config_loaded = false;

    public static function register(): void {
        add_filter('wp_mail_from', [self::class, 'default_from']);
        add_filter('wp_mail_from_name', [self::class, 'default_from_name']);
        add_filter('wp_mail', [self::class, 'apply_role_identity']);
        add_filter('pre_wp_mail', [self::class, 'marketing_gate'], 10, 2);
        add_filter('woocommerce_email_from_address', [self::class, 'woo_from']);
        add_filter('woocommerce_email_from_name', [self::class, 'woo_from_name']);
        add_filter('woocommerce_email_headers', [self::class, 'woo_headers'], 10, 3);
        add_action('phpmailer_init', [self::class, 'configure_accounts_smtp']);
    }

    public static function role(string $type): ?array {
        return self::ROLE_MAP[strtolower(trim($type))] ?? null;
    }

    public static function default_from($from) {
        if (self::$pending_role !== null) {
            return self::$pending_role['from'];
        }
        $role = self::role_for_from(is_string($from) ? $from : null);
        return $role !== null ? $role['from'] : self::ROLE_MAP['support']['from'];
    }

    public static function default_from_name($name) {
        if (self::$pending_role !== null) {
            return self::$pending_role['name'];
        }
        foreach (self::ROLE_MAP as $role) {
            if ($name === $role['name']) {
                return $name;
            }
        }
        return 'Chilly';
    }

    public static function woo_from($from) {
        return self::ROLE_MAP['orders']['from'];
    }

    public static function woo_from_name($name) {
        return self::ROLE_MAP['orders']['name'];
    }

    public static function woo_headers($headers, $email_id = '', $object = null) {
        $headers = self::normalize_headers($headers);
        $headers = self::set_header($headers, 'Reply-To', self::ROLE_MAP['orders']['reply_to']);
        return implode("\n", $headers);
    }

    /** Marketing sends stay blocked until alignment is verified (US-X03). */
    public static function marketing_gate($short_circuit, $atts) {
        $headers = self::normalize_headers($atts['headers'] ?? []);
        // Any marketing tag gates the send, even beside another tag.
        if (in_array('marketing', self::mail_types($headers), true)
            && get_option('chilly_mail_identity_marketing_enabled', 'no') !== 'yes') {
            return false; // pre_wp_mail: false blocks the send
        }
        return $short_circuit;
    }

    public static function apply_role_identity($atts) {
        $headers = self::normalize_headers($atts['headers'] ?? []);
        $types = self::mail_types($headers);
        $headers = self::strip_header($headers, 'X-Chilly-Mail-Type');

        // A marketing tag anywhere wins over any other tag.
        $type = in_array('marketing', $types, true) ? 'marketing' : ($types[0] ?? null);
        $role = $type === null ? null : self::role($type);

        if ($role === null) {
            // Unknown type or untagged: keep an exact known-role From
            // (e.g. login-code mail already From accounts@) with its
            // mapped Reply-To; anything else fails closed to support@.
            $role = self::role_for_from(self::header_value($headers, 'From'))
                ?? self::ROLE_MAP['support'];
        }

        // Arm SMTP wiring for this send only if the resolved identity is
        // accounts; phpmailer_init consumes (and clears) this flag.
        self::$pending_role = $role;
        self::$pending_accounts_smtp = ($role === self::ROLE_MAP['accounts']);

        $headers = self::set_header($headers, 'From', $role['name'] . ' <' . $role['from'] . '>');
        $headers = self::set_header($headers, 'Reply-To', $role['reply_to']);
        $atts['headers'] = $headers;
        return $atts;
    }


    /**
     * phpmailer_init: accounts-type mail only, and only when a private
     * CHILLY_SMTP_PASS constant is present. Every other send keeps the
     * existing transport exactly as WordPress configured it.
     */
    public static function configure_accounts_smtp($phpmailer): void {
        $pending = self::$pending_accounts_smtp;
        self::$pending_accounts_smtp = false; // consume: one send only
        self::$pending_role = null;
        if (!$pending || !is_object($phpmailer)) {
            return;
        }
        // Defence in depth: never authenticate as accounts@ for a send
        // whose transport From is not exactly the accounts role.
        $from = strtolower(trim((string) ($phpmailer->From ?? '')));
        if ($from !== self::ROLE_MAP['accounts']['from']) {
            return;
        }
        $password = self::smtp_password();
        if ($password === '') {
            return; // no private credential provisioned: unchanged
        }
        $phpmailer->isSMTP();
        $phpmailer->Host = self::SMTP_HOST;
        $phpmailer->Port = self::SMTP_PORT;
        $phpmailer->SMTPSecure = self::SMTP_SECURE;
        $phpmailer->SMTPAutoTLS = true;
        $phpmailer->SMTPAuth = true;
        $phpmailer->Username = self::ROLE_MAP['accounts']['from'];
        $phpmailer->Password = $password;
        $phpmailer->Sender = self::ROLE_MAP['accounts']['from'];
        // From / FromName / Reply-To deliberately untouched.
    }

    /**
     * Redacted read-back for staging verification: every value except
     * the password, which is reported as a boolean only. No route,
     * shortcode, or output exposes this to visitors.
     */
    public static function smtp_config_status(): array {
        $present = self::smtp_password() !== '';
        return [
            'host' => self::SMTP_HOST,
            'port' => self::SMTP_PORT,
            'secure' => self::SMTP_SECURE,
            'username' => self::ROLE_MAP['accounts']['from'],
            'from' => self::ROLE_MAP['accounts']['from'],
            'envelope' => self::ROLE_MAP['accounts']['from'],
            'password_present' => $present,
            'accounts_smtp_enabled' => $present,
        ];
    }

    /** Private-config password, or '' when not provisioned. */
    private static function smtp_password(): string {
        if (!defined('CHILLY_SMTP_PASS')) {
            self::load_private_config();
        }
        if (!defined('CHILLY_SMTP_PASS') || !is_string(CHILLY_SMTP_PASS)) {
            return '';
        }
        return CHILLY_SMTP_PASS;
    }

    /**
     * Include the private staging mail config if it exists, following
     * the chilly-supplier-secrets pattern (private directory outside
     * public_html). Fixed candidate paths only, each required to be a
     * staging-mail.php inside a .chilly-private directory; the file
     * defines CHILLY_SMTP_PASS (a returned array with that key is also
     * accepted). Nothing is read from the repository or the database.
     */
    private static function load_private_config(): void {
        if (self::$private_config_loaded) {
            return;
        }
        self::$private_config_loaded = true;
        $candidates = [];
        if (defined('CHILLY_SMTP_PRIVATE_CONFIG_FILE')) {
            $candidates[] = (string) CHILLY_SMTP_PRIVATE_CONFIG_FILE;
        }
        $candidates[] = '/home/xdev/.chilly-private/staging-mail.php';
        $candidates[] = dirname(ABSPATH) . '/.chilly-private/staging-mail.php';
        foreach (array_unique($candidates) as $candidate) {
            if (basename($candidate) !== 'staging-mail.php'
                || strpos($candidate, '/.chilly-private/') === false
                || !is_file($candidate) || !is_readable($candidate)) {
                continue;
            }
            $loaded = include $candidate;
            if (!defined('CHILLY_SMTP_PASS') && is_array($loaded)
                && isset($loaded['CHILLY_SMTP_PASS'])
                && is_string($loaded['CHILLY_SMTP_PASS'])) {
                define('CHILLY_SMTP_PASS', $loaded['CHILLY_SMTP_PASS']);
            }
            if (defined('CHILLY_SMTP_PASS')) {
                break;
            }
        }
    }

    /**
     * Normalize wp_mail headers (string, array of lines, or array with
     * embedded newlines / CRLF) to a list of single trimmed lines.
     */
    private static function normalize_headers($headers): array {
        if (is_string($headers)) {
            $headers = [$headers];
        }
        if (!is_array($headers)) {
            return [];
        }
        $lines = [];
        foreach ($headers as $header) {
            if (!is_string($header)) {
                continue;
            }
            foreach (preg_split('/\r\n|\r|\n/', $header) as $line) {
                $line = trim($line);
                if ($line !== '') {
                    $lines[] = $line;
                }
            }
        }
        return $lines;
    }

    /** @return string[] every X-Chilly-Mail-Type value, lowercased */
    private static function mail_types(array $headers): array {
        $types = [];
        foreach ($headers as $header) {
            $value = self::match_header($header, 'X-Chilly-Mail-Type');
            if ($value !== null) {
                $types[] = strtolower(trim($value));
            }
        }
        return $types;
    }

    /**
     * Role whose From address exactly matches the address in a From
     * header value, or null. Substring/display-name lookalikes
     * (accounts@chilly.red.evil.example, role address in the display
     * name beside a personal address) do not match.
     */
    private static function role_for_from(?string $from): ?array {
        if ($from === null) {
            return null;
        }
        $address = null;
        if (preg_match('/<([^<>\s]+)>/', $from, $m) === 1) {
            $address = $m[1];
        } elseif (preg_match('/^[^\s<>]+@[^\s<>]+$/', trim($from)) === 1) {
            $address = trim($from);
        }
        if ($address === null) {
            return null;
        }
        $address = strtolower($address);
        foreach (self::ROLE_MAP as $role) {
            if ($address === $role['from']) {
                return $role;
            }
        }
        return null;
    }

    private static function header_value(array $headers, string $name): ?string {
        foreach ($headers as $header) {
            $value = self::match_header($header, $name);
            if ($value !== null) {
                return $value;
            }
        }
        return null;
    }

    /** Value of a single header line, or null if it is not that header. */
    private static function match_header(string $header, string $name): ?string {
        $pattern = '/^\s*' . preg_quote($name, '/') . '\s*:\s*(.*)$/i';
        return preg_match($pattern, $header, $m) === 1 ? trim($m[1]) : null;
    }

    private static function strip_header(array $headers, string $name): array {
        return array_values(array_filter($headers, static function ($header) use ($name) {
            return self::match_header($header, $name) === null;
        }));
    }

    private static function set_header(array $headers, string $name, string $value): array {
        $headers = self::strip_header($headers, $name);
        $headers[] = $name . ': ' . $value;
        return $headers;
    }
}

Chilly_Mail_Identity::register();
