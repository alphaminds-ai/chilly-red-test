# Changelog

## Unreleased
- ALP-9/10 (supplier-api+analytics+product): SPEC-010 supplier rate/mapping intake + blank template/tests (Multibyte sheet + Quadcell codes/prices pending, replicas draft/hidden, no invented/published prices, no orders) and SPEC-011 analytics config/consent/event taxonomy + disabled blank-ID template/tests (awaiting Sohail GA4/GTM/Pixel/Search Console IDs). Staging only, live parked, dry-run ON.
- Semgrep SAST triage (cicd-devsecops/pentest): 4 echoed-request findings in shortcodes.php confirmed WordPress-escaping false positives, targeted justified nosemgrep per line (comment-only), SEC-02 compensating control + SEC-09 test, docs/SEMGREP-TRIAGE-2026-12-17.md; browser to sync security.yml removing the blanket --exclude-rule and restoring p/owasp-top-ten+p/secrets (MCP 403 workflows). Local Semgrep 0 findings full config; Actions green pending browser verification. Staging only, live parked, dry-run ON.
- Sohail approved Gemini all 4 (2026-12-17): Wave 1-2 roadmap (SPEC-008), checkout/usage story delta in SPEC-004 incl. alerts/top-up P0 promotion, Linear write, standard incident rules (docs/incident-standard-rules.md); decision log docs/DECISION-LOG.md. Live parked, dry-run ON, no paid order approved.
- UI/UX agent granted Google Stitch connector access (custom.google-stitch): charter+registry updated, verified list_projects OK 0 projects 2026-12-17; create/delete project remain blocked in helper pending explicit Sohail authorization (test only, live parked).
- Added Gemini as permanent agent 25 (advisory second-opinion review): charter agents/gemini.md, registry, CODEOWNERS, validator 25 agents (test only, live parked, dry-run ON).
- Added 9 permanent agents (24 total): product, analytics, support-chatbot, legal-compliance, finance-billing, release-manager, performance-accessibility, localization, incident-oncall — charters, registry, CODEOWNERS, validator (test only, live parked).
- Permanent agent registry SPEC-007: 15 agents, charters agents/, CODEOWNERS per-agent mapping, Git branch/trailer tracking, validator (test only, live parked).
- DevSecOps handover: SHA-pinned actions, Trivy tag fix, QA gate retry/favicon/checkout-redirect fixes, deploy paths+smoke redirect/retry, rollback+release workflows, runbook/release/secret-rotation docs, SPEC-006 (test only, live parked).
- User stories SPEC-004 (customer/reseller/affiliate/admin/supplier-ops, P0/P1, GWT→test IDs) + validator in tests/run.py (test repo only, live parked).
- Initial GitHub CI/CD structure, premium theme/UI source, FTP deploy workflow.

- OWASP DevSecOps checklist/spec/security gate/SBOM/provenance/DAST staging (test repo only, live parked).
- Notion+Linear pipeline (SPEC-005): Git specs/stories source of truth, Notion mirror, Linear issues/status sync, no secrets (test repo only, live parked).
