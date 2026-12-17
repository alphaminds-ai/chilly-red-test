# Spec 003 — OWASP DevSecOps pipeline stage
Status: Implemented (staging/test repo only; live parked/deprecated)
Problem: TDD/SDD existed, no OWASP security gate in pipeline.
Scope: secret scan, SAST, SCA, IaC/container, DAST staging, SBOM, provenance,
dependency pinning, workflow hardening, CODEOWNERS/Dependabot, branch-protection/signed-commit checklist.
Non-goals: live deploy, active DAST, paid scanners, GHAS-only features, supplier orders/spend.

## Acceptance criteria
- SEC-01 Given a committed secret pattern, When security_gate runs, Then exit 1 and value never printed.
- SEC-02 Given eval/unserialize/shell/weak-hash/unescaped echo/innerHTML in wp-content, When gate runs, Then exit 1.
- SEC-03 Given pull_request_target/write-all/secret-echo/plain-FTP/dangerous-clean-slate, When gate runs, Then exit 1.
- SEC-04 Given unpinned action or manifest without lockfile, When gate runs, Then exit 1; tag-pinned actions WARN (SHA backlog).
- SEC-05 Given missing CODEOWNERS /.github/ or Dependabot github-actions, When gate runs, Then exit 1.
- SEC-06 Given Dockerfile :latest, When gate runs, Then exit 1; no Dockerfile = N/A pass.
- SEC-07 Given clean repo, When gate --sbom --provenance runs, Then CycloneDX SBOM + SLSA-style provenance JSON emitted.
- SEC-08 Given security.yml in GitHub UI, When PR/push/weekly runs, Then Gitleaks+Semgrep+Trivy+actionlint/zizmor+SBOM pass; DAST ZAP baseline only scheduled/manual vs test.blackbyte.net.
Test plan: tests/security/test_security_gate.py (unittest, temp fixtures), python3 tests/run.py, CI security.yml.
Rollback: remove security.yml via browser, revert commit; no staging data affected.
