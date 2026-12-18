# SPEC-047 — US-007 QR + manual SM-DP+ install wizard (ALP-105)

Owner: backend. Validators: qa-playwright + pentest-security +
defect-hunter at In Review; architect sign-off before Done.
Staging test.blackbyte.net + chilly-red-test only; live parked;
dry-run ON; no spend, orders, provisioning, or secrets.

## Slice (1 page)
Native WooCommerce My Account endpoint `esim-install` plus
`[chilly_esim_install]` shortcode, in the active chilly-premium-ui
plugin (chilly-provisioning is not yet extracted to this repo —
ALP-75; move this include there when it is).

## Contract
- Payload read only from server-side order meta
  `_chilly_esim_install` (written by the supplier adapter after
  provisioning): smdp_address, activation_code, iccid_last4,
  destination, plan_name, status=ready. Format-validated server-side.
- Ownership checked before meta is read: order customer or
  manage_woocommerce. Guest/non-owner/missing order get one generic
  denial; no QR/code/ICCID in response. No-cache headers.
- Supplier QR unavailable (incl. Quadcell gap): honest unavailable
  state with support path, never a fabricated code.
- Dry-run DEMO payload (demo.invalid, labelled DEMO) only for a
  signed-in user with ?demo=1 while cpui_dry_run is on.
- QR encodes `LPA:1$<smdp>$<code>`, rendered locally by an original
  JS encoder (byte mode, ECC M, versions 1–10); no external QR
  service ever receives the code. Manual SM-DP+ + code with copy
  buttons; iOS/Android tab wizard; ICCID masked to last 4.

## Acceptance → tests
- T-E2E-US007-01 owner QR + manual code + wizard:
  tests/stories/test_us007_install_wizard.py (wired in tests/run.py)
  + Playwright staging evidence.
- T-SEC-US007-02 non-owner/guest denied, no leak: same test +
  staging guest probe.
- T-API-US007-03 unavailable honest state: same test.
- T-QA-US007-04 390/1440 light/dark, controls work, console clean:
  Playwright CLI evidence in the lane report.

## Out of scope
Supplier adapter writes, real provisioning, email delivery of QR,
chilly-provisioning plugin extraction, live deploy.
