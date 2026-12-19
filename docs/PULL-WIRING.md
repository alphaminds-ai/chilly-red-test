# Pull wiring — job done -> next owner pulls (SPEC-055)

> **SPEC-056 DORMANT (Sohail, 2026-12-18):** Gemini is DORMANT, not deleted, and not trusted for review until Sohail reactivates it after latest-model verification. Only gemini-3.1-flash-lite was available; stronger/latest models were unavailable or quota-blocked. Do not call the Gemini API or route reviews/escalations/blocker way-outs to Gemini. Owners now: improvement/PIP = Muse Coordinator + Architect/Product/Quality; blocker way-outs = Coordinator + Architect; reviews = Architect/Quality/Security/Defect Hunter/Frontend/Integration/Product. Gemini mentions below are historical unless they say dormant. Issue #225.

Sohail, 2026-12-18: agents must pull as soon as the job is done.
Audit 16:55 Asia/Dubai found no event/pull trigger existed.

## Discrepancy evidence
- #219/#223 In Review with only finder/fixer agent label; validators named in prose only; no ack, heartbeat, pickup/verdict deadline, or next-owner field in GitHub (63 labels, none next-owner/ack/heartbeat/validator; assignees empty 91/91 open issues).
- Dashboard fresh but #223 status Todo vs status:in-review label hid it from In Review queue; no nextOwner/enteredReviewAt/per-validator ack/verdict fields; chase queue hardcoded Quality+Architect, SLA 30m/2h vs tight 15m/1h.
- Watchdog 60s polled local heartbeat only, wake cap `3-active_leases` = 0 with >=3 leases, prompt still Linear; tracker 30m/coordinator 2h polling cannot meet 15m pickup. QA leased ALP-90, Defect ALP-85, only Security on #219.
- Skill contradictions: personal repos, Linear-authoritative/mirror, MCP-first, stale timers vs SPEC-052/053/054.

## Binding rule (all agents)
Finisher, same turn job is done: status:in-review + next-owner agent labels
(qa-playwright + pentest-security + defect-hunter parallel, +ui-ux-design
frontend slice for UI) + HANDOFF comment (handoff_at, next owners,
pickup-ack due +15m, verdict due +1h) + lease release + spawn/notify next
owners. Never wait for tracker/coordinator.
Receiver: ACK immediately (comment `ACK <agent> <time Asia/Dubai> lease-30m`
+ heartbeat lease), updates <=30m, verdict PASS/FAIL + evidence <=1h.
Validation cap 3 parallel slices separate from Build WIP 3; CONWIP 9.
Gemini is never a next owner while dormant (SPEC-056); dispatcher must not
spawn/notify it. Reviews pull Architect/Quality/Security/Defect Hunter/
Frontend/Integration/Product as applicable.
Assignment/label/card alone is NOT execution; ack+heartbeat+evidence is.

## Automation
- Cron `chilly-pull-dispatcher-5m`: scans In Review/handoffs every 5m,
  spawns unacked next owners in parallel, breach comment + dashboard
  blocker + coordinator escalation (pickup>15m, ack>30m, verdict>1h,
  blocked>30m, dashboard>10m).
- Idle watchdog 60s: validation lanes wake under own cap 3 regardless of
  build leases; prompt org-GitHub only. Backstop, not primary pull path.
- Dashboard: server-derived validation pull queue, per-slice ack/heartbeat/
  verdict, status/label reconciliation, overdue = internal blocker.

## Immediate fix 2026-12-18
Validator labels + HANDOFF comments on #219/#223 (ack due 17:06, verdict
17:51 Asia/Dubai), three validators spawned ACK-first, #188 ack-required
comment, #225 linked to #231, skill supersession banner + SPEC-055,
watchdog cap fixed+tested, dispatcher cron created.
Live parked, dry-run ON.

## Merge gate (SPEC-062, 2026-12-19)
Dispatcher spawns qa-playwright + pentest-security + defect-hunter in
parallel on HANDOFF; each ACKs with heartbeat `lease-30m` and returns
`VERDICT PASS|FAIL <agent> head=<sha>`. Auto-merge stays blocked until
`scripts/pr_merge_gate.py` passes for the exact head: QA gate, Security
checks, Stage 6 defect slice and Stage 05 full suite green plus the full
trusted HANDOFF/ACK/VERDICT PASS chain. The dispatcher never enables or
performs a merge while the gate is BLOCKED; it escalates the named
blockers. Contract: docs/PR-MERGE-GATE.md. Live parked, dry-run ON.
