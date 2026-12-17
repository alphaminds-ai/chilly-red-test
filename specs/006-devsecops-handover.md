# SPEC-006 GitHub DevSecOps handover (test repo only)
Status: Implemented locally, pending browser workflow sync + Actions green. Live chilly.red parked/deprecated. Dry-run ON.
## Acceptance
- Given push to main, When CI runs, Then PHP lint, TDD tests, security gate, SBOM/provenance, artifacts+SHA256 pass (T-CI-01).
- Given QA_BASE_URL staging, When Playwright gate runs, Then 320-1440 light/dark, console/network/overflow/broken-img checks pass; /favicon.ico 404 excluded only until site icon set, /checkout/ empty-cart redirect is not a failure (T-E2E-01).
- Given wp-content change, When deploy runs, Then FTPS staging only, smoke follows redirects final 200 with retries (T-DEP-01). Docs-only push does not deploy.
- Given any workflow, When audited, Then actions SHA-pinned, least-privilege permissions, no pull_request_target/write-all/secret echo/plain FTP (T-SEC-01).
- Given scheduled/manual security run, When DAST runs, Then ZAP baseline targets test.blackbyte.net only, report-first (T-SEC-02).
- Given bad staging release, When rollback workflow dispatched with previous tag + ROLLBACK-STAGING, Then that tag wp-content FTPS-deployed + smoke (T-DEP-02).
- Given version tag v*, When release workflow runs, Then GitHub Release with zips, SHA256SUMS, SBOM, provenance (T-REL-01).
- Given handover, Then runbook, secret rotation schedule, Notion mirror, Linear issue (or documented scope blocker) exist (T-HO-01).
