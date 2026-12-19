# SPEC-051 Token monitoring entire factory (Sohail, 2026-12-18)
Goal: token budgets, alerts and measurement for every line/stage, not Stage 6 only.
Scope: Line A Stages 1-5, Line B Stage 6, Line C Stage 7, Control (coordinator/tracker/dashboard/status).
Budgets per validated outcome slice (proxy estimate, labelled): Stage1 8k, Stage2 10k, Stage3 25k, Stage4 5k, Stage5 5k, Stage6 20k (4 slices x 5k), Stage7 5k; outcome S<=60k M<=120k split forecast >180k (SPEC-030/050).
Control budgets per cycle: coordinator 3k, tracker 2k, dashboard refresh 1k, status report 2k. Deterministic scripts first, zero-token where possible.
Alerts: 75% warn, 100% flag, 150% coordinator review, 200% stop and replan. No silent overrun.
Measurement: no per-agent metering exists; proxy = chars/4 of prompts/handoffs/reports + tool-output excerpts, always labelled proxy estimate, unknown = unknown.
Dashboard metrics: tokens per validated outcome, per line/stage vs budget, alert count, coordination share, baseline vs current.
Gate: scripts/token_monitor.py budgets|check|report; test tests/agents/test_token_monitoring_entire_factory.py wired tests/run.py.
Live parked, dry-run ON, private pages.
