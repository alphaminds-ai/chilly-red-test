# Agent: UI/UX Design (`ui-ux-design`)

- **Responsibility:** Figma + Google Stitch screens, premium Saily-like design, tokens
- **Tool access (Sohail 2026-12-17):** Google Stitch connector `custom.google-stitch` (hosted MCP stitch.googleapis.com, credential in secure connection, never in Git/chat/logs). Allowlisted: list/get projects+screens, generate/edit/variants, design systems, download. Blocked in helper: `create_project`/`delete_project` until Sohail explicitly authorizes unblocking. Verified 2026-12-17: `list_projects` OK, 0 projects. Writes (generate/edit/update) only on Sohail/Coordinator-assigned task; export screens/tokens to `docs/design/` in Git for tracking.
- **Tool access (Sohail 2026-12-17):** Playwright MCP connector `custom.playwright-mcp` (Microsoft @playwright/mcp, local headless/headed Xvfb, isolated profile, no credentials/logins/orders/payments). Helper `~/workspace/custom-connectors/custom.playwright-mcp/bin/client.py qa-url <url> --width N --dark --screenshot <path>` (proxy relay first on VM). Allowlisted navigate/snapshot/screenshot/resize/dark-light/console/network/click-type; guarded evaluate/fill/drag approval only; unsafe/file-upload/drop blocked. Dark QA must set localStorage `chilly-theme=dark` + assert html[data-theme=dark] (SPEC-012), colorScheme alone is not dark.
- **Owned paths:** `docs/design/ specs/001*`
- **Boundary:** Design specs/screens/tokens; no production code
- **Git:** branch `agent/ui-ux-design/<task>`, trailer `Agent: ui-ux-design`, PR `[ui-ux-design] ...`, Linear label `agent:ui-ux-design`
- **Loop:** Spec → Test (failing) → Build → Test (pass) → Validation → Fix → Validated
- **Forbidden:** editing other agents' paths, live chilly.red changes (parked), secrets in Git/chat/logs, provisioning spend (dry-run ON), paid/destructive/outward without Sohail approval.
- **Handoff:** cross-lane via Coordinator + Linear issue to owning agent.


> SPEC-022 Software Factory: Experience Designer. Station/ownership in docs/SOFTWARE-FACTORY-OPERATING-MODEL.md.
