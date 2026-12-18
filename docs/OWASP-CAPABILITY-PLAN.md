# OWASP Capability Plan — Security Engineer (SPEC-023, 2026-12-17)

> **RETIRED/SUPERSEDED (SPEC-060, Sohail 2026-12-18 18:02 Asia/Dubai):** Gemini is retired/removed from the roster, assignment and next-owner labels; do not call the Gemini API or route work to it. Current owners: Coordinator + Architect (blocker way-outs), Coordinator + Architect/Product/Quality (improvement/PIP), Architect/Quality/Security/Defect Hunter/Frontend/Integration/Product (reviews). Text below is historical record, retained unaltered except this banner.


Owner: `pentest-security` (Security Engineer). No separate OWASP agent (22 active unchanged).
Goal: 100% OWASP coverage accounted — every category mapped below; "proven" only with evidence links. Honest status 2026-12-17: checklist/SAST/SCA/secrets/DAST-baseline in CI; authenticated DAST + manual WSTG + API authz tests pending, so 100% not yet proven.

## Coverage matrix
| OWASP area | Tool/method | Cadence | Owner/validator | Evidence |
|---|---|---|---|---|
| Top 10 (web) | Semgrep p/owasp-top-ten, ZAP baseline, manual WSTG | per PR + weekly DAST | pentest / qa | security.yml, ZAP report |
| ASVS (L2 target) | ASVS checklist review per release, auth/session/access-control tests | per release | pentest / architect | ASVS worksheet in Git |
| WSTG | Manual test guide checklist, staging authenticated (throwaway accounts) | Wave exit + quarterly | pentest / defect-hunter retest | WSTG report, Linear bugs |
| API Security Top 10 | Supplier/WP REST contract tests, BOLA/BOPLA/authz/rate-limit mocks, webhook signature/replay | per PR | pentest+backend+supplier-api / qa | tests/api, tests/security |
| CI/CD Top 10 | Gitleaks, Semgrep, Trivy, zizmor, SBOM/provenance, SHA-pinned actions, CODEOWNERS | per PR/push | cicd-devsecops / pentest | security_gate.py, Actions |
| Secrets/SCA/IaC | Gitleaks, Trivy vuln/secret/misconfig, Dependabot | per PR + weekly | pentest / cicd | Actions Security |
| MASVS | Future app only — not applicable now, revisit on app build | on app spec | pentest / product | n/a recorded |
| PentAGI / Strix | Optional autonomous pentest tools — lab/staging only, isolated, Sohail approval before install/run, no live, no third-party | on approval | pentest / coordinator | approval + lab report |

## Environments
- Local/lab (Juice Shop/DVWA/own staging clone): full active testing allowed.
- Staging test.blackbyte.net: active testing allowed, throwaway accounts, dry-run ON, no spend, rate-limited, evidence filed.
- Production chilly.red: live parked/deprecated — passive checks only (headers/TLS/categorization) until Sohail un-parks + authorization below.

## Production authorization gates (all required, no exceptions)
1. Sohail written authorization naming tester (incl. Muse/Security Engineer), target, scope (hosts/paths/APIs in/out), window (dates/times Asia/Dubai), rules of engagement.
2. Non-destructive only by default: no DoS, no data deletion/modification, no real orders/payments, no customer PII access, test accounts only.
3. Rate limits + stop condition (error spike, WAF block, Sohail/coordinator stop word) + incident contact + rollback/backup verified before window.
4. Pre-window: staging pass of same tests, CI/Security/QA green, change freeze note, monitoring on.
5. Post-window: report P0-P3, deduped Linear bugs, owner TDD fix, Security retest, Notion mirror, dashboard update; secrets/PII never in evidence.
6. Third-party systems: same gates + vendor written authorization from official domain (SPF/DKIM/DMARC-verifiable), never chat/screenshot/PDF claim alone.

## Cadence / RACI
Per PR: SAST/secrets/SCA/security gate (cicd+pentest). Per staging deploy: ZAP baseline + headers. Weekly: DAST + dependency review. Wave exit: authenticated WSTG/ASVS-L2 pass. Quarterly: full manual review + authorization-gated production window if live.
Findings: pentest files → coordinator assigns lane owner → TDD fix PR → qa/defect-hunter + pentest retest → Done. Blockers: Gemini way-out, owner+next action.
