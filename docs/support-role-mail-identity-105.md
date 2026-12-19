# Support role-mail identity — issue #105 verification (2026-12-19)

Lane: `support-chatbot` (absorbs `mail-role-email`). Issue: #105
[ALP-22] [SPEC-008 W1] Role-mail identity spec.
Live chilly.red parked/deprecated, dry-run ON, no secrets/PII in this file.

## Role map (acceptance source: specs/004-user-stories.md US-C06/US-X03,
## specs/008-product-wave1-2.md Wave 1)

| Mail type | From | Reply-To | Test |
|---|---|---|---|
| Email-code login/register | accounts@chilly.red | support@chilly.red | T-INT-C06, T-SEC-C06 |
| Order / QR delivery | orders@chilly.red | support@chilly.red | T-INT-C07 |
| Support replies | support@chilly.red | support@chilly.red | T-INT-X03 |
| Partner/reseller | partners@chilly.red | partners@chilly.red | T-INT-X03 |
| Offers/marketing | gated — no send until DKIM/SPF/DMARC aligned | support@chilly.red | T-INT-X03 |

Rules: no personal email address displayed anywhere on chilly.red or
tandavcloud.com; role addresses only (support, contact, admin, orders,
billing, partners, noreply, privacy). Email code expires and is
rate-limited (expiry + rate limit are part of T-INT-C06 acceptance).

## Verified state 2026-12-19 (repo search, chilly-red-test checkout)

- Spec exists: `specs/004-user-stories.md` US-C06 AC1 and US-X03 AC1;
  `specs/008-product-wave1-2.md` Wave 1 row "Role-mail identity";
  `docs/WAVE1-2-ASSIGNMENTS-STATUS.md` row 24 (status: Queued Wave 1,
  blocker noted then: "DKIM proof").
- NO implementation found: no `wp_mail_from` / Reply-To filter code in
  `wp-content/`, `tests/` or `scripts/`; no `chilly-mail-identity`
  plugin directory in the repo.
- NO tests found: `T-INT-C06` / `T-INT-X03` appear only in spec/status
  docs, not under `tests/`. Failing-test-first step has not happened.
- Role addresses appear in theme/plugin display strings
  (`wp-content/themes/chilly-premium/patterns/footer.php`,
  `wp-content/plugins/chilly-premium-ui/...`) — display only, not
  sending identity.

## DKIM/SPF/DMARC state

- Recorded 2026-12-18 (operator memory): Cloudflare active on all four
  domains (blackbyte.net, chilly.red, tandavcloud.com, techxchange.dev)
  with SPF/DMARC set; DKIM records match DirectAdmin on all four
  domains (enabled/corrected 2026-12-18).
- NOT re-verified 2026-12-19: DNS TXT queries from the agent sandbox
  return REFUSED, so current SPF/DMARC/DKIM records are unknown from
  here. Re-check from an unrestricted resolver before any marketing
  send (US-X03 gate) and record selector names (never key material).

## Gap / next step (not Done)

1. backend/plugin-build: add failing tests T-INT-C06/T-INT-X03 first,
   then implement From/Reply-To per role map in a modular
   `chilly-mail-identity` plugin (native WP `wp_mail_from` /
   `wp_mail_from_name` filters + Reply-To header per mail type).
2. qa-playwright: validate on staging test.blackbyte.net only —
   login-code mail From/Reply-To, code expiry + rate limit, no
   personal email displayed. No live changes, dry-run ON.
3. cicd-devsecops or coordinator: re-verify SPF/DMARC/DKIM from an
   unrestricted resolver and record the result on #105.

Agent: support-chatbot

## Defect fix 2026-12-19 (defect-hunter VERDICT FAIL 7864280543)

- String/array-embedded-newline `wp_mail` headers are normalized to
  single lines before parsing in both the marketing gate
  (`pre_wp_mail`) and the identity filter (`wp_mail`); any marketing
  tag among duplicates gates the send.
- Unknown mail type or untagged mail fails closed to the support@
  role identity; only an exact known-role From is kept (substring and
  display-name lookalikes do not count), and Reply-To is always a
  role address.
- `tests/backend/test_mail_identity_t_int_c06_x03.py` now executes the
  plugin behaviorally under PHP (string/CRLF/embedded-newline headers,
  duplicate tags, unknown type, personal From/Reply-To, role spoofs);
  missing PHP or a missing login plugin fails loudly, never silently.
