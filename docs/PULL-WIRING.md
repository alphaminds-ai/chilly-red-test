# Pull wiring — job done -> next owner pulls (SPEC-055)

> **SPEC-060 RETIRED (Sohail, 2026-12-18 18:02 Asia/Dubai, supersedes SPEC-056 dormant):** Gemini is retired and removed from the agent roster, assignment, next-owner labels, dispatcher/watchdog and dashboard. Do not call the Gemini API and do not route reviews, escalations, blocker way-outs, continuous improvement or PIP to Gemini. Owners: improvement/PIP = Muse Coordinator + Architect/Product/Quality; blocker way-outs = Coordinator + Architect; reviews = Architect/Quality/Security/Defect Hunter/Frontend/Integration/Product; keep/fix/rebuild = Coordinator + Architect + Product. Historical Gemini mentions below are retired/superseded record only. Issue #225.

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
Gemini is retired/removed and never a next owner (SPEC-060); dispatcher/watchdog must not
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
