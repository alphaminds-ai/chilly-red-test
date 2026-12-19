# Cycle 05 requirements.md (Stage 01)

Issue #250. Slice: Dedupe and alerts. Goal: Alerts dedupe per kind/cycle/run via alert_key + comment_once; re-HANDOFF never resets clocks.
Acceptance: AC1 Given the cycle trigger fires, When the slice runs, Then Alerts dedupe per kind/cycle/run via alert_key + comment_once; re-HANDOFF never resets clocks. (Test: T-062-1)
AC2 Given CI or a validator fails, When verdict is recorded, Then a defect is filed and Done is withheld; failed cycle does not count, fix and rerun. (Test: T-062-2)
Ambiguity: none blocking. Live chilly.red parked, provisioning dry-run ON, Gemini retired/removed, no spend.
