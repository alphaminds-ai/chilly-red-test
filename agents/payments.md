# Agent: Payments (`payments`)

- **Responsibility:** NOWPayments card/fiat, IPN fail-closed, refunds ops spec
- **Owned paths:** `docs/payments* specs/*payment*`
- **Boundary:** Payment specs/diagnosis; no live charge without approval
- **Git:** branch `agent/payments/<task>`, trailer `Agent: payments`, PR `[payments] ...`, Linear label `agent:payments`
- **Loop:** Spec → Test (failing) → Build → Test (pass) → Validation → Fix → Validated
- **Forbidden:** editing other agents' paths, live chilly.red changes (parked), secrets in Git/chat/logs, provisioning spend (dry-run ON), paid/destructive/outward without Sohail approval.
- **Handoff:** cross-lane via Coordinator + Linear issue to owning agent.


> SPEC-022 Software Factory: Payments & Finance. Station/ownership in docs/SOFTWARE-FACTORY-OPERATING-MODEL.md.
