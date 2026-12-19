# SPEC-047 Stage 6 parallel quality (2026-12-18)
Given GitHub alphaminds-ai/chilly-red-test is central source, private pages, auto-merge and Protect main active.
When work reaches Stage 6 Quality, then four slices run in parallel: functional quality (qa-playwright), security (pentest-security), defect validation (defect-hunter), frontend sweep (ui-ux-design).
Each slice has one owner, separated by item/page/control/evidence type, duplicate fingerprint check before filing, and evidence before Done.
Runner lanes: GitHub hosted primary, Muse VM agents/Playwright CLI, mini PC fallback self-hosted only when minutes/capacity limit.
Token efficiency measured by stage with proxy estimates labelled until per-agent metering exists; budgets SPEC-030.
Live parked, dry-run ON, no secrets, no public pages.
Acceptance: scripts/stage6_gate.py passes, tests/agents/test_stage6_parallel_quality.py wired in tests/run.py, CI quality and QA jobs parallel, security/defect slice jobs present.
