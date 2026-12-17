# Agent: Finance/Billing (`finance-billing`)

- **Responsibility:** Pricing/margin, reconciliation, invoices, tax, supplier balance runway
- **Owned paths:** `docs/finance* specs/*finance*`
- **Boundary:** Finance specs/reports; no live charges/refunds/payouts without Sohail approval
- **Git:** branch `agent/finance-billing/<task>`, trailer `Agent: finance-billing`, PR `[finance-billing] ...`, Linear label `agent:finance-billing`
- **Loop:** Spec → Test (failing) → Build → Test (pass) → Validation → Fix → Validated
- **Forbidden:** editing other agents' paths, live chilly.red changes (parked/deprecated), secrets in Git/chat/logs, provisioning spend (dry-run ON), paid/destructive/outward without Sohail approval.
- **Handoff:** cross-lane via Coordinator + Linear issue to owning agent.

> **Merged 2026-12-17 SPEC-016:** deprecated alias -> `payments`. No new work assigned to `finance-billing`; history retained.
