# Quality and Frontend owned theme testing skill record (2026-12-18)

Minutes card: mom-20261218-theme-testing-skill · Issue: #238 · Owners: qa-playwright + theme-build + ui-ux-design (Quality, Frontend and Experience) · Coordinator accountable. Sohail decided on 2026-12-18 to keep pull request #243 open with these new owners updating it instead of closing it.

## Question
Theme built from scratch (Frontend theme-build + Experience ui-ux-design built, Quality qa-playwright validated) shipped many UI bugs. Was it tested during building, who is responsible, what skill/tool was missed, and are skills/controls now in place and reflected on agent cards?

## Verified facts (coordinator, 2026-12-18)
- Missed skill: control-by-control Playwright testing with evidence before Done; rendering a template is not testing. Escapes covered interactive controls, cache behaviour, mobile states, end-to-end journeys.
- Controls since added: SPEC-034 interactive-control inventory gate, SPEC-037 forced CI guardrails, SPEC-040 visual screenshot gate, SPEC-044 shift-left quality, SPEC-055 pull wiring (15m pickup, 1h verdict), SPEC-053/054 keep-fix-rebuild + cache/session rebuild decision.
- Cache containment: stale PR #227 closed unmerged (never merge stale branch); reapplied PR #230 merged to main (fc57678), CI run 50297632151 success, Security run 50297632150 success. #219/#223 were re-verified open with status:in-review on 2026-12-18 at about 17:40 Asia/Dubai, pending two-session retest and Stage 6 parallel validation; rebuild tracked in #231, 3-day outer timebox for rebuild+validation.
- Gap found: agents/theme-build.md, ui-ux-design.md and qa-playwright.md still described older tooling (Playwright MCP/Linear) and did not name the control-by-control skill. This pull request adds it to those three Quality, Frontend and Experience charters only. It does not change Gemini card authority: the Gemini card keeps only the SPEC-056 dormant banner and its historical content, with no new Gemini duty.
- Baseline 2026-12-18 (GitHub issue-summary): 141 issues, 100 open, 45 labelled bug, 19 type:defect, 2 P1 cache defects in review. Escape rate per PR is not yet metered — unknown, not estimated.

## Historical Gemini advisory, now dormant (gemini-3.1-flash-lite, 2026-12-18, redacted prompt, no secrets/PII)

Gemini is dormant under SPEC-056 from 2026-12-18. This section is retained only as a historical record. Gemini is not a reviewer, next owner or daily measurement owner, and the Gemini API must not be called until Sohail reactivates it after latest-model verification.
Skill is covered by inventory gate + CI guardrails, but outdated charters leave a regression/bypass risk until institutionalised. Frontend must prove zero guardrail failures and functional controls; Experience must prove two-session retest without leakage; Quality must sign off no-dummy-control pass on mobile+desktop. Daily metrics: escape rate and inventory pass rate; stop on any P1 cache defect.

## Coordinator validation of the historical advisory
Accepted: charter gap, Done proofs, escape/inventory metrics, P1 stop. Adapted: live is parked, so escape = user-found or staging-found-after-Done, not production; the suggested numeric freeze thresholds are not adopted — SPEC-053 keep/fix/rebuild tripwires govern escalation. Gemini output is advisory, never verified fact.

## Daily measurement (owned by Coordinator and Quality, not a Gemini cycle)
The Coordinator and Quality (qa-playwright), with Frontend (theme-build) and Experience (ui-ux-design) supplying their proof evidence, measure open defects, new type:defect per day, user-found escapes, false-Done reopenings, inventory-gate pass rate, and the #219/#223 retest state. Report reduction or no reduction honestly against the 2026-12-18 baseline above, which is labelled with its baseline date and must not be presented as a current count.
