# Gemini Advisory Review — 2026-12-17 (Agent: gemini)

> **RETIRED/SUPERSEDED (SPEC-060, Sohail 2026-12-18 18:02 Asia/Dubai):** Gemini is retired/removed from the roster, assignment and next-owner labels; do not call the Gemini API or route work to it. Current owners: Coordinator + Architect (blocker way-outs), Coordinator + Architect/Product/Quality (improvement/PIP), Architect/Quality/Security/Defect Hunter/Frontend/Integration/Product (reviews). Text below is historical record, retained unaltered except this banner.

Status: Advisory only, Coordinator validates. Staging only, live parked, dry-run ON. Model gemini-3-flash-preview.

| ID | Defect | Priority | Root-cause hypothesis | Acceptance test |
|---|---|---|---|---|
| 001 | Intermittent empty checkout | P0 | Cart/checkout session race, session not persisting | Add to cart, refresh 10x, checkout persists 100% |
| 002 | My eSIMs/Reseller soft-404 | P0 | Broken route guards / data fetch before render | Logged-in reseller /my-esims/ 200 with data |
| 003 | My-account duplicate login | P1 | Redundant auth middleware / stale cookie loop | Login once lands dashboard, no second prompt |
| 004 | Search query redirect | P1 | Rewrite/catch-all misconfig | Search query loads results with params |
| 005 | Intermittent flag 404 | P1 | Case-sensitive asset names / CDN cache miss | Hard reload grid, all flags render |
| 006 | Cart header logo-only | P1 | Header CSS collapse / script mount fail | Cart header full chrome intact |

Summary: fix 001+002 first (revenue/delivery blockers), audit auth session for 003.
