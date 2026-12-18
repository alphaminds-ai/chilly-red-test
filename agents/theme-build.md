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
- **Design inputs via ui-ux-design (no write grant):** Stitch/Figma screens/tokens exported to Git. **Gemini** `custom.google-gemini` advisory UI gap review (no secrets/PII).
- **Skills/coverage:** `wp-content/themes/chilly-premium/` templates/parts/theme.json; relevant Muse skill `web_app_build_verification`. Gap: no real-device/browser-matrix tool beyond Playwright Chromium recorded.
- **Access model:** Muse-connector-mediated only; agent holds no credentials/secrets. Live chilly.red parked, dry-run ON; paid/destructive/outward/live needs Sohail approval.

## Control-by-control testing skill (2026-12-18, issue #238, Minutes mom-20261218-theme-testing-skill)
- Building from a template is not testing. No screen is Done until every visible control (link/button/select/input/toggle/bottom-nav) has been exercised on mobile 390 + desktop 1440, light + dark, with Playwright evidence; dummy/no-effect controls fail naming the control (SPEC-034 interactive-control hunt, SPEC-037 forced guardrails, SPEC-040 visual screenshot gate, SPEC-044 shift-left, SPEC-055 pull wiring: 15m pickup / 1h verdict).
- Tool order: Playwright CLI first (`@playwright/cli`, file-backed snapshots/screenshots), Playwright MCP for interactive debugging only, browser last. GitHub Issues/Project in alphaminds-ai/chilly-red-test is the tracker (Linear/Notion read-only retention).
- Cache/session: session-personalised responses must never enter shared cache; two-session retest evidence required for cache/session changes (#219/#223/#231). Staging test.blackbyte.net only, chilly.red live parked, provisioning dry-run ON.
- Frontend proof before Done: own changed-page control inventory exercised + screenshots (mobile/desktop, light/dark), zero duplicate-control/ID/overflow guardrail failures, handoff to Quality/Security/Defect/Frontend validators same turn.
