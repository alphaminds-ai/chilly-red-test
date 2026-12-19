# SPEC-070 Controlled stall tests

Given the factory stalls when allocation is assignment without a spawned
worker, acknowledgement, heartbeat and verdict, when caps are breached,
when the dashboard goes stale, when validators are missing or fail, when
runners queue or fail, or when GitHub quota runs low, then each failure
must be detected deterministically and recovered by a named owner.

- `scripts/stall_detector.py` is pure logic: no network, no file I/O, no
  GitHub calls, no secrets. It takes one snapshot dict and returns findings
  with code, severity, owner, recovery action and recovery service level.
- Thresholds: idle over 60 seconds with no lease; heartbeat over 180
  seconds with an active lease; acknowledgement missed over 15 minutes;
  dashboard stale over 10 minutes; caps active 9, build 3, validation 3,
  ready 6, design 2, staging 2; runner queued over 15 minutes; runner
  failure, with zero-step failure classified as a billing or permission
  block, never a code failure; validator missing past verdict due time;
  validator FAIL; quota low below 1000 remaining; quota hard stop below
  500 remaining or an active hard-stop deadline.
- Exactly at a threshold is not a breach. Malformed snapshots never crash
  the detector.
- `tests/agents/test_stall_detector.py` injects each fault into a healthy
  fixture only (no real stall, no real agent, runner or quota harmed),
  polls on the production cadence for that signal (watchdog 60 seconds,
  dispatcher 5 minutes) at worst-case poll phase, measures detection time,
  applies the named recovery to the fixture, and asserts the finding
  clears within one cadence. Wired into `tests/run.py`.
- Evidence: `docs/evidence/stall-tests-2026-12-19.md`.
- Live chilly.red stays parked; provisioning dry-run stays ON.

## Acceptance criteria

- Given a healthy snapshot, when the detector runs, then it returns no findings.
- Given any one of the twelve injected faults, when the detector polls on
  that signal's production cadence, then the named finding appears within
  one cadence with severity, owner, recovery action and recovery service level.
- Given the named recovery applied to the fixture, when the detector polls
  again, then the finding clears within one cadence.
- Given a snapshot exactly at a threshold or malformed, when the detector
  runs, then it reports no breach for the boundary and never crashes.
