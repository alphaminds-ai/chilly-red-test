# chilly-red-test

TEST test.blackbyte.net - auto deploy staging on main

## Workflow
Build -> Test -> Validation -> Fix -> Test -> Validated -> Next step. Adaptive uniform all pages, no overflow/leaking, zero Gravatar, external-domain inventory, no aborted preloads.

## Structure
- wp-content/themes/chilly-premium
- wp-content/plugins/chilly-premium-ui
- .github/workflows/ci.yml, deploy.yml

Binary hero WebP/PNG assets excluded from MCP snapshot push; upload via GitHub web or FTP and keep list in docs/ASSETS.md.

## GitHub Secrets required (Settings > Secrets and variables > Actions)
FTP_HOST, FTP_USERNAME, FTP_PASSWORD, FTP_SERVER_DIR (e.g. /domains/.../public_html/wp-content/)
Variable QA_BASE_URL=https://test.blackbyte.net
Live repo also: Settings > Environments > production > Required reviewers = Sohail.
Never commit credentials.

## TDD + SDD
Spec first (`specs/`), failing test first (`tests/`), loop Spec→Test→Build→Test→Validation→Fix→Validated. See CONTRIBUTING.md, docs/TDD-SDD.md.

## OWASP DevSecOps
Security stage: Gitleaks, Semgrep SAST, Trivy SCA/IaC, ZAP DAST staging-only, SBOM+provenance, pinning, CODEOWNERS. See docs/OWASP-DEVSECOPS-CHECKLIST.md, specs/003-owasp-devsecops-pipeline.md. Browser adds .github/workflows/security.yml (MCP 403 workflows).

## User stories
P0/P1 stories customer/reseller/affiliate/admin/supplier-ops with acceptance criteria mapped to tests: specs/004-user-stories.md

## Notion + Linear
Specs/stories Git source of truth, Notion mirror, Linear issues/projects/status sync at stage changes, no secrets. See docs/NOTION-LINEAR-PIPELINE.md, specs/005-notion-linear-pipeline.md.

## DevSecOps handover
Runbook docs/RUNBOOK-HANDOVER.md, release docs/RELEASE.md, rotation docs/SECRET-ROTATION.md, rollback docs/ROLLBACK-DRILL.md, spec specs/006-devsecops-handover.md. Actions SHA-pinned, SBOM/provenance artifacts, ZAP DAST staging-only, rollback/release workflows (browser sync .github/workflows/*, MCP 403).

## Permanent agents
25 permanent agents, single owner per file/task, stay in lane, Git trailer `Agent: <slug>`: docs/AGENTS-REGISTRY.md, agents/, specs/007-agent-registry.md.

## Supplier rate mapping + analytics (ALP-9/10)
SPEC-010 rate/mapping intake (Multibyte sheet pending, Quadcell export pending, replicas draft/hidden/blank-price, no invented prices/orders) and SPEC-011 analytics config/consent/events (disabled, IDs blank until Sohail supplies GA4/GTM/Pixel/Search Console). Staging only, live parked, dry-run ON.
