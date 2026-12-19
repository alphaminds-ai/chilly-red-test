# Lean operating switch (SPEC-050)
## Keep
Small slice, red->green wired test, CI code+security+visual+functional gates, Stage 6 parallel independent validation, queue caps/backpressure, evidence before Done, auto-merge green only.
## Cut / reduce
Duplicate reporting (one cycle report), dashboard churn (refresh on change, 10m max), excessive specs (only product/security behaviour), idle theatre (spawn only on ready work), governance meetings (async issue comments), full-suite reruns (impact checks + cache + cancel superseded).
## Runner/token efficiency
Deterministic scripts first, diff-only review, excerpt output, Playwright CLI file-backed snapshots, impact test selection, cache dependencies, concurrency cancel-in-progress, heavy hunts nightly.
## Measurement
DORA + lead time + escaped defects + queue age + tokens/runner-minutes per validated outcome (proxy labelled estimate until metering exists).
Live parked, dry-run ON, private pages only.
