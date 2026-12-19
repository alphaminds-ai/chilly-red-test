<?php
/**
 * Plugin Name: Chilly Supplier Secrets Reader (staging)
 * Description: SPEC-061. Server-side reader for supplier/payment secret
 * names. Values come from the private config outside public_html (written
 * by scripts/supplier_secrets_deploy.py from GitHub staging environment
 * secrets), then the process environment, then existing WordPress plugin
 * settings as a fallback. Nothing is exposed to visitors: no REST route,
 * no AJAX action, no shortcode, no output. Dry-run defaults ON.
 */
if (!defined('ABSPATH')) { exit; }

/**
 * Load and cache the private config array, if provisioned.
 *
 * Path resolution, first readable wins:
 * 1. CHILLY_PRIVATE_CONFIG_FILE constant (define in wp-config.php).
 * 2. dirname(ABSPATH) . '/.chilly-private/chilly-supplier-secrets.php'
 *    (ABSPATH is the document root, so its parent is outside public_html).
 */
function chilly_supplier_private_config() {
    static $config = null;
    if ($config !== null) {
        return $config;
    }
    $config = array();
    $candidates = array();
    if (defined('CHILLY_PRIVATE_CONFIG_FILE')) {
        $candidates[] = (string) CHILLY_PRIVATE_CONFIG_FILE;
    }
    $candidates[] = dirname(ABSPATH) . '/.chilly-private/chilly-supplier-secrets.php';
    foreach ($candidates as $candidate) {
        if ($candidate !== '' && is_readable($candidate)) {
            $loaded = include $candidate;
            if (is_array($loaded)) {
                $config = $loaded;
            }
            break;
        }
    }
    return $config;
}

/** Supplier/payment secret names known to the reader (names only). */
function chilly_supplier_secret_names() {
    return array(
        'ESIMACCESS_API_KEY',
        'ESIMACCESS_API_SECRET',
        'MULTIBYTE_API_TOKEN',
        'QUADCELL_API_KEY',
        'NOWPAYMENTS_API_KEY',
        'NOWPAYMENTS_IPN_SECRET',
    );
}

/**
 * Read one secret by name, server-side only.
 *
 * Precedence: private config file, process environment (getenv), then
 * existing settings fallback -- the chilly_supplier_settings option array
 * keyed by name, or a caller-supplied legacy option name. Returns an
 * empty string when absent so callers fail closed / stay in mock mode.
 */
function chilly_secret($name, $fallback_option = null) {
    $config = chilly_supplier_private_config();
    if (isset($config[$name]) && is_string($config[$name]) && $config[$name] !== '') {
        return $config[$name];
    }
    $from_env = getenv($name);
    if (is_string($from_env) && $from_env !== '') {
        return $from_env;
    }
    $settings = get_option('chilly_supplier_settings', array());
    if (is_array($settings) && isset($settings[$name]) && is_string($settings[$name]) && $settings[$name] !== '') {
        return $settings[$name];
    }
    if ($fallback_option !== null) {
        $legacy = get_option($fallback_option, '');
        if (is_string($legacy) && $legacy !== '') {
            return $legacy;
        }
    }
    return '';
}

/**
 * Presence by name only (true/false), safe for admin diagnostics and
 * smoke checks. Never returns a value.
 */
function chilly_supplier_secrets_presence() {
    $presence = array();
    foreach (chilly_supplier_secret_names() as $name) {
        $presence[$name] = chilly_secret($name) !== '';
    }
    return $presence;
}

/**
 * Dry-run defaults ON. It turns off only when the private config carries
 * CHILLY_DRY_RUN = '0', which is a separate Sohail-approved change;
 * deploying secrets never disables dry-run by itself. While dry-run is
 * ON, supplier/payment calls must use mocks or read-only checks only.
 */
function chilly_supplier_dry_run() {
    $config = chilly_supplier_private_config();
    if (isset($config['CHILLY_DRY_RUN'])) {
        return (string) $config['CHILLY_DRY_RUN'] !== '0';
    }
    $from_env = getenv('CHILLY_DRY_RUN');
    if (is_string($from_env) && $from_env !== '') {
        return $from_env !== '0';
    }
    return true;
}
