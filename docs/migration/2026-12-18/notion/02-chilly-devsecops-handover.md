# Chilly DevSecOps Handover — chilly-red-test

> Exported read-only from Notion on 2026-12-18 for Chilly Software Factory migration inventory (Priority 1 slice C). Notion was not changed. Source page ID: `439f20eb74b0816e850cd3ffef8f3706`. Source URL: https://app.notion.com/p/439f20eb74b0816e850cd3ffef8f3706. Page last edited (Notion): 2026-12-17T13:19:57.489Z. Export retrieved: 2026-12-18T07:32:55.707Z UTC.
> Content below is the page body as returned by `notion-fetch` via `/opt/hatch/bin/notion-cli` (Notion-flavoured Markdown), with the fetch wrapper removed.

## Purpose

DevSecOps handover mirror for the Chilly test repository only. This page is a sync proof / summary; the repository remains the source of truth.

- Repository: [github.com/sohail-adnan/chilly-red-test](https://github.com/sohail-adnan/chilly-red-test)
- Scope: chilly-red-test / staging only
- Live [chilly.red](http://chilly.red): parked / deprecated — no live changes or deploys
- Provisioning dry-run: ON — no controlled paid order / QR / refund until Sohail explicitly approves turning dry-run off
- Secrets / PII: none in this page; supplier keys and tokens stay in secure/private config, never in chat, public code, plain-text files, or logs

## Specs summary

- WordPress / WooCommerce eSIM storefront, data-driven from published products/categories (no hardcoded product, destination, or price content).
- Native WordPress/WooCommerce first; custom plugins only for gaps, one feature per plugin, no duplicated UI.
- Supplier layer coordinated behind server-side controls; resellers/customers get no direct supplier access and no wp-admin — frontend dashboards only.
- Unified email-code login/register for customers, resellers, and affiliates; admin login unchanged.
- MCP-first operations (DirectAdmin / mail / WordPress / Cloudflare MCP before browser); browser/Playwright for visual QA or when MCP cannot.
- Staging-first: test on staging before any live consideration; live is currently parked.

## Stories / acceptance themes

- As an operator, I can deploy to staging via CI/FTPS and verify before any promotion decision.
- As an admin, I can keep provisioning in dry-run and approve a controlled paid order explicitly.
- As a customer/reseller/affiliate, I use frontend dashboards only, with role-scoped access.
- As a maintainer, I can audit security controls (payment IPN fail-closed, scoped/hashed MCP tokens, rate limits, security headers) without exposing secrets.

## Runbook summary

1. Work in chilly-red-test only; do not deploy to live [chilly.red](http://chilly.red).
2. Run CI on the test repo; deploy to staging only after CI passes.
3. Verify staging visually and functionally at mobile, tablet, and desktop widths, light and dark, hard-refreshed, including checkout and dashboards.
4. Keep dry-run ON; record any controlled-order approval explicitly before changing it.
5. Check backups are private, outside docroot, with checksum manifest; restore drill requires explicit test-DB approval.
6. Rotate any exposed token/password through secure storage; never paste secrets into issues, pages, or logs.

## Evidence

- Test repository: [github.com/sohail-adnan/chilly-red-test](https://github.com/sohail-adnan/chilly-red-test)
- CI and FTPS staging deploy were reported successful for the test repo (2026-12-17 direction change); live repo deploy is manual-only and parked.
- This Notion page and the Linear read-only check below are the sync proof for this handover.

## Sync status checklist

- [x] Notion searched before create — no existing Chilly handover page found
- [x] Notion handover page created (this page)
- [x] Linear searched before create — no existing Chilly DevSecOps handover issue/project found in team AlphaMinds (ALP)
- [ ] Linear issue/project created — BLOCKED: Linear write scopes issues.create and projects.create are not granted (read-only grant); additional Linear access consent is required before creation
- [x] Dry-run remains ON; live [chilly.red](http://chilly.red) untouched
