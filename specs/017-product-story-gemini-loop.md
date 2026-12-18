# SPEC-017 Product + User Stories + Gemini Continuous Story Loop

> **RETIRED/SUPERSEDED (SPEC-060, Sohail 2026-12-18 18:02 Asia/Dubai):** Gemini is retired/removed from the roster, assignment and next-owner labels; do not call the Gemini API or route work to it. Current owners: Coordinator + Architect (blocker way-outs), Coordinator + Architect/Product/Quality (improvement/PIP), Architect/Quality/Security/Defect Hunter/Frontend/Integration/Product (reviews). Text below is historical record, retained unaltered except this banner.

Status: Implemented 2026-12-17 (test only, live chilly.red parked, dry-run ON) | Owner: product | Advisory: gemini | Validator/tracker: coordinator + notion-linear

Note: `user-stories` merged into `product` in SPEC-016 (24 active agents). Product owns stories; no work assigned to the deprecated alias.

## Loop (daily, proactive)
1. **Ideate** — product + gemini (advisory only, no secrets/PII/customer data) propose max 5 new feature/story ideas per batch from gaps in SPEC-004, defects, support themes, supplier API capability, analytics (when IDs exist).
2. **Dedupe/score** — product checks SPEC-004 (28 stories), `docs/PRODUCT-STORY-BACKLOG.md`, Linear; scores value/effort/risk/dependency; coordinator validates Gemini claims (reject invented prices, supplier capability, legal/finance assumptions).
3. **Draft** — each idea: ID, persona, As a/I want/So that, Given/When/Then acceptance, test ID, owner lane, effort, risk, dependency, recommendation (approve/defer/reject).
4. **Record** — Git backlog is source of truth; Notion progress page mirror/comment same cycle; dashboard product+gemini activity updated same cycle. Linear: one loop-tracking issue; per-story Linear issue created ONLY after Sohail approves (no backlog spam).
5. **Sohail approval (each story, batched)** — one batched request per batch with numbered stories + options: approve all recommended / approve numbers / defer / reject. No build, spend, outward, legal/pricing change before approval.
6. **Approved** — story added to SPEC-004, Linear issue to owning lane agent, TDD failing test first, normal DevSecOps cycle, QA validated before Done/coins.
7. **Rejected/deferred** — reason recorded in backlog; not re-pitched for 30 days unless evidence changes.

## Cadence / anti-spam
- Daily batch cron `chilly-product-story-loop-daily`; if previous batch still awaiting Sohail, new ideas are recorded silently in backlog/Notion and NOT re-asked — approval request only when batch changes or Sohail replies.
- All agents update own activity/status/progress/next in dashboard + Linear/Notion at start/stage/blocker/done (SPEC-014/016); product/gemini update every story-loop cycle.

## Acceptance
- T-STORY-LOOP-01 validator: spec + backlog exist, every idea has ID/persona/GWT/test/recommendation/status, none marked approved without Sohail decision recorded.
- T-STORY-LOOP-02: Notion mirror + dashboard activity updated each batch; Linear issue only post-approval.
