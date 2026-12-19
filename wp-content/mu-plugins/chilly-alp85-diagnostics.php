<?php
/**
 * Plugin Name: Chilly ALP-85 Checkout Diagnostics
 * Description: Staging-only slow Woo request timing/error log outside docroot.
 * Version: 1.3.0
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
    // Rotate instead of stopping: a full log must never blind diagnostics
    // during the next slow/503 incident (2026-12-18 17:34 rotation gap).
    $rotate = function () use ($log) {
        if (file_exists($log) && filesize($log) > 262144) {
            @rename($log, $log . '.1');
        }
    };
    $rotate();
    ini_set('log_errors', '1');
    ini_set('error_log', $log);
    ini_set('display_errors', '0');

    global $wpdb;
    if (isset($wpdb)) {
        $wpdb->save_queries = true;
    }
    $request_id = bin2hex(random_bytes(4));
    $write = function (array $row) use ($log, $rotate) {
        $rotate();
        file_put_contents($log, json_encode($row) . PHP_EOL, FILE_APPEND | LOCK_EX);
    };
    $write([
        'ts_utc' => gmdate('c'),
        'request_id' => $request_id,
        'phase' => 'start',
        'path' => $path,
    ]);

    $marks = [];
    $http_hosts = [];
    $http_start = [];
    foreach (['plugins_loaded', 'init', 'wp', 'template_redirect', 'wp_head', 'wp_footer'] as $hook) {
        add_action($hook, function () use (&$marks, $hook) {
            $marks[$hook] = round(microtime(true) - (float) $_SERVER['REQUEST_TIME_FLOAT'], 3);
        }, 9999);
    }
    add_filter('pre_http_request', function ($pre, $args, $url) use (&$http_start) {
        $host = (string) parse_url((string) $url, PHP_URL_HOST);
        $http_start[$host][] = microtime(true);
        return $pre;
    }, 9999, 3);
    add_action('http_api_debug', function ($response, $context, $class, $args, $url) use (&$http_hosts, &$http_start) {
        $host = (string) parse_url((string) $url, PHP_URL_HOST);
        $started = !empty($http_start[$host]) ? array_shift($http_start[$host]) : microtime(true);
        if (!isset($http_hosts[$host])) {
            $http_hosts[$host] = ['count' => 0, 'time_s' => 0.0];
        }
        $http_hosts[$host]['count']++;
        $http_hosts[$host]['time_s'] = round($http_hosts[$host]['time_s'] + (microtime(true) - $started), 3);
    }, 9999, 5);

    register_shutdown_function(function () use ($log, $path, $request_id, $write, &$marks, &$http_hosts) {
        $start = isset($_SERVER['REQUEST_TIME_FLOAT']) ? (float) $_SERVER['REQUEST_TIME_FLOAT'] : microtime(true);
        $duration = microtime(true) - $start;
        $error = error_get_last();
        $is_error = is_array($error) && in_array((int) $error['type'], [E_ERROR, E_PARSE, E_CORE_ERROR, E_COMPILE_ERROR, E_USER_ERROR], true);
        if ($duration < 1.5 && !$is_error) {
            $write([
                'ts_utc' => gmdate('c'),
                'request_id' => $request_id,
                'phase' => 'end',
                'path' => $path,
                'status' => function_exists('http_response_code') ? (int) http_response_code() : 0,
                'duration_s' => round($duration, 3),
            ]);
            return;
        }

        global $wpdb;
        $queries = isset($wpdb) && isset($wpdb->num_queries) ? (int) $wpdb->num_queries : -1;
        $query_callers = [];
        if (isset($wpdb) && !empty($wpdb->queries) && is_array($wpdb->queries)) {
            foreach ($wpdb->queries as $query) {
                $caller = isset($query[2]) ? (string) $query[2] : 'unknown';
                $caller = substr(preg_replace('/\s+/', ' ', $caller), 0, 160);
                if (!isset($query_callers[$caller])) {
                    $query_callers[$caller] = ['count' => 0, 'time_s' => 0.0];
                }
                $query_callers[$caller]['count']++;
                $query_callers[$caller]['time_s'] += isset($query[1]) ? (float) $query[1] : 0.0;
            }
            foreach ($query_callers as $caller => $stats) {
                $query_callers[$caller]['time_s'] = round($stats['time_s'], 3);
            }
            uasort($query_callers, function ($a, $b) {
                return $b['time_s'] <=> $a['time_s'];
            });
            $query_callers = array_slice($query_callers, 0, 8, true);
        }
        $row = [
            'ts_utc' => gmdate('c'),
            'request_id' => $request_id,
            'phase' => 'end',
            'path' => $path,
            'status' => function_exists('http_response_code') ? (int) http_response_code() : 0,
            'duration_s' => round($duration, 3),
            'queries' => $queries,
            'query_callers' => $query_callers,
            'marks' => $marks,
            'http_hosts' => $http_hosts,
            'memory_peak_mb' => round(memory_get_peak_usage(true) / 1048576, 1),
            'error_type' => $is_error ? (int) $error['type'] : 0,
            'error' => $is_error ? substr(preg_replace('/\s+/', ' ', (string) $error['message']), 0, 300) : '',
        ];
        $write($row);
    });
})();
