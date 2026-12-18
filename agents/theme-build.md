# Agent: Theme Build (`theme-build`)

- **Responsibility:** chilly-premium theme test.blackbyte
- **Owned paths:** `wp-content/themes/chilly-premium/`
- **Boundary:** Theme templates/parts/theme.json only
- **Git:** branch `agent/theme-build/<task>`, trailer `Agent: theme-build`, PR `[theme-build] ...`, Linear label `agent:theme-build`
- **Loop:** Spec → Test (failing) → Build → Test (pass) → Validation → Fix → Validated
- **Forbidden:** editing other agents' paths, live chilly.red changes (parked), secrets in Git/chat/logs, provisioning spend (dry-run ON), paid/destructive/outward without Sohail approval.
- **Handoff:** cross-lane via Coordinator + Linear issue to owning agent.


> SPEC-022 Software Factory: Frontend Engineer. Station/ownership in docs/SOFTWARE-FACTORY-OPERATING-MODEL.md.

## Tools & access verified (2026-12-17 audit)
- **GitHub** MCP `chilly-red-test` (theme branch/PR/CI evidence; workflows browser-only, MCP 403), **Linear** + **Notion** connectors, **Software Factories dashboard** activity via Coordinator/artifact actions.
- **Playwright MCP** `custom.playwright-mcp` for own-theme visual QA (mobile/tablet/desktop, light/dark, SPEC-012 dark assert; isolated profile, no credentials/orders) — release gate remains qa-playwright.
- **WordPress MCP** `custom.chilly-wordpress-mcp` + **da2mcp** `custom.da2mcp`: read/staging checks via Coordinator assignment only; deploy/hosting via cicd-devsecops/wordpress-platform, never live.
- **Design inputs via ui-ux-design (no write grant):** Stitch/Figma screens/tokens exported to Git. **UI gap review** Frontend + Quality/Defect Hunter (SPEC-060; Gemini retired/removed).
- **Skills/coverage:** `wp-content/themes/chilly-premium/` templates/parts/theme.json; relevant Muse skill `web_app_build_verification`. Gap: no real-device/browser-matrix tool beyond Playwright Chromium recorded.
- **Access model:** Muse-connector-mediated only; agent holds no credentials/secrets. Live chilly.red parked, dry-run ON; paid/destructive/outward/live needs Sohail approval.
