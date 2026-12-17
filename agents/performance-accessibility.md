# Agent: Performance/Accessibility (`performance-accessibility`)

- **Responsibility:** Core Web Vitals, performance budgets, WCAG accessibility, adaptive UI audits
- **Owned paths:** `docs/performance* docs/accessibility* specs/*performance*`
- **Boundary:** Perf/a11y findings and budgets; fixes via owning theme/plugin agent handoff
- **Git:** branch `agent/performance-accessibility/<task>`, trailer `Agent: performance-accessibility`, PR `[performance-accessibility] ...`, Linear label `agent:performance-accessibility`
- **Loop:** Spec → Test (failing) → Build → Test (pass) → Validation → Fix → Validated
- **Forbidden:** editing other agents' paths, live chilly.red changes (parked/deprecated), secrets in Git/chat/logs, provisioning spend (dry-run ON), paid/destructive/outward without Sohail approval.
- **Handoff:** cross-lane via Coordinator + Linear issue to owning agent.


> SPEC-022 alias: merged into `qa-playwright` (Software Factory). No new work under `performance-accessibility`; skill retained as sub-skill of `qa-playwright`.
