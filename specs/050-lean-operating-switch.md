# SPEC-050 Lean operating switch (Sohail, 2026-12-18)
Goal: more product per token/runner minute; less coordination, idle theatre, duplicate reporting.
Keep only defect-preventing controls: small slices, failing test first, automated code/security/visual/functional gates, independent Stage 6 validation, queue caps/backpressure (SPEC-049), evidence before Done.
Cut: duplicate status/tracker/dashboard reports, spec-per-governance-change, heartbeat theatre, ceremonies. One report per cycle, diff-only, handoff <=12 lines.
Deterministic scripts first; impact checks; cache; cancel superseded runs; full suite at merge/nightly only.
Budget per validated outcome: S<=60k M<=120k tokens (proxy, labelled estimate), alert 100%, stop-replan 200%.
Measure: DORA lead time/deploy freq/change-fail/recovery, escaped defects, queue age, cost per validated story. Unknown = unknown.
Acceptance: lean_gate.py passes; schedules slimmed; dashboard shows lean metrics once. Live parked, dry-run ON, private pages.
