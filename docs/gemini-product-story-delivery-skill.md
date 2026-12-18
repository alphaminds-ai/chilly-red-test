# Gemini PIP — Product story delivery skill (weakest point first)

Minutes card: mom-20261218-story-skill · Issue: #237 · Owner: gemini (Independent Reviewer) · Date: 2026-12-18

## Decision being executed
Sohail, 2026-12-18: "customer story remain a week is not my problem, it is the problem with the agent who developed the user story. Shouldn't you update that skill there so that they are far more efficient and the weakest point becomes stronger?"
Learning: weak output means a weak skill. Fixing one story is not enough; the skill that produced it gets stronger, weakest point first.

## Weakest area (PIP target)
Product story delivery: a customer story remaining open about a week. Root causes this PIP removes:
1. Stories sliced too large to finish and validate in one pull cycle.
2. Acceptance written as prose, not testable evidence, so "done" was arguable.
3. No hard validation gate: a story could sit, or be claimed done, without QA evidence.
4. No aging trigger: nothing forced re-slicing or escalation before a week passed.

## Stricter slicing rules (effective immediately for product + delivery lanes)
- One story = one customer-visible outcome, independently testable on staging test.blackbyte.net, sized to finish build + validation within 1 working day. Anything larger is split before work starts; the split is recorded on the issue.
- Every slice names: persona, single outcome, out-of-scope list, owning lane, validator lanes named at build start (functional, security, defect, frontend where applicable).
- No slice may bundle catalogue, checkout, auth and dashboard changes together; shared-header/chrome impact must be its own checked item.
- Work-in-progress cap applies: a lane pulls the next slice only when the current one is in validation or done; queued-but-not-started slices are not "in progress".
- Aging rule: any story slice open >48h without a validation verdict is automatically re-sliced or escalated blocked with exact blocker and unblocker; >5 days is a PIP breach reported to Sohail, never silently carried.

## Acceptance evidence rules
- Acceptance criteria in Given/When/Then, each mapped to a named test or check (test id, Playwright run, or API check) before build starts. No mapping = not ready.
- "Done" requires evidence links on the issue: pull request, checks result, staging retest (mobile + desktop, light + dark where themed), and validator verdicts. Intention, screenshots without checks, or code inspection alone never count as done.
- Completed count stays 0 until quality validation passes on the evidence record.
- A defect Sohail finds first is an escape: it reopens the story, triggers audit of sibling stories claimed done the same way, and updates this skill in the same cycle.

## Validation rules
- Validators are pulled at build start, not after: acknowledgement 15m, verdict 1h (tight service levels, SPEC-054/055).
- Verdict is pass/fail with evidence; fail returns the slice to the owning lane same cycle with the exact failing criterion.
- Heartbeat at acknowledgement, working, every milestone, blocked (exact blocker + who unblocks), completed (evidence links). Missing heartbeat = not working.
- Dashboard refresh 10m; stale status is a defect, labelled stale, fixed same cycle.

## Re-measure plan (Gemini daily continuous-improvement cycle)
- Baseline (before): customer story open ~7 days (Sohail observation, 2026-12-18); story completion tracked in dashboard (High46 slices).
- Target (after): median slice cycle time <=1 working day build-to-verdict; zero slices >48h without verdict or blocked escalation; zero escapes claimed done without evidence.
- Gemini re-measures daily: list slices by age, count >48h, count escapes, report weakest area first; PIP stays open until 7 consecutive days at target, then Sohail confirms closure. Do not self-close.
- Next review: 2026-12-19 daily cycle.

## Guardrails
Staging test.blackbyte.net only; chilly.red live parked, no live changes; provisioning dry-run ON; no paid/destructive action; no credentials in chat/code/logs; nothing product-related hardcoded (catalogue-derived only).

Agent: gemini
