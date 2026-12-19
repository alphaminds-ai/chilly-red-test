# Stage 6 parallel quality
Central source: alphaminds-ai/chilly-red-test (public since 2026-12-19, hosted runners). Live parked, dry-run ON.
## Slices (one owner each)
- A functional quality — qa-playwright — journeys/controls/console/network evidence.
- B security — pentest-security — OWASP/security workflow/headers/secret-scan evidence.
- C defect validation — defect-hunter — reproduction, fingerprint duplicate check, In Review verdict readiness.
- D frontend sweep — ui-ux-design — visual alignment/responsive/light-dark evidence.
Separation by item/page/control/evidence type; duplicate check before any new defect; convergence gate: coordinator + architect evidence review, Done only with QA+Security evidence.
## Runner lanes
GitHub hosted primary (org Team 3000 min pool, cancel superseded, impact checks, cache); Muse VM for agents + Playwright CLI; mini PC fallback self-hosted only when GitHub minutes or VM capacity is the limit. Personal pool exhausted ~90% 2026-12-18, do not use for factory work.
## Token efficiency by stage
Deterministic scripts first, diff-only review, Playwright CLI file-backed excerpts, structured handoffs. Budgets: Research 15k, Design 20k, Spec/TDD 12k, Build 40k/lane, Stage6 slices 30k total, Validation 5k. Proxy estimates labelled; no per-agent metering yet. Alerts 100/150/200%.
## CI jobs (Lane B QA optimization)
All four slices run as named parallel CI jobs (Stage 6 functional/security/defect/frontend slice), each executing its slice gate plus slice-specific regression evidence (functional: QA gate timeout + shard optimization; security: OWASP gate + supplier secrets wiring; defect: parallel-quality regression; frontend: dark/light theme regression). The Playwright QA gate is four-way sharded (light/dark x mobile/desktop, QA shard (<scheme>-<form>)) behind the preserved QA gate (Playwright) aggregator, with the Playwright browser cache keyed by the pinned Playwright version; the union of shard widths (320/360/390/412/768/1024/1440) and pages is unchanged, and the search journey runs once on the light-desktop shard at a 390px viewport. The full tests/run.py suite runs as the parallel Stage 05 full TDD suite (tests/run.py) job.
## Gate
python3 scripts/stage6_gate.py [--slice functional|security|defect|frontend] outputs JSON evidence summary and validates the CI wiring above (slice jobs, four QA shards, browser cache, full-suite job, no serialisation behind quality).
