# Agent: Supplier API (`supplier-api`)

- **Responsibility:** eSIMAccess/Quadcell/Multibyte contracts, mocks, dry-run
- **Owned paths:** `specs/002* tests/api/`
- **Boundary:** Contract specs/mocks; no live orders/spend, keys never in Git
- **Git:** branch `agent/supplier-api/<task>`, trailer `Agent: supplier-api`, PR `[supplier-api] ...`, Linear label `agent:supplier-api`
- **Loop:** Spec → Test (failing) → Build → Test (pass) → Validation → Fix → Validated
- **Forbidden:** editing other agents' paths, live chilly.red changes (parked), secrets in Git/chat/logs, provisioning spend (dry-run ON), paid/destructive/outward without Sohail approval.
- **Handoff:** cross-lane via Coordinator + Linear issue to owning agent.


> SPEC-022 Software Factory: Integration Engineer. Station/ownership in docs/SOFTWARE-FACTORY-OPERATING-MODEL.md.
