# Cycle 07 specs.md (Stage 02)

Design contract: specs/064-video-cycle-7-spec-gate.md. Architecture: existing factory_handover/workflows/docs only, no new product UI, no PR-head code with write token, least-privilege permissions, secrets only in GitHub Secrets. Validators named at build start: qa-playwright + pentest-security + defect-hunter in parallel. Rollback: revert PR; staging only.
