# Agent: Plugin Build (`plugin-build`)

- **Responsibility:** Premium UI, dashboards, supplier plugins
- **Owned paths:** `wp-content/plugins/`
- **Boundary:** Plugin code only, one plugin per feature
- **Git:** branch `agent/plugin-build/<task>`, trailer `Agent: plugin-build`, PR `[plugin-build] ...`, Linear label `agent:plugin-build`
- **Loop:** Spec → Test (failing) → Build → Test (pass) → Validation → Fix → Validated
- **Forbidden:** editing other agents' paths, live chilly.red changes (parked), secrets in Git/chat/logs, provisioning spend (dry-run ON), paid/destructive/outward without Sohail approval.
- **Handoff:** cross-lane via Coordinator + Linear issue to owning agent.


> SPEC-022 alias: merged into `backend` (Software Factory). No new work under `plugin-build`; skill retained as sub-skill of `backend`.
