# Semgrep SAST triage — 2026-12-17 (Agent: cicd-devsecops / pentest-security)

Staging only (`test.blackbyte.net`), live `chilly.red` parked, provisioning
dry-run ON. No secrets in this doc.

## Failure

Security workflow Semgrep job failed on
`php.lang.security.injection.echoed-request.echoed-request` (ERROR).
Remote commit `4ffae2d` worked around it by excluding the whole rule
(`--exclude-rule ...echoed-request`) and limiting to `--severity ERROR`.
That unblocks CI but blinds SAST to future unescaped-output XSS.

## Diagnosis (reproduced locally, Semgrep 1.90.0, remote rule packs)

Full original config (`p/php p/javascript p/owasp-top-ten p/secrets`,
282 rules, 63 files) produced exactly **4 findings, all the same rule**,
all in `wp-content/plugins/chilly-premium-ui/includes/shortcodes.php`:

| Line | Code | Verdict | Why |
|---|---|---|---|
| 218 | `echo cpui_notice(sprintf(..., $term ? $term->name : $slug), ...)` | False positive | `$slug` is `sanitize_title(wp_unslash($_GET[...]))`; `cpui_notice()` `esc_html()`s the message (helpers.php:36). Rule recognises neither. |
| 242 | `echo cpui_plan_card($product)` | False positive | Card escapes internally: `esc_html`/`esc_url`/`wp_kses_post` (helpers.php:287-306). |
| 250 | `echo wp_kses_post($featured->get_price_html())` | False positive | `wp_kses_post` is the WordPress escaper; rule does not know it. |
| 252 | `echo esc_url($featured->add_to_cart_url())` | False positive | `esc_url` is the WordPress escaper; rule does not know it. |

No real XSS found. No other ERROR/WARNING findings in PHP/JS.

## Fix (real fix, not blanket suppression)

1. Targeted `// nosemgrep: php.lang.security.injection.echoed-request.echoed-request`
   with justification at exactly those 4 lines in `shortcodes.php`
   (comment-only, no behaviour change).
2. Compensating control in `scripts/security_gate.py` (SEC-02): blocks any
   `echo|print|printf|_e|__` statement carrying a superglobal
   (`$_GET/POST/REQUEST/COOKIE/FILES`) unless an escaping/sanitising helper
   is on the same line; also blocks `outerHTML=`/`insertAdjacentHTML(`.
   Regression test SEC-09 in `tests/security/test_security_gate.py`.
3. **Browser sync required** (GitHub MCP cannot push `.github/workflows/*`,
   403): in `.github/workflows/security.yml` Semgrep step, remove
   `--exclude-rule php.lang.security.injection.echoed-request.echoed-request`
   and restore the wider packs. Exact proposed line (already prepared in the
   local `security.yml` copy):

   ```yaml
   run: semgrep scan --config p/php --config p/javascript --config p/owasp-top-ten --config p/secrets --severity ERROR --error --metrics=off --exclude .github .
   ```

   Until the browser syncs this, remote CI still passes with the rule
   excluded; after sync the rule is fully re-enabled for all future code.

## Local verification (2026-12-17)

- Remote config as-is (ERROR, rule excluded): **0 findings, exit 0**
  (32 rules would run without exclusion; 31 with it).
- No exclusion, `p/php p/javascript --severity ERROR --error .`:
  **0 findings, exit 0** (32 rules, 13 files).
- Full original config, no exclusion, no severity filter,
  `wp-content scripts`: **0 findings, exit 0** (282 rules, 63 files).
- `python3 tests/run.py`: pass. `python3 scripts/security_gate.py`: pass
  (2 WARN: unpinned `pipx install semgrep` / `pipx install zizmor` in
  security.yml — pin `==version` in the same browser sync; not pinned here
  because the locally tested Semgrep 1.90.0 needed `setuptools<81` on this
  VM, so a pin must be verified on the GitHub runner first).
- YAML validation: all 5 workflows + dependabot parse OK.
- JS `node --check` + `scripts/check_assets.py`: OK.

## Not verified here (needs browser lane)

GitHub Actions run status (no Actions tool in GitHub MCP; generic subagent
has no live browser): Security / CI / QA / Deploy green must be confirmed in
the Actions UI after this push + the workflow sync above. QA job only runs
the Playwright gate when `vars.QA_BASE_URL` is set. ZAP job now runs on every
push with `fail_action: true` (`-I` ignores warnings) — if staging headers
regress it will block Security; that is intended, triage in the run log.
