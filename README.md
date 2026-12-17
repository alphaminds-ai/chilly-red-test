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
