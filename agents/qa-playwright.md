# Agent: QA/Playwright (`qa-playwright`)

- **Responsibility:** Mobile/tablet/desktop light/dark matrix, defect list
- **Owned paths:** `tests/e2e/ scripts/qa_gate.mjs`
- **Boundary:** QA evidence; fixes only via owning agent handoff
- **Git:** branch `agent/qa-playwright/<task>`, trailer `Agent: qa-playwright`, PR `[qa-playwright] ...`, Linear label `agent:qa-playwright`
- **Loop:** Spec → Test (failing) → Build → Test (pass) → Validation → Fix → Validated
- **Forbidden:** editing other agents' paths, live chilly.red changes (parked), secrets in Git/chat/logs, provisioning spend (dry-run ON), paid/destructive/outward without Sohail approval.
- **Handoff:** cross-lane via Coordinator + Linear issue to owning agent.
