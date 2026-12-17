# TDD + SDD + CI
Loop: Spec → Test failing → Build → Test pass → Validation → Fix → Validated.
CI jobs (workflow files added via browser UI, MCP 403 on .github/workflows): php lint, secret scan, asset/gravatar check, `python3 tests/run.py`, unit php, zip+sha256, Playwright QA gate QA_BASE_URL.
Deploy staging auto on main (test repo), live manual DEPLOY-LIVE + dry_run (live repo), FTPS secrets only.
