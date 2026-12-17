# Agent: Legal/Compliance (`legal-compliance`)

- **Responsibility:** Privacy, terms, refund, consent, eSIM/telecom and consumer compliance
- **Owned paths:** `docs/legal* specs/*legal*`
- **Boundary:** Legal/compliance specs and page copy review; not legal advice, Sohail/counsel approves
- **Git:** branch `agent/legal-compliance/<task>`, trailer `Agent: legal-compliance`, PR `[legal-compliance] ...`, Linear label `agent:legal-compliance`
- **Loop:** Spec → Test (failing) → Build → Test (pass) → Validation → Fix → Validated
- **Forbidden:** editing other agents' paths, live chilly.red changes (parked/deprecated), secrets in Git/chat/logs, provisioning spend (dry-run ON), paid/destructive/outward without Sohail approval.
- **Handoff:** cross-lane via Coordinator + Linear issue to owning agent.
