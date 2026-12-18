# Product story delivery skill (weakest point first)

Minutes card: mom-20261218-story-skill · Issue: #237 · Owners: Coordinator + Product, with Architect and Quality input · Date: 2026-12-18

> Historical origin: this document was first drafted under a Gemini performance-improvement plan. Gemini is dormant from 2026-12-18 under SPEC-056 and is not an owner, reviewer, next owner, or re-measure authority for this skill. Continuous improvement and performance-improvement ownership sits with the Muse Coordinator together with Architect, Product, and Quality. Do not call the Gemini API for this work.

## Decision being executed
Sohail, 2026-12-18: "customer story remain a week is not my problem, it is the problem with the agent who developed the user story. Shouldn't you update that skill there so that they are far more efficient and the weakest point becomes stronger?"
Learning: weak output means a weak skill. Fixing one story is not enough; the skill that produced it gets stronger, weakest point first.

## Weakest area (improvement target)
Product story delivery: a customer story remaining open about a week. Root causes this plan removes:
1. Stories sliced too large to finish and validate in one pull cycle.
2. Acceptance written as prose, not testable evidence, so "done" was arguable.
3. No hard validation gate: a story could sit, or be claimed done, without quality evidence.
4. No aging trigger: nothing forced re-slicing or escalation before a week passed.

## Stricter slicing rules (effective immediately for product and delivery lanes)
- One story equals one customer-visible outcome, independently testable on staging test.blackbyte.net, sized to finish build and validation within one working day. Anything larger is split before work starts, and the split is recorded on the issue.
- Every slice names the persona, the single outcome, the out-of-scope list, the owning lane, and the validator lanes named at build start (functional, security, defect, and frontend where applicable).
- No slice may bundle catalogue, checkout, authentication, and dashboard changes together. Shared-header or chrome impact must be its own checked item.
- The work-in-progress cap applies: a lane pulls the next slice only when the current one is in validation or done. Queued but not started slices are not "in progress".
- Aging rule: any story slice open for more than 48 hours without a validation verdict is automatically re-sliced or escalated as blocked with the exact blocker and unblocker. More than five days is a breach reported to Sohail, never silently carried.

## Acceptance evidence rules
- Acceptance criteria are written in Given/When/Then form, each mapped to a named test or check (test identifier, Playwright run, or API check) before build starts. No mapping means not ready.
- "Done" requires evidence links on the issue: the pull request, the checks result, the staging retest (mobile and desktop, light and dark where themed), and the validator verdicts. Intention, screenshots without checks, or code inspection alone never count as done.
- The completed count stays at zero until quality validation passes on the evidence record.
- A defect Sohail finds first is an escape: it reopens the story, triggers an audit of sibling stories claimed done the same way, and updates this skill in the same cycle.

## Validation rules
- Validators are pulled at build start, not after: acknowledgement within 15 minutes and verdict within one hour (tight service levels, SPEC-054 and SPEC-055).
- The verdict is pass or fail with evidence. A fail returns the slice to the owning lane in the same cycle with the exact failing criterion.
- Heartbeat at acknowledgement, working, every milestone, blocked (exact blocker and who unblocks it), and completed (evidence links). A missing heartbeat means not working.
- Dashboard refresh every 10 minutes. Stale status is a defect, labelled stale, and fixed in the same cycle.

## Re-measure plan (Coordinator and Product owned, with Architect and Quality input)
- Baseline (before): a customer story open for about seven days (Sohail observation, 2026-12-18); story completion tracked in the dashboard.
- Target (after): median slice cycle time of one working day or less from build to verdict; zero slices older than 48 hours without a verdict or blocked escalation; zero escapes claimed done without evidence.
- Coordinator and Product re-measure daily, with Architect and Quality input: list slices by age, count those older than 48 hours, count escapes, and report the weakest area first. This improvement plan stays open until seven consecutive days at target, then Sohail confirms closure. Do not self-close.
- Next review: 2026-12-19, in the Coordinator and Product daily re-measure.

## Guardrails
Staging test.blackbyte.net only; chilly.red live parked, no live changes; provisioning dry-run ON; no paid or destructive action; no credentials in chat, code, or logs; nothing product-related hardcoded (catalogue-derived only).

Agent: product
