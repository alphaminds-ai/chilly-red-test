# SPEC-009: Checkout persistence + routing guards (Gemini 001-006)
Status: Validated staging 2026-12-17 (commit f4ae315; checkout 10/10 curl + Playwright item summary 9.36, my-esims/reseller real pages, search cpui_q preserved, flag URLs 0 legacy, cart cluster DOM-visible; affiliate still redirects to /my-account/affiliate/ by legacy handler) | Approved (Sohail approved Gemini all 4, 2026-12-17) | Owner: theme-build/plugin-build/qa-playwright | Repo: chilly-red-test staging ONLY, live chilly.red parked, dry-run ON, no orders/spend

## Problem (evidence 2026-12-17 staging)
- 001 P0 intermittent empty checkout: server summary renders, but legacy AJAX refresh
  (`chilly_checkout_summary`) wipes server rows / hides wrap when a session race returns
  count=0, while native Woo summary is CSS-hidden => empty/0.00 checkout.
- 002 P0 /my-esims/ + /reseller/ soft-404 (HTTP 200 blog index, "Nothing found"): pages
  exist (IDs 47/50) but `add_rewrite_endpoint(...,EP_ROOT|EP_PAGES)` in legacy plugins
  (chilly-esimaccess my-esims, chilly-platform reseller/affiliate) hijacks top-level slugs.
- 003 P1 duplicate login: page-my-account template embeds [chilly_premium_my_esims]
  guest notice above Woo login.
- 004 P1 search: /?s=uae -> ?s=uae&post_type=product -> /all-destinations/ (query lost).
- 005 P1 flag 404 race: legacy JS emits chilly-ui/flags/*.svg (not bundled there).
- 006 P1 cart header logo-only: legacy CSS/JS hides/removes premium header actions on cart.

## Scope
In: repo-owned guard in chilly-premium-ui (includes/guards.php) + theme template/CSS/JS;
staging deploy via da2mcp file_write with .bak backups + GitHub push; Playwright QA.
Out: live changes, orders, payments, provisioning, supplier writes, legacy plugin rewrites
(guard is reversible; root-cause EP_ROOT fix belongs to legacy owners Wave 2).

## Acceptance criteria
- AC1 Given item in cart, When /checkout/ loads/refreshed 10x, Then summary shows item+total
  every time; an empty AJAX response never wipes a non-empty server summary. (T-GUARD-1, T-E2E-C04)
- AC2 Given guest/customer/reseller, When /my-esims/ or /reseller/ loads, Then real page
  (title/H1, sign-in gate or dashboard), never blog "Nothing found"; /my-account/my-esims/
  endpoint still works. (T-GUARD-2)
- AC3 Given guest, When /my-account/ loads, Then exactly one login affordance. (T-GUARD-3)
- AC4 Given /?s=uae, When loaded, Then destinations filtered by "uae" (query preserved). (T-GUARD-4)
- AC5 Given destinations grid hard-reload x10, Then zero flag 404s; bundled flag or ISO chip. (T-GUARD-5)
- AC6 Given /cart/ 320-1440 light/dark, Then full header cluster visible, no overflow. (T-GUARD-6)
- AC7 Dry-run ON, no order placed, live untouched. (T-GUARD-7)

## Rollback
Restore .bak-<ts> files via da2mcp / revert commit; guard flush option cpui_guard_version;
rewrite flush restores legacy rules. No DB content deleted.
