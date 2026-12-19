# Cycle 08 requirements.md (Stage 01)

Issue #250. Slice: Staging smoke. Goal: Stage 06 deploy smoke + Stage 07 synthetic home/search/cart/checkout/account on staging only.
Acceptance: AC1 Given the cycle trigger fires, When the slice runs, Then Stage 06 deploy smoke + Stage 07 synthetic home/search/cart/checkout/account on staging only. (Test: T-065-1)
AC2 Given CI or a validator fails, When verdict is recorded, Then a defect is filed and Done is withheld; failed cycle does not count, fix and rerun. (Test: T-065-2)
Ambiguity: none blocking. Live chilly.red parked, provisioning dry-run ON, Gemini retired/removed, no spend.
