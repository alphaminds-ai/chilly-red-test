# Release notes & tags
SemVer vMAJOR.MINOR.PATCH, test repo only until Sohail un-parks live.
1. CHANGELOG.md Unreleased -> version + date, README/version bump if theme/plugin changed.
2. CI + Security + QA green on main, staging smoke pass.
3. Tag vX.Y.Z (web UI, MCP has no tag write in this setup), release.yml builds theme/UI zips, SHA256SUMS, CycloneDX SBOM, SLSA-style provenance, publishes GitHub Release.
4. Release notes: Added/Changed/Fixed/Security, staging URL, QA evidence, rollback tag = previous release.
5. Sync Notion release note + Linear issue Done only after validated staging.
Current baseline tag to create at handover: v0.1.0 (DevSecOps handover). No live release.
