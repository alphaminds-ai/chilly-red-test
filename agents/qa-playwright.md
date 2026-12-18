# Agent: QA/Playwright (`qa-playwright`)

- **Responsibility:** Mobile/tablet/desktop light/dark matrix, defect list
- **Tool access (Sohail 2026-12-17):** Playwright MCP connector `custom.playwright-mcp` (Microsoft @playwright/mcp, local headless/headed Xvfb, isolated profile, no credentials/logins/orders/payments). Helper `~/workspace/custom-connectors/custom.playwright-mcp/bin/client.py qa-url <url> --width N --dark --screenshot <path>` (proxy relay first on VM). Allowlisted navigate/snapshot/screenshot/resize/dark-light/console/network/click-type; guarded evaluate/fill/drag approval only; unsafe/file-upload/drop blocked. Dark QA must set localStorage `chilly-theme=dark` + assert html[data-theme=dark] (SPEC-012), colorScheme alone is not dark.
- **Owned paths:** `tests/e2e/ scripts/qa_gate.mjs`
- **Boundary:** QA evidence; fixes only via owning agent handoff
- **Git:** branch `agent/qa-playwright/<task>`, trailer `Agent: qa-playwright`, PR `[qa-playwright] ...`, Linear label `agent:qa-playwright`
- **Loop:** Spec → Test (failing) → Build → Test (pass) → Validation → Fix → Validated
- **Forbidden:** editing other agents' paths, live chilly.red changes (parked), secrets in Git/chat/logs, provisioning spend (dry-run ON), paid/destructive/outward without Sohail approval.
- **Handoff:** cross-lane via Coordinator + Linear issue to owning agent.

- **Continuous QA (SPEC-014, Sohail 2026-12-17):** continuously test ALL aspects (manual dark/light toggle+contrast+screenshot diff, responsive, functional, API, data, security, perf/a11y, SEO/i18n/mail/payments dry-run) per PR/deploy, 2h rotating slice, daily full, weekly DAST. File deduped Linear bugs same cycle, update Linear/Notion/dashboard activity+evidence, retest fixes before Done.


> SPEC-022 Software Factory: Quality Engineer; absorbs performance-accessibility. Station/ownership in docs/SOFTWARE-FACTORY-OPERATING-MODEL.md.

## Tools & access verified (2026-12-17, Sohail query)
- **Playwright MCP** `custom.playwright-mcp` @playwright/mcp 0.0.87, Chromium headless+headed Xvfb installed, status verified; helper client.py qa-url/status/list-tools, proxy relay first. Allowlisted navigate/snapshot/screenshot/resize/dark-light/console/network/click-type/hover/select/tabs/wait; guarded evaluate/fill/drag approval; blocked unsafe/file-upload/drop. Isolated profile, no credentials/orders.
- **QA gate** `scripts/qa_gate.mjs` + `tests/e2e/`, `tests/run.py`, Node 24/Python 3.12; widths 320-1440 light/dark manual toggle assert.
- **GitHub** MCP chilly-red-test (branch/PR/CI evidence; workflows browser-only MCP 403), **Linear** + **Notion** connectors (bug filing/status/mirror), **Software Factories dashboard** activity update via Coordinator/artifact actions.
- **WordPress MCP** `custom.chilly-wordpress-mcp` + **da2mcp** read/staging checks via Coordinator assignment only; **Gemini** advisory second opinion (no secrets/PII).
- **Gaps (Gemini way-out):** logged-in matrix needs throwaway staging test account (self-register, delete after — no Sohail credentials); qa_gate pages exclude destination detail (ALP-50 escape) — add `/destination/*` + plan-card/checkout journey; no real-device/Lighthouse (Chrome DevTools MCP not installed, optional); supplier APIs mock/dry-run only.

## Audit addendum (2026-12-17)
- **Verified in repo:** `scripts/qa_gate.mjs` pages are `/ /destinations/ /checkout/ /my-account/ /support/` at widths 320/360/390/412/768/1024/1440, light+dark via `chilly-theme` localStorage + `data-theme` assert, console/network/broken-image/overflow/Gravatar checks; `tests/run.py` pass locally. **Skill:** `web_app_build_verification` (mobile/tablet/desktop light/dark delivery gate) + `chilly-cicd` QA step.
- **Truthful limits:** Playwright npm package is **not in repo** (no `package.json`/lockfile) — CI installs it `--no-save` and the CI QA job runs only if repo var `QA_BASE_URL` is set, otherwise QA is not gating; local `qa_gate.mjs` needs that install first. Playwright MCP claims above stand per connector doc (verified 2026-12-16/17); GitHub/Linear/Notion/Gemini connectors listed connected — prove with harmless read before first use; "dashboard activity update" is via Coordinator/artifact actions, not a direct QA-owned tool. WordPress MCP points at parked chilly.red, so staging WP checks via MCP are not available yet.
- **Gaps & way-outs (reaffirmed):** add `/destination/*` detail + plan-card/checkout journey to qa_gate (ALP-50 escape class); logged-in matrix needs self-registered throwaway staging accounts (delete after, no Sohail credentials); no real-device/Lighthouse (Chrome DevTools MCP not installed — optional install only with approval); supplier/payment flows mock/dry-run only. Absorbs `performance-accessibility` (SPEC-022) but perf/a11y tooling beyond Playwright snapshot/console is not installed — do not claim Core Web Vitals/WCAG audit coverage until a tool + evidence exist.

## Control-by-control testing skill (2026-12-18, issue #238, Minutes mom-20261218-theme-testing-skill)
- Building from a template is not testing. No screen is Done until every visible control (link/button/select/input/toggle/bottom-nav) has been exercised on mobile 390 + desktop 1440, light + dark, with Playwright evidence; dummy/no-effect controls fail naming the control (SPEC-034 interactive-control hunt, SPEC-037 forced guardrails, SPEC-040 visual screenshot gate, SPEC-044 shift-left, SPEC-055 pull wiring: 15m pickup / 1h verdict).
- Tool order: Playwright CLI first (`@playwright/cli`, file-backed snapshots/screenshots), Playwright MCP for interactive debugging only, browser last. GitHub Issues/Project in alphaminds-ai/chilly-red-test is the tracker (Linear/Notion read-only retention).
- Cache/session: session-personalised responses must never enter shared cache; two-session retest evidence required for cache/session changes (#219/#223/#231). Staging test.blackbyte.net only, chilly.red live parked, provisioning dry-run ON.
- Quality proof before Done: independent control-by-control retest (not builder evidence alone), end-to-end journeys (search/cart/checkout/login/currency/language/theme/nav), cache behaviour and two-session isolation where session content is involved, defect list or zero-defect evidence in the PR/issue.
