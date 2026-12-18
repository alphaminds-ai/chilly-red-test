# Gemini blocker way-outs — 2026-12-17

> **RETIRED/SUPERSEDED (SPEC-060, Sohail 2026-12-18 18:02 Asia/Dubai):** Gemini is retired/removed from the roster, assignment and next-owner labels; do not call the Gemini API or route work to it. Current owners: Coordinator + Architect (blocker way-outs), Coordinator + Architect/Product/Quality (improvement/PIP), Architect/Quality/Security/Defect Hunter/Frontend/Integration/Product (reviews). Text below is historical record, retained unaltered except this banner.


> **SPEC-056 DORMANT (Sohail, 2026-12-18):** Gemini is DORMANT, not deleted, and not trusted for review until Sohail reactivates it after latest-model verification. Only gemini-3.1-flash-lite was available; stronger/latest models were unavailable or quota-blocked. Do not call the Gemini API or route reviews/escalations/blocker way-outs to Gemini. Owners now: improvement/PIP = Muse Coordinator + Architect/Product/Quality; blocker way-outs = Coordinator + Architect; reviews = Architect/Quality/Security/Defect Hunter/Frontend/Integration/Product. Gemini mentions below are historical unless they say dormant. Issue #225.

Sohail rule: **No blocker visible as a dead end.** Every blocker is assigned to
Gemini (advisory) to answer with a way out; Coordinator validates; owning agent
implements via TDD/SDD. Dashboard/Linear/Notion show: item → Gemini way-out →
owner agent → next action → evidence to close. Owner-only decisions are batched,
never scattered. Live chilly.red parked, dry-run ON, no spend/outward/live
without Sohail approval.

Gemini model: gemini-3-flash-preview, asked 2026-12-17. Coordinator corrections
applied (Gemini suggestions rejected where unsafe/invented): no dummy analytics
IDs, no mock/invented supplier prices or markup %, no Stitch helper bypass, no
hardcoding dark theme, no invented $ test amount.

| Item | Gemini way-out (Coordinator-validated) | Owner | Next action / evidence |
|---|---|---|---|
| Duplicate Linear ALP-5/11, 6/12, 7/13 | Keep lower ID canonical, close higher as duplicate, merge evidence links | notion-linear | Clean backlog, links preserved |
| Analytics IDs missing | Keep analytics disabled blank-ID config + consent/events spec ready; no dummy IDs | analytics | IDs from Sohail later; config test pass |
| Supplier rates/mapping | Replicas stay draft/hidden blank price; intake validator ready; chase Thomas/Quadcell in existing threads only | supplier-api | Rate sheet/export → mapping PR |
| Stitch create_project blocked | UI/UX uses Figma + HTML/PNG/tokens meanwhile; Stitch read/generate only | ui-ux-design | Sohail authorizes unblock (batched) |
| DKIM signing unproven | Role-mail classifier + headers ready; verify via BonoHost ticket / authenticated SMTP option prepared | mail-role-email | DKIM-Signature evidence |
| Legal copy | Existing legal pages stay; draft changes in Git for review, no placeholder publish | legal-compliance | Sohail sign-off (batched) |
| Logged-in QA account | Self-register throwaway staging test account, delete after; no Sohail credentials | qa-playwright | Logged-in matrix evidence |
| Plan-card click + flag 404 | TDD failing test first, plugin-build fix, QA retest Playwright | plugin-build → qa-playwright | Click selects, checkout, console 0 |
| Latest HEAD Actions green | Browser-github syncs workflow via GitHub UI (MCP 403), verify CI/Security/QA/Deploy | browser-github | Green run links in ALP-7 |
| Paid order dry-run | Stay dry-run ON; $0/dry-run flow proof only | payments | Sohail approves one controlled order (batched) |
| NOWPayments card/KYB | Await reply in existing ticket; checkout copy stays honest conditional | payments | Reply → KYB checklist |
| GitHub free branch limits | CODEOWNERS + PR template + CI required by process; Pro optional | cicd-devsecops | PR evidence; Pro decision batched |
| QA missed dark/light | SPEC-012/014: manual toggle test html[data-theme=dark]+contrast+screenshot diff, failing test first | qa-playwright + ui-ux-design | Dark/light matrix pass |

## Batched owner decisions (one reply)
1. Authorize Stitch create_project unblock? 2. Analytics IDs when ready.
3. Legal copy sign-off when draft ready. 4. One controlled paid order dry-run OFF
(later, after Wave exit green). 5. GitHub Pro $4/mo optional.
Nothing else waits on Sohail — agents proceed on way-outs above.
