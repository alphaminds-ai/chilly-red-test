# Supplier secrets wiring (SPEC-061, names only)

Staging only (test.blackbyte.net). Live chilly.red is parked. Dry-run
stays ON: deploying a secret never enables provisioning or spend.
Values are entered by Sohail only, in GitHub/hosting/supplier UIs --
never in Git, chat, logs, artifacts or this document.

## Names

GitHub `staging` environment secrets (Settings -> Environments ->
staging -> Environment secrets), names only:

| Name | Use on staging | Cap |
|---|---|---|
| ESIMACCESS_API_KEY | eSIMAccess read-only catalog/balance, mocks | No provisioning while dry-run ON |
| ESIMACCESS_API_SECRET | Only if supplier issued a paired secret | Rotate with the key |
| MULTIBYTE_API_TOKEN | Multibyte read-only checks, mocks | Rotate before first use (sent in plaintext email) |
| QUADCELL_API_KEY | Quadcell read-only catalog, mocks | No provisioning while dry-run ON |
| NOWPAYMENTS_API_KEY | Sandbox/read-only status, mocks | No live invoices while eligibility unconfirmed |
| NOWPAYMENTS_IPN_SECRET | IPN signature verification, synthetic payloads | Fail-closed on unsigned/mismatched callbacks |
| FTP_HOST / FTP_USERNAME / FTP_PASSWORD / FTP_SERVER_DIR | Existing staging FTPS deploy | FTPS only; account scoped to wp-content |

Manifest with per-name caps, rotation and IP allowlist notes:
config/supplier-secrets.manifest.json.

## How the copy works (fail-closed)

1. deploy.yml triggers only on push to main or manual dispatch, the job
   guards the canonical repository and refs/heads/main (never a fork
   pull request), and runs under the staging environment protection.
2. A check-only step maps the secret names above and runs
   scripts/supplier_secrets_deploy.py, which prints redacted presence
   lines only (`NAME: present|absent`). This is safe with no secrets
   set: staging keeps using mocks and existing settings.
3. The copy step runs only when repository/environment variable
   STAGING_SUPPLIER_SECRETS_ENABLED is exactly `true`. The script then
   requires STAGING_PRIVATE_CONFIG_DIR to be an absolute server
   directory outside public_html (for example
   /home/<account>/.chilly-private), renders only present secrets into
   chilly-supplier-secrets.php (ABSPATH-guarded, CHILLY_DRY_RUN=1) in a
   mode-0600 temporary file outside the repository, uploads it by FTPS,
   and deletes the temporary file. No secret is uploaded as an
   artifact or printed to a log.
4. Today the FTP account is scoped to wp-content, so it cannot reach a
   directory outside public_html. That is intentional fail-closed
   behaviour, not a bug: do not "fix" it by writing secrets into
   wp-content or public_html.

## Sohail checklist to enable the private copy

- [ ] Create the private directory outside public_html in DirectAdmin
      (suggested name .chilly-private, permissions 700).
- [ ] Create a dedicated FTPS/SFTP account scoped to that directory
      only (not the wp-content deploy account, not the main account).
- [ ] Decide how its credential reaches the workflow: either reuse the
      FTP_HOST/FTP_USERNAME/FTP_PASSWORD names pointed at the new
      account (only if wp-content deploy still works) or ask for a
      follow-up slice adding dedicated names. Do not paste values in
      chat.
- [ ] Set variable STAGING_PRIVATE_CONFIG_DIR to the absolute server
      path and STAGING_SUPPLIER_SECRETS_ENABLED to true.
- [ ] Add the supplier secret names above to the staging environment,
      values entered by Sohail in the GitHub UI.
- [ ] If the private directory is not dirname(ABSPATH)/.chilly-private,
      define CHILLY_PRIVATE_CONFIG_FILE in wp-config.php pointing at
      chilly-supplier-secrets.php inside it.
- [ ] Redeploy staging, confirm presence lines + smoke, confirm the
      file is not web-accessible, then request IP allowlist entries
      (staging server egress IP only) from each supplier.

## WordPress reader

wp-content/mu-plugins/chilly-supplier-secrets.php loads on deploy:
chilly_secret(name) resolves private config -> environment -> existing
settings fallback (chilly_supplier_settings option or a legacy option
name); chilly_supplier_secrets_presence() returns name->bool only;
chilly_supplier_dry_run() defaults true. No REST/AJAX/shortcode/output
exposure. Absent secret = empty string = caller stays in mock mode.

## Rotation and redeploy

Rotate every 90 days and immediately on exposure. Order matters:
create new credential at supplier -> update GitHub staging environment
secret -> redeploy staging (push to main or manual dispatch) -> verify
redacted presence + smoke -> revoke old credential -> log date + name
only. IP allowlist updates go with rotation when the staging egress IP
changes. See docs/SECRET-ROTATION.md.
