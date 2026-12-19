# Dispatcher guardrails — countable handover, protected validators, respawn

Enforced by `scripts/dispatcher_guardrails.py` (pure classification/planning,
no GitHub calls; the dispatcher feeds it quota-gated CLI excerpts) and
`scripts/idle_watchdog.py` (protected lanes, respawn plan in `check` output).
Tests: `tests/agents/test_dispatcher_guardrails.py` and
`tests/agents/test_dispatcher_caps.py`, wired in `tests/run.py`.

## Countable HANDOFF / ACK / VERDICT — everything else is uncountable

A comment counts only when all hold; otherwise it is reported in
`uncountable[]` with a reason and never counted:

- On the pull request itself, not the linked issue (`on_issue_not_pr`).
- Trusted author only (`untrusted_author`); agents post as the repo owner
  account, a fork/random author can never ACK or verdict a slice.
- First line is the exact template with the exact full 40-hex head:
  - `HANDOFF head=<40hex> next owners qa-playwright,pentest-security,defect-hunter in parallel. ACK due +15m verdict due +60m`
  - `ACK <agent> <YYYY-MM-DD HH:MM Asia/Dubai> lease-30m head=<40hex>`
  - `VERDICT PASS|FAIL <agent> head=<40hex>`
  Abbreviated head, `head <sha>` without `=`, or head on a later line is
  `missing_exact_head_first_line`. Any other shape is `wrong_format`,
  including a HANDOFF/ACK/VERDICT buried below the first line.
- `VERDICT` embedded in an ACK body is `verdict_embedded_in_ack` and counts
  as neither ACK nor verdict; post them as separate comments.
- Head equals the PR's current head, else `stale_head` (re-ACK/re-verdict
  after every push; do not post duplicates for the same head).
- Agent is a named validator for the handover, else `unknown_validator`.
- Latest countable verdict per validator wins; a later FAIL blocks.

## Protected validators

Validators with an unacknowledged handover (or ACK without verdict) are
`protected_from_reassignment`: the dispatcher must not give that lane other
work, replace the validator, or generically wake it. `idle_watchdog.py`
lists them as `protected_validators`, excludes them from generic wake, and
rejects `lease <validator> <other-issue>`; leasing the same issue is the
respawn path. Only a countable verdict (or coordinator release) frees them.

## Respawn dropped/stale leases — dedupe + escalation 15/30/60

Unacknowledged handover at +15m, dropped lease, or stale (expired) lease
with no verdict produces a respawn entry for the same owner, deduped by
`pr+agent+head+level` (watchdog: `lane+issue+level`, persisted as
`last_respawn_key` on re-lease). Same level already respawned is suppressed
(`respawn_suppressed_dedupe`); the next level fires. Escalation 15/30/60:
`respawn` at 15m, `escalate_coordinator` at 30m,
`escalate_coordinator_architect` at 60m. Validation cap<=3 always: excess
respawns go to `respawn_queued_cap`, never spawned over cap.

## Smooth-handover proof table criteria

Every handover is proven, not asserted, against: ack<=15m,
heartbeat<=30m, verdict<=60m, validation cap<=3, and respawn
(planned/escalated/queued whenever a slice is unacked or dropped; PASS
trivially when nothing needs respawn). `proof_table()` renders:

| PR | ack<=15m | heartbeat<=30m | verdict<=60m | validation cap<=3 | respawn |
|---|---|---|---|---|---|
| #329 | PASS | unknown=FAIL until heartbeat evidence exists | PASS | FAIL when In Review exceeds 3 | PASS |

Heartbeat proof needs a lease/heartbeat timestamp per validator, not just
`lease-30m` text in the ACK; missing evidence is FAIL, never assumed PASS.
Live parked, dry-run ON. Gemini retired/removed, never a validator.

## Countable HANDOFF generator + validation queue order (2026-12-19)

Sohail decision: keep current triggers (sixty-second watchdog hook +
five-minute dispatcher poll), no webhook bridge for Chilly. Bottlenecks
are fixed in code instead of adding a receiver.

- Finishers never hand-type markers: `generate_handoff(head, owners,
  issue, evidence)` in `scripts/dispatcher_guardrails.py` emits the exact
  countable first line and refuses abbreviated/non-hex heads and
  empty/duplicate/retired owners (Gemini retired). `generate_ack` and
  `generate_verdict` do the same for ACK/VERDICT. CLI:
  `dispatcher_guardrails.py --generate-handoff --head <40hex>
  --owners qa-playwright,pentest-security,defect-hunter --issue N`.
- `order_validation_queue(items, active_validation)` is the single pull
  order when a validation slot frees: PR 318 first, then 336, then 332,
  then 325 (Sohail 2026-12-19), then oldest handover first. It splits
  active (validation cap 3 minus already active) from `queued_cap`;
  excess queues with one comment per PR/head, never a fourth lease.
- Protected validators keep their handover: lease to another issue is
  rejected by `idle_watchdog.py`, same-issue lease is the respawn path,
  respawn dedupe key is pr+agent+head+level (guardrails) /
  lane+issue+level+drop-epoch (watchdog, PR 336 caps slice).

Fix loop 2026-12-19: negative active_validation clamps to 0 (cap 3 absolute in evaluate and order_validation_queue); string/bytes next_owners rejected; gemini-prefixed retired variants rejected; HANDOFF csv is unspaced (generator and classifier agree, spaced or duplicate owners uncountable); ACK timestamps must be real calendar times.

Fix loop 2026-12-19 (pentest FAIL 7864013650): classify counts nothing
when validators is empty; HANDOFF next owners must be known validators and
non-retired; retired variants containing a gemini component (gemini2,
google-gemini, x-gemini) are rejected by classify and all generators;
unknown active_validation (None, bool, NaN, infinity, garbage) clamps to
cap 3 with zero slots and never crashes or widens; ACK declared time must
be within ten minutes of comment created_at (epoch or ISO-8601), missing
created_at is uncountable.

Retry-3 hardening (pentest 7864097891, defect 7864106074): non-finite or
unparseable `created_at` fails closed; any slug containing the retired
token (including `xgemini` suffix variants) never counts or generates;
the template must be on the actual first line (leading blank lines bury
it, spaces/tabs/CR normalisation only); `evaluate()` normalises epoch
and ISO-8601 `created_at` through `_created_epoch` for sorting,
handoff/ack/verdict times and respawn ages, failing closed on
unparseable timestamps.

## Dispatcher caps — excess queues, never spawns over cap (#334)

Caps active9 build3 validation3 ready6 design2 staging2 are enforced by
`idle_watchdog.py`, not prompt-only: `check` reports `caps` (used/cap per
station; ui-ux-design is dual-purpose and counts design+validation),
wake candidates beyond validation/other/ready slots queue in
`wake_queued_cap`, respawn excess queues in `respawn_queued_cap`, and a
new lease at cap is rejected exit 2 with `queued_cap: true` and the cap
name (renewing your own active lease is exempt). Ready6 covers wake +
respawn candidates. Parked Backlog (`parked_issues`) never wakes or
leases; suppressed pointers are reported in `parked_suppressed`.

Dedupe: a first lease never sets `last_respawn_key`, and the respawn
dedupe key carries the drop/handover epoch
(`lane:issue:level:epoch`). Live proof #334 (2026-12-19): cicd-devsecops
leased 10:33:00 Asia/Dubai, dropped 10:33:05, hook woke 10:33:31 with
`dropped_leases=[cicd-devsecops]`, same-owner respawn lease 10:34:28,
heartbeat 10:34:30 — but the old respawn plan suppressed the drop
because the initial lease had poisoned the dedupe key. That suppression
is the defect this section fixes; recovery must come from the respawn
plan, not only the hook wake.

Fix loop 2026-12-19: parked keys canonicalise variants (267, #267, 0267, 267-focus-cleanup, ALP-53-#267); wake+respawn share one candidate budget = min(ready6, active9 minus active leases), excess queues in wake_queued_cap/respawn_queued_cap; caps.ready.demand reports uncapped candidate demand.

Pentest fix loop 2026-12-19 (PR #336): parked candidates are filtered out of `respawn` and `respawn_queued_cap` in `respawn_plan()`/`check()` before any candidate budget is spent, and reported once per lane in `parked_suppressed` (dropped, stale and unacknowledged-handover parked lanes alike; they also leave `dropped_leases`/`protected_validators`). Parked matching treats every digit run as an issue-number token, so free-form pointers (`267.0`, `267abc`, `267/`) fail closed while `1267`/`2670` remain distinct issues.
