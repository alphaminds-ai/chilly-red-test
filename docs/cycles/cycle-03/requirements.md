# Cycle 03 requirements.md (Stage 01)

Issue #250. Slice: ACK and heartbeat. Goal: Per-validator ACK is anchored, owner-matched, due +15m ceiling +30m, heartbeat lease named.
Acceptance: AC1 Given the cycle trigger fires, When the slice runs, Then Per-validator ACK is anchored, owner-matched, due +15m ceiling +30m, heartbeat lease named. (Test: T-060-1)
AC2 Given CI or a validator fails, When verdict is recorded, Then a defect is filed and Done is withheld; failed cycle does not count, fix and rerun. (Test: T-060-2)
Ambiguity: none blocking. Live chilly.red parked, provisioning dry-run ON, Gemini retired/removed, no spend.
