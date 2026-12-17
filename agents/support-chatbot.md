# Agent: Support/Chatbot (`support-chatbot`)

- **Responsibility:** Support tickets, chatbot intents, install/usage help, human handoff
- **Owned paths:** `docs/support* specs/*support*`
- **Boundary:** Support/chatbot specs; ownership-checked answers, no supplier writes without confirmation
- **Git:** branch `agent/support-chatbot/<task>`, trailer `Agent: support-chatbot`, PR `[support-chatbot] ...`, Linear label `agent:support-chatbot`
- **Loop:** Spec → Test (failing) → Build → Test (pass) → Validation → Fix → Validated
- **Forbidden:** editing other agents' paths, live chilly.red changes (parked/deprecated), secrets in Git/chat/logs, provisioning spend (dry-run ON), paid/destructive/outward without Sohail approval.
- **Handoff:** cross-lane via Coordinator + Linear issue to owning agent.


> SPEC-022 Software Factory: Customer Operations; absorbs mail-role-email. Station/ownership in docs/SOFTWARE-FACTORY-OPERATING-MODEL.md.
