# SPEC-012: Dark/light uniform + Playwright MCP access (QA + UI/UX)
Status: Validated staging 2026-12-17 QA gate PASS light+dark 320-1440, commits 76cab3b a4a8656 665b006
Owners: qa-playwright (evidence/gate), ui-ux-design (tokens), theme-build/plugin-build (fixes via handoff)
Tool access: qa-playwright + ui-ux-design own Playwright MCP connector `custom.playwright-mcp` (Microsoft @playwright/mcp, local headless/headed Xvfb, isolated profile, no credentials/logins/orders). Helper `~/workspace/custom-connectors/custom.playwright-mcp/bin/client.py qa-url <url> --width N --dark --screenshot <path>`; proxy relay first on this VM. Guarded evaluate/fill/drag need approval; unsafe/file-upload/drop blocked.

AC1 Given OS dark + no stored pref, When staging loads, Then default light everywhere (theme + .cpui plugin), no mixed dark fragments. (T-THEME-1)
AC2 Given toggle dark (localStorage chilly-theme=dark), When any key page loads mobile/desktop, Then html[data-theme=dark], dark bg/surface/ink tokens theme+plugin, logo dark variant, toggle aria-pressed=true. (T-THEME-2 qa_gate)
AC3 Given toggle light on OS dark, Then light tokens everywhere incl. plugin links. (T-THEME-1)
AC4 Given QA gate dark run, Then it sets stored pref before paint (not colorScheme alone) and asserts data-theme + body bg, else FAIL. (T-THEME-3)
AC5 Charters/registry/skill/dashboard record Playwright MCP access for qa-playwright + ui-ux-design. (T-THEME-4 agent registry test)
