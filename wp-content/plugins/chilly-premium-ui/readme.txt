=== Chilly Premium UI ===
Contributors: chilly
Tags: woocommerce, esim, destinations, dashboard, chatbot
Requires at least: 6.0
Tested up to: 6.8
Requires PHP: 7.4
Stable tag: 1.0.0
License: Proprietary — Chilly internal use

Companion plugin for the Chilly Premium theme. Native WooCommerce
data-driven destinations/plans, account, support, guides and
DEMO-labelled dashboards. Dry-run only: no supplier calls, no
orders, no provisioning, no secrets.

== Shortcodes ==
[chilly_premium_home]                Hero + destination search + popular + trust + plans
[chilly_premium_destinations]        Searchable destination grid (product_cat)
[chilly_premium_destination_plans]   Plans for a category (attr/query/archive)
[chilly_premium_product_extra]       Hotspot/IP/network facts (honest unknown)
[chilly_premium_login]               Email-code UI (non-functional demo)
[chilly_premium_my_esims]            DEMO usage meter, QR install steps, top-up disabled
[chilly_premium_support]             FAQ + mailto support ticket form
[chilly_premium_guides]              Latest posts + help pages
[chilly_premium_ip_hotspot]          Plans with verified hotspot/local-IP attributes
[chilly_premium_reseller_dashboard]  DEMO analytics (reseller role/admin)
[chilly_premium_affiliate_dashboard] DEMO analytics (affiliate role/admin)
[chilly_premium_admin_analytics]     DEMO analytics (manage_options)
[chilly_premium_supplier_ops]        DEMO supplier ops (manage_options, no supplier calls)
[chilly_premium_chatbot]             Canned-answer chat widget, handoff to support@

== Pages ==
Activation creates NO pages. Create them on demand from
wp-admin → Chilly Premium → "Create missing pages" (nonce +
capability protected), or call chilly_premium_create_pages()
via WP-CLI/MCP. Home is the theme front-page template (skipped).

== Changelog ==
= 1.0.0 =
Initial release. Dry-run/demo throughout.
