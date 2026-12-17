# SPEC-023 OWASP capability — Security Engineer (pentest-security)

Status: Approved (Sohail 2026-12-17: add to existing Security Engineer, no separate agent)
Owner: pentest-security (Security Engineer, Quality station) · Validators: qa-playwright, defect-hunter, cicd-devsecops, architect
Plan: docs/OWASP-CAPABILITY-PLAN.md

## Scope
100% OWASP coverage *accounted* (every category mapped to test/tool/owner/evidence or explicit not-applicable/blocked reason) across OWASP Top 10, ASVS, WSTG, API Security Top 10, CI/CD Top 10, MASVS (future app). Coverage claimed only with evidence; not proven until authenticated DAST + manual WSTG pass.

## Acceptance (Given/When/Then)
- OWASP-01 Given plan, When audited, Then SPEC-023 + capability plan exist in Git. Test: tests/security/test_owasp_capability.py
- OWASP-02 Given coverage matrix, When reviewed, Then ASVS/WSTG/API/Top10/CI-CD/PentAGI/Strix rows each mapped tool+cadence+owner+evidence.
- OWASP-03 Given production, When any active test proposed, Then Sohail written authorization + scope/window/RoE/non-destructive/stop/rollback gates all satisfied first; live parked = passive only.
- OWASP-04 Given registry/charter, When read, Then pentest-security owns OWASP capability SPEC-023, no new agent (22 active unchanged).
- OWASP-05 Given finding P0/P1, When filed, Then deduped Linear bug, owner TDD fix, Security retest before Done; coins only validated Done.

## Non-goals
No live active testing now (chilly.red parked/deprecated, dry-run ON). No PentAGI/Strix install without Sohail approval + lab isolation. No third-party testing without verifiable written authorization naming tester/scope/window/RoE.
