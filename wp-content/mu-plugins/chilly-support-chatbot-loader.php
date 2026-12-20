<?php
/**
 * Plugin Name: Chilly Support Chatbot Loader (staging)
 * Description: Issue #108. The FTPS staging deploy syncs wp-content
 * files only and never activates plugins, so the merged chatbot
 * plugin stayed inactive on staging and its REST route 404ed. This
 * must-use loader loads it on staging only; live is parked and
 * never loads it.
 *
 * The gate binds to server-side state, not only the request Host
 * header (which a caller can spoof): the configured site URL host
 * must be the staging host, or the staging wp-config must define
 * CHILLY_STAGING. The request host must also match. Anything else
 * fails closed, so syncing this file to another docroot cannot
 * activate the plugin there.
 */
if (!defined('ABSPATH')) { exit; }

$chilly_support_chat_host = isset($_SERVER['HTTP_HOST'])
    ? strtolower((string) $_SERVER['HTTP_HOST']) : '';
// Strip any port before comparing.
$chilly_support_chat_host = explode(':', $chilly_support_chat_host)[0];

$chilly_support_chat_site_host = '';
if (function_exists('get_option')) {
    $chilly_support_chat_site_host = strtolower((string) parse_url(
        (string) get_option('siteurl'), PHP_URL_HOST));
}
$chilly_support_chat_server_side = (defined('CHILLY_STAGING') && CHILLY_STAGING)
    || $chilly_support_chat_site_host === 'test.blackbyte.net';

if ($chilly_support_chat_host === 'test.blackbyte.net'
    && $chilly_support_chat_server_side) {
    $chilly_support_chat_plugin = dirname(__DIR__)
        . '/plugins/chilly-support-chatbot/chilly-support-chatbot.php';
    if (file_exists($chilly_support_chat_plugin)) {
        require_once $chilly_support_chat_plugin;
    }
}
unset($chilly_support_chat_host, $chilly_support_chat_site_host,
    $chilly_support_chat_server_side, $chilly_support_chat_plugin);
