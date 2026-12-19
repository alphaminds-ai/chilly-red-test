# CI/CD — Staging

Flow: **Build → Test → Validation → Fix → Test → Validated → Next step.** No direct live edits. Single owner per file/release.

## Pipeline
- `ci.yml` (push main + PR): PHP lint, secret scan, asset/Gravatar check, zip artifacts + SHA256SUMS, Playwright QA gate when `QA_BASE_URL` var set. Least-privilege `permissions: contents: read`, concurrency cancel-in-progress, timeouts, `persist-credentials: false`.
- `deploy.yml`: FTPS only, secrets referenced never echoed, preflight checks secret names present, artifact hash logged, smoke test after deploy. Auto on main + manual dry-run.
- QA gate (`scripts/qa_gate.mjs`): widths 320/360/390/412/768/1024/1440, light/dark, broken images (naturalWidth), console errors, failed/aborted requests, HTTP>=400, horizontal overflow/seeping, zero gravatar.com, external-domain review.

## Secrets / variables (GitHub Settings → Secrets and variables → Actions)
Secrets: `FTP_HOST`, `FTP_USERNAME`, `FTP_PASSWORD`, `FTP_SERVER_DIR` (encrypted, masked, never in code/chat/logs). Variable: `QA_BASE_URL=https://test.blackbyte.net`.
Supplier/payment secret names (SPEC-061, staging environment): `ESIMACCESS_API_KEY`, `ESIMACCESS_API_SECRET`, `MULTIBYTE_API_TOKEN`, `QUADCELL_API_KEY`, `NOWPAYMENTS_API_KEY`, `NOWPAYMENTS_IPN_SECRET`. Deploy maps names only, prints redacted presence, and copies present secrets to a private config outside public_html only when variables `STAGING_SUPPLIER_SECRETS_ENABLED=true` and `STAGING_PRIVATE_CONFIG_DIR` (absolute, outside public_html) are provisioned -- fail-closed otherwise, never on pull requests/forks. See docs/SUPPLIER-SECRETS.md + config/supplier-secrets.manifest.json.
FTP user is scoped to wp-content only; `FTP_SERVER_DIR=./` because FTP root already is wp-content. FTPS required — plain FTP forbidden.

## Branch protection (repo Settings → Branches, enable)
Require PR before merge to `main`, require CI status checks, require 1 approval, dismiss stale approvals, require conversation resolution, block force-push/deletion, require linear history. CODEOWNERS review for `.github/`, theme, plugins.

## Environments
Staging environment protection: staging — auto-deploy on push to main after CI, manual dispatch with dry-run option.

## Rollback
Keep previous artifact zip + SHA256SUMS (14 days) and server backup before deploy. Rollback = redeploy previous artifact via FTPS / restore backup, purge Cloudflare, smoke test. Never `dangerous-clean-slate`.

## Release checklist
README/CHANGELOG updated, version bumped, staging QA pass screenshots, defect list closed, Sohail approval for live, dry-run first, smoke test, monitor.

## OWASP DevSecOps stage
See docs/OWASP-DEVSECOPS-CHECKLIST.md — security.yml (Gitleaks/Semgrep/Trivy/actionlint/zizmor/SBOM, ZAP DAST staging scheduled), security_gate in CI. Browser adds workflow files (MCP 403).

## Notion + Linear status sync
Stage-change sync only: Linear issue/project status + evidence links, Notion spec/story mirror + release note. Git/CI is source of truth. No secrets. See docs/NOTION-LINEAR-PIPELINE.md.

## Seven-stage CI mapping (SPEC-059)
Required job names/contexts kept stable (no protection weakening):
`PHP lint, secret scan, TDD, OWASP and asset build` and
`QA gate (Playwright)` unchanged; stage labels added in step/job names.
- 01 Requirements: `ci.yml` job `Stage 01-03 requirements design planning
  gate` (`scripts/seven_stage_gate.py`), artifact
  `stage01-03-requirements-specs-tasks`. Trigger: pull_request/push.
- 02 Design: same gate, design contract/spec acceptance check.
- 03 Planning: same gate, `tasks.mmd` dependency check when present.
- 04 Implementation: `ci.yml` quality job Stage 04 lint/unit/build steps.
- 05 Tests: QA gate (Playwright), Stage 05 security/OWASP steps,
  `security.yml`, stage6 slices (= Stage 05), artifacts `qa-artifacts-light`/`qa-artifacts-dark`
  (`qa-screenshots/`, test reports/coverage logs).
- 06 Deployment: `deploy.yml` Stage 06 staging FTPS + smoke, artifact
  `stage06-release-changelog`; `release.yml` tag build. Live manual only
  after Sohail approval, dry-run ON.
- 07 Operations: `seven-stage-ops.yml` schedule (30m) + workflow_dispatch
  synthetic/monitoring staging-only, artifact `stage07-incident-report`,
  failure creates deduplicated incident ticket (fingerprint, owner
  `cicd-devsecops`, ACK 30m); HANDOFF next-owner via PR/issue comment + dispatcher (SPEC-055/057;
  `workflow_run` trigger rejected by zizmor dangerous-triggers). Gemini retired/removed, never next owner.
