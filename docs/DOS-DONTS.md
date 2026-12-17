# Do's and Don'ts — Chilly CI/CD (GitHub best practices)

## Do
- PR + CI green before merge; small single-owner changes; README/CHANGELOG every release.
- Least-privilege workflow permissions; pin actions to version (SHA-pin third-party when updating, Dependabot proposes bumps).
- Secrets only in GitHub Secrets/environment secrets; mask, rotate if exposed; FTPS; wp-content-scoped FTP user.
- Concurrency groups, timeouts, artifact hashes, retention limits, failure screenshots.
- Test staging first: adaptive 320–1440, light/dark, all pages, images/console/network/overflow/Gravatar gate.
- Dry-run deploy first; backup + rollback artifact before live; smoke test after.
- Environment protection + required reviewer for production.

## Don't
- Never edit live files directly; never commit secrets/tokens/passwords/.env; never echo secrets in logs.
- No plain FTP, no `dangerous-clean-slate`, no force-push to main, no bypassing branch protection.
- No concurrent agents editing same UI files; no "done" without QA evidence; no Gravatar/external avatar leakage.
- No unpinned `@main` actions; no `pull_request_target` with untrusted checkout; no write permissions by default.
- No deploy on red CI, failed QA, missing backup, or without Sohail approval for live.
