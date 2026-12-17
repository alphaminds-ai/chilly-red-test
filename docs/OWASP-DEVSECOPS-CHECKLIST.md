# OWASP DevSecOps CI/CD Checklist — chilly-red-test (staging only)

Live chilly.red parked/deprecated — no live changes. Free/OSS tools only.
Loop: Spec → Test (failing) → Build → Test (pass) → Validation → Fix → Validated.
Gate rule: block on new confirmed high/critical; report-only first for noisy scanners, then tighten.

## Pipeline stages
| Stage | Check | Free tool | Gate | Status |
|---|---|---|---|---|
| Plan | Threat model + security acceptance criteria in spec | OWASP ASVS / Threat Dragon (manual) | High risk needs owner | spec 003 |
| Code | Secret scan pre-commit + history | Gitleaks (+ local `scripts/security_gate.py`) | Block any secret, rotate | CI security.yml |
| PR | SAST PHP/JS | Semgrep CE `p/php p/javascript p/owasp-top-ten p/secrets` + security_gate SAST-lite | Block high; baseline first run report-only | CI |
| PR | SCA dependencies + licences | Trivy fs (vuln,secret,misconfig) + Dependabot | Block HIGH/CRITICAL fixable | CI; no composer/npm manifest yet = actions only |
| PR | IaC / container config | Trivy config + security_gate Dockerfile rules | Block public exposure/latest/root | CI; N/A until Dockerfile/Terraform added |
| PR | Workflow lint / PPE | actionlint + zizmor + security_gate (no pull_request_target, least-privilege, no secret echo) | Block | CI |
| PR | Dependency pinning | Lockfiles required if manifest added; Playwright pinned 1.49.1; actions tag-pinned + Dependabot weekly | Block unpinned; SHA-pin backlog WARN | partial — SHA-pin actions P1 |
| Build | SBOM | Syft via anchore/sbom-action (CycloneDX) + local security_gate --sbom | No artifact without SBOM | CI artifact |
| Build | Artifact provenance + hashes | SHA256SUMS + provenance.json (SLSA-style); actions/attest-build-provenance when plan supports private attestation | Verify hash before deploy | CI artifact; attestation TODO |
| Test | DAST staging only | OWASP ZAP baseline (passive) vs https://test.blackbyte.net, scheduled weekly + manual, never live, never active scan without Sohail approval | Report, block confirmed high | security.yml dast job |
| Deploy | FTPS, scoped FTP user, secrets names-only preflight, smoke, rollback artifact | existing deploy.yml | Block on smoke fail | done |
| Operate | Rescan schedule, Dependabot alerts, audit log review, secret rotation | weekly security.yml schedule | Ticket high/critical | manual review |

## OWASP Top 10 CI/CD risks (CICD-SEC-1..10) mapping
1. Insufficient flow control → branch protection (below), CODEOWNERS, staging-only auto-deploy, live parked.
2. Inadequate IAM → least-privilege `permissions: contents: read`, persist-credentials false, scoped FTP user, no shared logins, MFA on GitHub (Sohail manual).
3. Dependency chain abuse → Dependabot, lockfile rule, Trivy SCA, pinned versions, SHA-pin backlog.
4. Poisoned pipeline execution → no `pull_request_target`, CODEOWNERS on `.github/`, workflow lint/zizmor, no secrets in PR jobs from forks.
5. Insufficient PBAC → per-job permissions, environment-scoped secrets, ephemeral GitHub runners.
6. Credential hygiene → Gitleaks, secret scan never echoes values, GitHub Secrets only, rotate on leak, FTPS only.
7. Insecure system config → Trivy misconfig, actionlint, patched runners (GitHub-hosted), settings review monthly.
8. Ungoverned 3rd-party services → allowlist actions in this doc, review before adding, Dependabot updates, Muse app selected-repos only.
9. Artifact integrity → zip + SHA256SUMS + SBOM + provenance.json, verify before deploy, retention 14d.
10. Logging/visibility → Actions logs/artifacts, QA screenshots on failure, weekly DAST/security reports, 30-min status updates.

## Branch protection / CODEOWNERS / signed commits (manual GitHub settings)
Free personal private repo limits: required reviewers / advanced branch protection may be unavailable (Pro $4/mo unlocks protected branches + required reviewers on private). Until then compensating controls: CODEOWNERS (`/.github/`, theme, plugins, specs, scripts), CI required by convention, single owner, no force-push by convention.
When available enable: require PR, 1 approval, CODEOWNERS review, dismiss stale, require CI + security checks, conversation resolution, block force-push/deletion, linear history, require signed commits.
Signed commits: enable Vigilant Mode + GPG/SSH signing locally (Sohail manual, never share private key); CI cannot verify until enabled in settings.

## Allowlisted actions (review + Dependabot)
actions/checkout, actions/setup-node, actions/upload-artifact, shivammathur/setup-php,
SamKirkland/FTP-Deploy-Action, gitleaks/gitleaks-action, aquasecurity/trivy-action,
anchore/sbom-action, zaproxy/action-baseline, rhysd/actionlint (via go/docker), zizmor (pip).
Any new action = spec + CODEOWNERS review + pin version (SHA preferred).

## Browser workflow note
GitHub MCP cannot push `.github/workflows/*` (403). Browser must add/update
`security.yml` + updated `ci.yml` in GitHub UI from local YAML, then verify Actions green.
All other files pushed via MCP.
