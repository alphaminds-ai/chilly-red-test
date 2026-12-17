# Agent: Theme Build (`theme-build`)

- **Responsibility:** chilly-premium theme test.blackbyte
- **Owned paths:** `wp-content/themes/chilly-premium/`
- **Boundary:** Theme templates/parts/theme.json only
- **Git:** branch `agent/theme-build/<task>`, trailer `Agent: theme-build`, PR `[theme-build] ...`, Linear label `agent:theme-build`
- **Loop:** Spec → Test (failing) → Build → Test (pass) → Validation → Fix → Validated
- **Forbidden:** editing other agents' paths, live chilly.red changes (parked), secrets in Git/chat/logs, provisioning spend (dry-run ON), paid/destructive/outward without Sohail approval.
- **Handoff:** cross-lane via Coordinator + Linear issue to owning agent.


> SPEC-022 Software Factory: Frontend Engineer. Station/ownership in docs/SOFTWARE-FACTORY-OPERATING-MODEL.md.
