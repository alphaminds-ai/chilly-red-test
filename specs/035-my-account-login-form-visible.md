# SPEC-035 — My Account login form visible (ALP-72)

Owner backend+theme-build; validators qa-playwright, defect-hunter, pentest-security.
Staging test.blackbyte.net only; live chilly.red parked; dry-run ON.

## Defect
Guest `/my-account/` shows H1 "My account" + H2 "Login" and footer, no form
(Sohail screenshot 2026-12-17). Playwright light/dark × 390/1440: unified
email-code panel `.csl-wrap` (`#csl-email`) renders after `<footer>` (~924px),
outside `<main>`; WooCommerce login form absent in DOM (legacy chilly-ui).

## Acceptance (Given/When/Then)
- Given guest on `/my-account/`, when page loads (390/1440, light/dark),
  then exactly one unified email-code login/register form is visible inside
  `<main>`, above footer, with email input + submit; no duplicate bare
  "Login" heading; no horizontal overflow; console 0.
- Given legacy panel missing, then WooCommerce login form is unhidden as
  fallback (never a heading-only page, never demo form).
- QA gate fails naming `login-form-missing|outside-main|below-footer`.
- No code sent, no order/spend in QA. Rollback: revert PR.
