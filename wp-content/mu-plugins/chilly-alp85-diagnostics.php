<?php
/**
 * Plugin Name: Chilly ALP-85 Checkout Diagnostics
 * Description: Staging-only slow Woo request timing/error log outside docroot.
 * Version: 1.0.0
 */

if (!defined('ABSPATH')) {
    exit;
}

(function () {
    $host = isset($_SERVER['HTTP_HOST']) ? strtolower((string) $_SERVER['HTTP_HOST']) : '';
    $host = preg_replace('/:\d+$/', '', $host);
    if ('test.blackbyte.net' !== $host) {
        return;
    }

    $uri = isset($_SERVER['REQUEST_URI']) ? (string) $_SERVER['REQUEST_URI'] : '/';
    $path = (string) parse_url($uri, PHP_URL_PATH);
    $paths = ['/cart/', '/checkout/', '/my-account/'];
    if (!in_array($path, $paths, true)) {
        return;
    }

    $log = dirname(ABSPATH) . '/alp85-diagnostics.txt';
    ini_set('log_errors', '1');
    ini_set('error_log', $log);
    ini_set('display_errors', '0');

    register_shutdown_function(function () use ($log, $path) {
        $start = isset($_SERVER['REQUEST_TIME_FLOAT']) ? (float) $_SERVER['REQUEST_TIME_FLOAT'] : microtime(true);
        $duration = microtime(true) - $start;
        $error = error_get_last();
        $is_error = is_array($error) && in_array((int) $error['type'], [E_ERROR, E_PARSE, E_CORE_ERROR, E_COMPILE_ERROR, E_USER_ERROR], true);
        if ($duration < 1.5 && !$is_error) {
            return;
        }
        if (file_exists($log) && filesize($log) > 262144) {
            return;
        }

        global $wpdb;
        $queries = isset($wpdb) && isset($wpdb->num_queries) ? (int) $wpdb->num_queries : -1;
        $row = [
            'ts_utc' => gmdate('c'),
            'path' => $path,
            'status' => function_exists('http_response_code') ? (int) http_response_code() : 0,
            'duration_s' => round($duration, 3),
            'queries' => $queries,
            'memory_peak_mb' => round(memory_get_peak_usage(true) / 1048576, 1),
            'error_type' => $is_error ? (int) $error['type'] : 0,
            'error' => $is_error ? substr(preg_replace('/\s+/', ' ', (string) $error['message']), 0, 300) : '',
        ];
        file_put_contents($log, json_encode($row) . PHP_EOL, FILE_APPEND | LOCK_EX);
    });
})();
