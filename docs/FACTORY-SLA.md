# Factory SLA (SPEC-054, 2026-12-18)
Decision: Architect+Product REBUILD cache/session layer only; keep catalog/supplier/checkout/plugin foundations; #219/#223 containment only; non-critical theme patching paused.
Historical: Gemini reviewed tight SLA (retired SPEC-060); adapted: dashboard freshness stays 10m (not 30m), P1 means priority-one defect.
## Tight SLA all agents
- Finder escalate tripwire/P1: 30m. Coordinator acknowledge/freeze/owner/validators: 30m.
- Product impact/scope: 2h. Architect root-cause/cost: 4h. Joint keep/fix/rebuild: 8h same cycle.
- Ready queue: 4h (was 24h). Design: 1h. Build slice/branch: 4h max, heartbeat 30m.
- Review pickup: 15m. QA/Security/Defect verdict: 1h each parallel.
- P1 containment: 4h. Sibling scan: 24h. Layer rebuild: 3d or re-trip/escalate Sohail.
- Internal blocked: escalate 30m, Coordinator + Architect way-out 1h (SPEC-060). Idle >60s watchdog spawn/park.
- Dashboard refresh: 10m, stale >10m defect. Status: 30m. Tracker: 30m.
- Every assigned agent update: 30m; silence=breach. Breach: immediate coordinator chase/reassign/park, record Minutes/GitHub.
- Done: red-green wired test + Playwright mobile/desktop light/dark + QA/Security/Architect where applicable; no SLA shortcut.
