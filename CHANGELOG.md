# Changelog

## Unreleased
- SPEC-027 Quality/Security parallel gate (coordinator): parallel QA+Security+defect-hunter slices per In Review story, WIP cap 3, security.yml on PRs (ZAP schedule/manual), CI QA parallel + tests/run.py gate + QA_BASE_URL staging default, qa_gate plan-card click/select/checkout journey. Live parked, dry-run ON.
- 100 eSIM stories: Sohail approved High 46 only 2026-12-17 (ALP-42; 11 grouped epics ALP-43, ALP-44, ALP-45, ALP-46, ALP-47, ALP-48, ALP-49, ALP-51, ALP-52, ALP-53, ALP-54, Factory-22 owners, project Wave 1-2); Want 34 + Wishlist 20 deferred. Backlog/SPEC-004/decision-log updated. Live parked, dry-run ON, no spend.
- SPEC-023 OWASP capability added to Security Engineer (pentest-security): coverage matrix Top10/ASVS/WSTG/API/CI-CD, production authorization gates, PentAGI/Strix lab-only on approval (docs/OWASP-CAPABILITY-PLAN.md). Live parked passive only, dry-run ON.
- SPEC-022 Software Factory reconsolidation: 29->22 active agents, 8 stations, factory display names, 13 aliases (docs/SOFTWARE-FACTORY-OPERATING-MODEL.md). Live parked, dry-run ON.
- SPEC-021 backend agent added (29 active): server-side logic/APIs/webhooks/jobs/idempotency controls (docs/BACKEND-OPERATING-MODEL.md). Live parked, dry-run ON.
- SPEC-020 database-admin agent added (28 active): schema/migrations/indexes/query performance/integrity/backup-restore verification/retention/DB access review (docs/DATABASE-ADMIN-OPERATING-MODEL.md). Live parked, dry-run ON.
- SPEC-019 scrum-master + sdlc-management agents added (27 active): sprint flow/ceremonies/impediments + SDLC gates G0-G8/traceability/change control (docs/SCRUM-SDLC-OPERATING-MODEL.md). Live parked, dry-run ON.
- SPEC-018 architect agent added (25 active): integration/plumbing/wiring owner, architecture gate+sign-off, Batch1 story implement/test/integration responsibility matrix (docs/ARCHITECTURE-INTEGRATION.md). Live parked, dry-run ON.
- SPEC-017 batch1 Sohail decision 2026-12-17: approve 01 offline install (US-C12, plugin-build+pentest), approve 02 scheduled activation research-only (US-C13, supplier-api+product), defer 03/04/05, reject 06; Linear ALP-33/ALP-34, ALP-32 updated.
- SPEC-017 product+gemini continuous story loop: daily ideas, backlog batch 2026-12-17 (6 ideas awaiting Sohail), Notion/dashboard activity, Linear only post-approval.
- SPEC-016 agent streamline: 26->24 active (merged user-stories/browser-github/release-manager/finance-billing; added catalog-data, wordpress-platform), specialist ownership + GitHub/Linear/Notion update cadence + proactive severity pickup.
- SPEC-014 continuous QA + all-agent activity tracker: QA all-aspects matrix (manual dark/light gap fix), all 25 agents update Linear/Notion/dashboard, tracker 30m/coordinator 2h (test only, live parked, dry-run ON).
- SPEC-012 dark/light fix (qa-playwright/ui-ux-design, Playwright MCP access recorded charters+registry): plugin CSS no longer follows OS prefers-color-scheme (mixed fragments), dark tokens aligned navy, theme/plugin sync legacy data-chilly-theme attr (staging body stayed light in dark), QA gate sets chilly-theme pref + asserts data-theme/dark bg. Staging only, live parked, dry-run ON.
- ALP-5/ALP-6 SPEC-009 guards (plugin-build/theme-build/ui-ux-design): checkout empty-AJAX never wipes server summary (incl. wiped-box snapshot regression), My eSIMs/reseller/affiliate soft-404 root-endpoint guard, search query preserved to /destinations/?cpui_q=, duplicate-login + cart-header + flag-404 guards; chilly-premium-ui 1.1.4. Staging only, live parked, dry-run ON.
- Semgrep SAST triage (cicd-devsecops/pentest): 4 echoed-request findings in shortcodes.php confirmed WordPress-escaping false positives, targeted justified nosemgrep per line (comment-only), SEC-02 compensating control + SEC-09 test, docs/SEMGREP-TRIAGE-2026-12-17.md; browser to sync security.yml removing the blanket --exclude-rule and restoring p/owasp-top-ten+p/secrets (MCP 403 workflows). Local Semgrep 0 findings full config; Actions green pending browser verification. Staging only, live parked, dry-run ON.
- Sohail approved Gemini all 4 (2026-12-17): Wave 1-2 roadmap (SPEC-009), checkout/usage story delta in SPEC-004 incl. alerts/top-up P0 promotion, Linear write, standard incident rules (docs/incident-standard-rules.md); decision log docs/DECISION-LOG.md. Live parked, dry-run ON, no paid order approved.
- UI/UX agent granted Google Stitch connector access (custom.google-stitch): charter+registry updated, verified list_projects OK 0 projects 2026-12-17; create/delete project remain blocked in helper pending explicit Sohail authorization (test only, live parked).
- Added Gemini as permanent agent 25 (advisory second-opinion review): charter agents/gemini.md, registry, CODEOWNERS, validator 25 agents (test only, live parked, dry-run ON).
- Added 9 permanent agents (24 total): product, analytics, support-chatbot, legal-compliance, finance-billing, release-manager, performance-accessibility, localization, incident-oncall — charters, registry, CODEOWNERS, validator (test only, live parked).
- Permanent agent registry SPEC-007: 15 agents, charters agents/, CODEOWNERS per-agent mapping, Git branch/trailer tracking, validator (test only, live parked).
- DevSecOps handover: SHA-pinned actions, Trivy tag fix, QA gate retry/favicon/checkout-redirect fixes, deploy paths+smoke redirect/retry, rollback+release workflows, runbook/release/secret-rotation docs, SPEC-006 (test only, live parked).
- User stories SPEC-004 (customer/reseller/affiliate/admin/supplier-ops, P0/P1, GWT→test IDs) + validator in tests/run.py (test repo only, live parked).
- Initial GitHub CI/CD structure, premium theme/UI source, FTP deploy workflow.

- OWASP DevSecOps checklist/spec/security gate/SBOM/provenance/DAST staging (test repo only, live parked).
- Notion+Linear pipeline (SPEC-005): Git specs/stories source of truth, Notion mirror, Linear issues/status sync, no secrets (test repo only, live parked).

- 2026-12-17 Autonomous DevSecOps GitHub loop SPEC-013, archived optional GitLab config, PR/bug templates, agent_loop validator.
