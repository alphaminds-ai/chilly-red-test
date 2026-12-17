<?php
// Integration contract (staging): catalog data-driven, no hardcoded prices.
// Run against staging via QA gate; this file documents assertions for WP bootstrap harness.
$assertions=['published products drive destinations','TEST/replica drafts hidden from search/sitemap/feed','dry-run blocks provisioning writes'];
foreach($assertions as $a) echo "TODO staging: $a\n";
