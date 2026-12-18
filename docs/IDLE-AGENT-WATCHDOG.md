# Idle-agent watchdog (SPEC-033) — 60 seconds (Sohail, 2026-12-17)

Binding for all 22 Software Factory agents. Agents are lanes, not persistent
workers: assignment alone is not execution. A deterministic heartbeat
watchdog provokes idle lanes to explore the ready queue and pick work.

## Trigger
- heartbeat: every lane records last_activity + status in
  ~/workspace/chilly-factory/heartbeat.json via
  `python3 scripts/idle_watchdog.py heartbeat <slug> [status]`
  at start, stage change, blocker, and done. Dashboard shows idle count,
  per-agent last heartbeat, and idle duration (assignment != heartbeat).
- Hook `chilly-idle-watchdog` polls every 60 seconds (deterministic script,
  zero model tokens when silent). Lane idle >60 seconds with no active lease
  wakes the coordinator worker.
- Wake worker: explore ready queue (Linear CLI/MCP), pick highest severity
  task for that lane — defects first, In Review validators first, then
  Urgent/High ready slices — spawn lane subagent, record lease + issue,
  update Linear/dashboard heartbeat/idle count. No ready work: defined
  productive lane work (slice stories, QA hunt, docs/tests debt) or named
  blocker with Coordinator + Architect way-out; never silent idle.

## Anti-duplicate / token budget
- lease per lane (default 30m) + cooldown 10m after wake: no duplicate spawn
  for same lane/issue while lease active.
- WIP cap 3 build slices / 1 per lane; global concurrent watchdog spawns <=3.
- token budget: silent polls cost zero model tokens; wake only on state
  change, structured short handoff, SPEC-030 budgets apply. Repeated wake
  with no pickup escalates to tracker/coordinator, not retry loop.

## Guardrails
CLI>MCP>browser (SPEC-031). live parked, dry-run ON. No live/spend/
destructive/credentials/legal-pricing/outward without Sohail; those queue
for morning per SPEC-032, other lanes continue.

## Focus mode + retired lanes (2026-12-18, #267/#266)
- Focus mode (#267): `idle_watchdog.py focus --priority 1 --allow <csv> [--pause <csv>]`
  records focus_mode in heartbeat.json; `focus --off` lifts it only when Sohail
  lifts focus mode. While enabled only Priority 1 work is live: a lane is
  focus-paused unless allowed or its lane priority is 1 (`lease --priority 1`);
  explicit paused lanes/status always win. Focus-paused lanes are not counted
  in idle count, never woken, and their leases do not consume WIP/lease caps.
  Check reports focus_mode, focus_paused and paused_count.
- Gemini retired/removed (#266, SPEC-060 superseding SPEC-056): absent from
  KNOWN, no dormant state, never spawned/notified/woken; a stale retired
  heartbeat lane is ignored, reported under retired, and pruned on save;
  heartbeat/lease for it is rejected as retired. Blocker way-outs are
  Coordinator + Architect.
