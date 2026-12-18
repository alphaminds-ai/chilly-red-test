# Gemini review — theme testing skill (2026-12-18)

Minutes card: mom-20261218-theme-testing-skill · Issue: #238 · Owner: gemini (Independent Reviewer) · Coordinator accountable.

## Question
Theme built from scratch (Frontend theme-build + Experience ui-ux-design built, Quality qa-playwright validated) shipped many UI bugs. Was it tested during building, who is responsible, what skill/tool was missed, and are skills/controls now in place and reflected on agent cards?

## Verified facts (coordinator, 2026-12-18)
- Missed skill: control-by-control Playwright testing with evidence before Done; rendering a template is not testing. Escapes covered interactive controls, cache behaviour, mobile states, end-to-end journeys.
- Controls since added: SPEC-034 interactive-control inventory gate, SPEC-037 forced CI guardrails, SPEC-040 visual screenshot gate, SPEC-044 shift-left quality, SPEC-055 pull wiring (15m pickup, 1h verdict), SPEC-053/054 keep-fix-rebuild + cache/session rebuild decision.
- Cache containment: stale PR #227 closed unmerged (never merge stale branch); reapplied PR #230 merged to main (fc57678), CI run 50297632151 success, Security run 50297632150 success. #219/#223 remain in review pending two-session retest + Stage 6 parallel validation; rebuild tracked in #231, 3-day outer timebox for rebuild+validation.
- Gap found: agents/theme-build.md, ui-ux-design.md, qa-playwright.md, gemini.md still described older tooling (Playwright MCP/Linear) and did not name the control-by-control skill. This PR adds it to all four charters.
- Baseline 2026-12-18 (GitHub issue-summary): 141 issues, 100 open, 45 labelled bug, 19 type:defect, 2 P1 cache defects in review. Escape rate per PR is not yet metered — unknown, not estimated.

## Gemini advisory (gemini-3.1-flash-lite, 2026-12-18, redacted prompt, no secrets/PII)
Skill is covered by inventory gate + CI guardrails, but outdated charters leave a regression/bypass risk until institutionalised. Frontend must prove zero guardrail failures and functional controls; Experience must prove two-session retest without leakage; Quality must sign off no-dummy-control pass on mobile+desktop. Daily metrics: escape rate and inventory pass rate; stop on any P1 cache defect.

## Coordinator validation of advisory
Accepted: charter gap, Done proofs, escape/inventory metrics, P1 stop. Adapted: live is parked, so escape = user-found or staging-found-after-Done, not production; the suggested numeric freeze thresholds are not adopted — SPEC-053 keep/fix/rebuild tripwires govern escalation. Gemini output is advisory, never verified fact.

## Daily measurement (Gemini cycle, coordinator accountable)
Open defects, new type:defect per day, user-found escapes, false-Done reopenings, inventory-gate pass rate, #219/#223 retest state. Report reduction or no reduction honestly against the baseline above.
