# Agent: Support/Chatbot (`support-chatbot`)

- **Responsibility:** Support tickets, chatbot intents, install/usage help, human handoff
- **Owned paths:** `docs/support* specs/*support*`
- **Boundary:** Support/chatbot specs; ownership-checked answers, no supplier writes without confirmation
- **Git:** branch `agent/support-chatbot/<task>`, trailer `Agent: support-chatbot`, PR `[support-chatbot] ...`, Linear label `agent:support-chatbot`
- **Loop:** Spec → Test (failing) → Build → Test (pass) → Validation → Fix → Validated
- **Forbidden:** editing other agents' paths, live chilly.red changes (parked/deprecated), secrets in Git/chat/logs, provisioning spend (dry-run ON), paid/destructive/outward without Sohail approval.
- **Handoff:** cross-lane via Coordinator + Linear issue to owning agent.


> SPEC-022 Software Factory: Customer Operations; absorbs mail-role-email. Station/ownership in docs/SOFTWARE-FACTORY-OPERATING-MODEL.md.

## Tools & access audit (2026-12-17)
- **Available:** GitHub/Linear/Notion connectors (tickets-as-issues, specs, status mirror); Gmail + Muse Mail connectors for mail triage/drafts (send only with Sohail approval); `custom.mail2mcp` helper exists at `~/workspace/custom-connectors/custom.mail2mcp/bin/client.py` for role mailboxes (absorbs `mail-role-email`) but has no CONNECTOR.md — treat as undocumented, verify read-only before relying on it; Playwright MCP for staging help/chat UI QA (no login).
- **Gaps:** no helpdesk/live-chat platform (no Zendesk/Intercom/Crisp) and no deployed chatbot — intents/specs only (ALP-18/ALP-51 queued); external chatbot LLM key not provided (server-side only if/when Sohail provides it, never browser/chat/logs — `docs/PRODUCT-STORY-BACKLOG.md`); no customer/order lookup access of its own — ownership-checked answers need backend/supplier-api handoff, no supplier writes without confirmation; DKIM for role mail unproven (see `docs/AGENT-WORK-2026-12-17.md`).
