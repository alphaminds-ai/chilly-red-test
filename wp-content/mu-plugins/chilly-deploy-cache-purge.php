<?php
/**
 * Plugin Name: Chilly Deploy Cache Purge (staging)
 * Description: ALP-67. After a staging deploy writes wp-content/.chilly-deploy-marker
 * with the deployed commit SHA, the first cache-busted request purges LiteSpeed
 * page cache so normal URLs stop serving the previous deploy for up to 7 days.
 * Staging host only; no-op elsewhere or when the marker is unchanged.
 */
if (!defined('ABSPATH')) { exit; }

add_action('wp_loaded', function () {
    $host = wp_parse_url(home_url(), PHP_URL_HOST);
    if ($host !== 'test.blackbyte.net') { return; }
    $marker_file = WP_CONTENT_DIR . '/.chilly-deploy-marker';
    if (!is_readable($marker_file)) { return; }
    $marker = trim((string) file_get_contents($marker_file));
    if ($marker === '' || !preg_match('/^[a-f0-9]{7,64}$/', $marker)) { return; }
    if (get_option('chilly_last_purged_deploy_marker') === $marker) { return; }
    update_option('chilly_last_purged_deploy_marker', $marker, false);
    do_action('litespeed_purge_all');
});
