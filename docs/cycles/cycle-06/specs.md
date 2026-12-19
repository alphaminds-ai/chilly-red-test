# Cycle 06 specs.md (Stage 02)

Design contract: specs/063-video-cycle-6-caps-backpressure.md. Architecture: existing factory_handover/workflows/docs only, no new product UI, no PR-head code with write token, least-privilege permissions, secrets only in GitHub Secrets. Validators named at build start: qa-playwright + pentest-security + defect-hunter in parallel. Rollback: revert PR; staging only.
