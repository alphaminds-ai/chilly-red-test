# Runbook — Chilly DevSecOps handover (chilly-red-test / test.blackbyte.net)
Live chilly.red PARKED/DEPRECATED — no live deploy/change. Provisioning dry-run ON.
## Daily flow
Spec (specs/) -> failing test (tests/) -> build -> python3 tests/run.py -> python3 scripts/security_gate.py --sbom sbom.json --provenance provenance.json -> PR -> CI+Security green -> merge main -> FTPS staging (wp-content paths only) -> smoke -> Playwright QA -> Notion/Linear stage sync with evidence links.
## Workflows
ci.yml (lint/TDD/security/SBOM/artifacts/QA), security.yml (Gitleaks/Semgrep/Trivy/zizmor/Syft SBOM; ZAP DAST staging weekly/manual report-first), deploy.yml (FTPS staging), rollback.yml (manual previous tag), release.yml (tag v* release assets).
Workflow files: GitHub MCP cannot write .github/workflows/* (403, no Workflows permission) — sync via GitHub web UI from local .github/workflows/*.yml, then verify Actions tab green. All actions SHA-pinned; Dependabot weekly github-actions.
## Failure triage
QA gate: download qa-failure-screenshots artifact; check console/network list. Known non-failures: /checkout/ 302->/cart/ empty cart, /favicon.ico 404 (excluded in gate; set WP Site Icon to remove exclusion).
FTPS: check secret names present (never values), FTP user wp-content-scoped, FTP_SERVER_DIR=./, FTPS only. Smoke retries 3x, follows redirects.
Security: HIGH/CRITICAL Trivy or Gitleaks = blocking; rotate any exposed secret first, then fix.
## Rollback
Actions -> Rollback STAGING -> previous tag (e.g. v0.1.0) + confirm ROLLBACK-STAGING. Or redeploy previous artifact zip via FTPS. Smoke + QA after. Never dangerous-clean-slate.
## Release
Update CHANGELOG, tag vX.Y.Z on main, push tag via web UI, release.yml publishes zips+SHA256SUMS+SBOM+provenance. See docs/RELEASE.md.
## Access / handover checklist
Repo private, CODEOWNERS /.github/ theme plugins, branch protection PR+CI+approval (free private limits: required reviewers/environment protection need Pro — manual DEPLOY/ROLLBACK confirm strings meanwhile), secrets only in GitHub Secrets, Notion mirror + Linear issue synced, secret rotation per docs/SECRET-ROTATION.md.
