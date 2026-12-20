<?php
/**
 * Plugin Name: Chilly Support Chatbot Loader (staging)
 * Description: Issue #108. The FTPS staging deploy syncs wp-content
 * files only and never activates plugins, so the merged chatbot
 * plugin stayed inactive on staging and its REST route 404ed. This
 * must-use loader loads it on the staging host only; live is parked
 * and never loads it.
 */
if (!defined('ABSPATH')) { exit; }

$chilly_support_chat_host = isset($_SERVER['HTTP_HOST'])
    ? strtolower((string) $_SERVER['HTTP_HOST']) : '';
// Strip any port before comparing.
$chilly_support_chat_host = explode(':', $chilly_support_chat_host)[0];
if ($chilly_support_chat_host === 'test.blackbyte.net') {
    $chilly_support_chat_plugin = dirname(__DIR__)
        . '/plugins/chilly-support-chatbot/chilly-support-chatbot.php';
    if (file_exists($chilly_support_chat_plugin)) {
        require_once $chilly_support_chat_plugin;
    }
}
unset($chilly_support_chat_host, $chilly_support_chat_plugin);
