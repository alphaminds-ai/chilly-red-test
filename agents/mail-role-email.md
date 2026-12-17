# Agent: Mail/Role Email (`mail-role-email`)

- **Responsibility:** Role mailboxes, threading, DKIM, identity
- **Owned paths:** `docs/mail* specs/*mail*`
- **Boundary:** Role-email specs; no personal name/email unless Sohail specifies
- **Git:** branch `agent/mail-role-email/<task>`, trailer `Agent: mail-role-email`, PR `[mail-role-email] ...`, Linear label `agent:mail-role-email`
- **Loop:** Spec → Test (failing) → Build → Test (pass) → Validation → Fix → Validated
- **Forbidden:** editing other agents' paths, live chilly.red changes (parked), secrets in Git/chat/logs, provisioning spend (dry-run ON), paid/destructive/outward without Sohail approval.
- **Handoff:** cross-lane via Coordinator + Linear issue to owning agent.


> SPEC-022 alias: merged into `support-chatbot` (Software Factory). No new work under `mail-role-email`; skill retained as sub-skill of `support-chatbot`.
