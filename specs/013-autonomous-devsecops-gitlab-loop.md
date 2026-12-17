# SPEC-013 Autonomous DevSecOps loop (GitLab + GitHub)
Status: Approved direction 2026-12-17 (Sohail). Live parked, dry-run ON.
## Loop
Issue (Linear) → Spec (SDD) → failing test (TDD) → branch agent/<slug>/<issue> → build → MR/PR → CI (lint/test/security/QA) → review (owning agent + QA + pentest for security paths; Gemini advisory) → merge main → CD staging FTPS → smoke+Playwright → validate → close issue with evidence → next issue. Failures auto-create/update Linear bug (deduped by fingerprint), assign owning agent, loop back to build. Max 3 fix attempts per issue, then Blocked + escalate Sohail.
## Acceptance
- Given a ready Linear issue, when coordinator assigns, then spec+test exist before code, MR links issue, CI gates pass, staging validated, evidence in Linear/Notion/dashboard.
- Given CI/QA/DAST failure, then bug filed/updated once (fingerprint), no duplicate, owning agent assigned, no merge/deploy.
- Given live/paid/outward/destructive step, then STOP for Sohail approval. No live job in either pipeline.
## Gates (all mandatory)
PHP lint, tests/run.py, security_gate (secret/SAST-lite/SBOM/provenance), Semgrep, Trivy/Gitleaks (GitHub), asset/Gravatar, Playwright QA light/dark widths, staging smoke. No gate bypass, no --no-verify, no force-push main.
