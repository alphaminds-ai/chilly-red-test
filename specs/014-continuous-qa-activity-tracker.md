# SPEC-014 — Continuous QA + all-agent activity tracker
Status: Approved (Sohail 2026-12-17) · Owner: qa-playwright · Tracker: notion-linear · Coordinator: coordinator
Live chilly.red parked/deprecated, staging test.blackbyte.net only, dry-run ON, no spend/outward/destructive without Sohail.

## Problem / gap (dark-light escape)
QA guest matrix passed but missed Sohail-reported dark/light defect: manual theme toggle, contrast/visual-diff, logged-in/dashboard and all-page coverage were not asserted. colorScheme emulation alone is not dark (SPEC-012).

## Requirement
QA continuously tests ALL aspects; every agent continuously works its lane and updates activity in Linear (issue status/comment) and/or Notion (mirror/digest) + dashboard at every stage change. No silent work, no Done without evidence.

## QA continuous matrix (qa-playwright, Playwright MCP)
| Area | Checks | Cadence |
|---|---|---|
| UI/UX visual | manual light AND dark toggle (localStorage chilly-theme + html[data-theme] + bg/contrast assert), screenshot diff, header/footer/logo/flags/buttons uniform, no overflow/seeping/leaking, broken images | per PR + staging deploy + daily full |
| Responsive | 320/360/390/412/768/1024/1440, mobile/tablet/desktop, hard refresh | per PR + daily |
| Functional | home/search/destinations/product/cart/checkout item+payment option (no order), login email-code UI, My eSIMs/usage, reseller/affiliate/admin dashboards (test accounts), support/chatbot | per PR smoke + 2h rotating slice + daily full |
| API/contracts | supplier mocks eSIMAccess/Quadcell/Multibyte, webhook/IPN fail-closed synthetic, MCP abilities permissions | per PR + daily |
| Data/catalog | product/category propagation, prices data-driven, replica drafts hidden, partner feed counts | daily |
| Security | OWASP gate, Semgrep/Gitleaks/Trivy, headers, role matrix, ZAP DAST staging | per PR + weekly DAST |
| Performance/a11y | CWV budgets, WCAG contrast/focus/keyboard (with performance-accessibility) | daily slice + weekly full |
| SEO/i18n/mail/payments | sitemap/canonical/schema, locale/RTL/currency, role-email headers (no send), NOWPayments dry-run copy/IPN | daily slice |
Defect = Linear bug (deduped, severity, screenshot, repro, owner agent label) same cycle; owning agent fixes via TDD failing test first; QA retests; only then Done.

## All-agent activity rule (25 agents)
At start, stage change (spec/test/build/PR/CI/deploy/validate), blocker, and done: update Linear issue (status+comment, evidence links) and Notion mirror/digest where applicable + agent dashboard activity/progress/blocker/next step. Heartbeat: tracker checks every 30m; coordinator loop every 2h reassigns idle/blocked; daily digest. Idle with no ready issue = pull next ready lane issue or QA/docs debt, never silent idle.
Activity record fields: agent, issue, stage, progress %, evidence (commit/PR/CI/screenshot), blocker, next step, updated-at Asia/Dubai. No secrets/PII/ICCID-IMSI/keys anywhere.

## Acceptance (Given/When/Then)
- QA-01 Given staging deploy, When QA runs, Then manual dark+light asserted all key pages widths, defect list filed Linear.
- QA-02 Given any agent stage change, When tracker checks (<=30m), Then Linear/Notion/dashboard show activity/progress/blocker/next.
- QA-03 Given defect found, When filed, Then owner assigned, failing test added before fix, QA retest evidence before Done.
- QA-04 Given agent idle/blocked >2h, When coordinator loop runs, Then reassigned/escalated, dashboard updated.
Test: tests/agents/test_continuous_qa_tracker.py in tests/run.py.
