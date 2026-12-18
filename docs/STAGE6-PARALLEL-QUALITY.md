# Stage 6 parallel quality
Central source: private alphaminds-ai/chilly-red-test. Live parked, dry-run ON.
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
## Gate
python3 scripts/stage6_gate.py [--slice functional|security|defect|frontend] outputs JSON evidence summary.
