# SPEC-061: Supplier secrets wiring (names only, staging, dry-run ON)
Status: Implemented (fail-closed) | Owner: supplier-api | Date: 2026-12-19 | Issue: #284
Repo: alphaminds-ai/chilly-red-test (staging test.blackbyte.net; live parked)

## Problem / user story
As Sohail, I want supplier and payment credentials wired by name from
GitHub staging environment secrets to a private server config outside
public_html, so staging can run read-only checks and mocks without any
value ever appearing in Git, chat, logs or artifacts, and without
enabling provisioning or spend.

## Inspection findings (2026-12-19)
- No supplier plugin or environment-variable names exist in this
  repository yet (only chilly-premium-ui and chilly-social-login).
  docs/SECRET-ROTATION.md previously said supplier keys live in
  "WP plugin settings only, entered by Sohail". This spec therefore
  defines the canonical names and keeps existing settings as fallback.
- The existing FTP account is scoped to wp-content only
  (FTP_SERVER_DIR=./, FTPS). It cannot write outside public_html, so a
  private-config copy with today's account is impossible by design.
  The copy step is fail-closed until Sohail provisions a suitably
  scoped FTPS/SFTP account and the server path variable below.

## Scope / non-goals
In: config manifest (names only), spec/docs, fail-closed deploy script,
deploy workflow guards, WordPress reader mu-plugin, redacted presence
checks, rotation/redeploy checklist.
Out: entering any value (Sohail only, in GitHub/hosting/supplier UIs),
provisioning, paid orders, live chilly.red, turning dry-run off.

## Canonical names (values never in Git)
ESIMACCESS_API_KEY, ESIMACCESS_API_SECRET (only if the supplier issued
a paired secret), MULTIBYTE_API_TOKEN, QUADCELL_API_KEY,
NOWPAYMENTS_API_KEY, NOWPAYMENTS_IPN_SECRET, plus existing FTP_HOST,
FTP_USERNAME, FTP_PASSWORD, FTP_SERVER_DIR.
Manifest: config/supplier-secrets.manifest.json (environment staging,
capability cap, rotation and IP allowlist note per name).

## Variables (non-secret, GitHub repository/environment variables)
- STAGING_PRIVATE_CONFIG_DIR: absolute server directory outside
  public_html, for example /home/<account>/.chilly-private. Unset today.
- STAGING_SUPPLIER_SECRETS_ENABLED: exactly "true" enables the copy;
  anything else keeps it disabled (fail-closed). Unset today.

## Acceptance criteria
- AC1 Given a pull request (including a fork), when CI/deploy evaluate,
  then no secret is mapped or copied; deploy triggers only on push to
  main or manual dispatch, job guards canonical repository and
  refs/heads/main, and uses the staging environment protection.
  (Test: tests/security/test_supplier_secrets_wiring.py)
- AC2 Given present secrets and enabled copy, when deploy runs on main,
  then only present names are rendered to chilly-supplier-secrets.php
  (ABSPATH-guarded, values escaped, CHILLY_DRY_RUN=1) and uploaded by
  FTPS to STAGING_PRIVATE_CONFIG_DIR outside public_html; the temporary
  file is mode 0600 outside the repo and deleted; no secret enters an
  artifact or log (presence lines are name + present/absent only).
- AC3 Given the copy is disabled, the path is unset/relative/inside
  public_html or wp-content, traversal is attempted, or the FTPS
  account cannot reach the directory, then the script refuses
  (fail-closed) and staging keeps running on mocks/existing settings.
- AC4 Given WordPress loads, then chilly_secret(name) resolves private
  config, then environment, then existing settings fallback
  (chilly_supplier_settings / legacy option); presence is name->bool
  only; no REST/AJAX/shortcode/output exposure; dry-run defaults ON.
- AC5 Given staging with no supplier secrets set, then mocks remain the
  default, read-only caps apply, and the smoke check passes with no
  secret required or printed.

## Capability caps, IP allowlist, rotation, redeploy
- Caps: staging credentials are read-only/catalog/balance and mock
  only; provisioning, top-up, invoice creation and spend stay blocked
  while dry-run is ON and until Sohail approves a controlled test.
- IP allowlist: ask each supplier to allowlist the staging server
  egress IP only (Multibyte whitelisting must not stay suspended);
  never allowlist GitHub runner ranges for provisioning.
- Rotation: 90 days and immediately on exposure; Multibyte token was
  sent in plaintext email, so rotate before first use. Procedure in
  docs/SUPPLIER-SECRETS.md; log date + name only.
- Redeploy: after any secret change, redeploy staging (push to main or
  manual dispatch), confirm redacted presence lines and smoke, then
  revoke the old credential at the supplier.

## Test plan
TDD failing test first (red on main), then
tests/security/test_supplier_secrets_wiring.py wired into tests/run.py
and the CI quality job; hosted CI/Security/QA green before merge;
staging smoke after merge prints no secret.

## Rollback
Revert the PR: reader mu-plugin and workflow steps disappear, private
config (if ever written) is ignored, existing settings fallback and
mocks keep staging working. Dry-run stays ON throughout.
