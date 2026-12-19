# Support chatbot help intents (issue #108, SPEC-008 Wave 2)

Status: spec/intents only. No chatbot code, no supplier writes, staging only,
live parked, provisioning dry-run ON. Builder: plugin-build (alerts, ALP-18).
Validator: qa-playwright. Source: `specs/008-product-wave1-2.md` alerts row
(T-INT-C09, T-API-C09).

## Rules for every intent

- Ownership first: account-specific answers (usage, expiry, orders, top-up
  eligibility) only for a logged-in customer, and only about eSIMs/orders
  owned by that account. If the customer names another customer's order or
  eSIM, refuse without confirming it exists; never reveal another customer's
  data. Identifiers shown masked (last 4 only), never a full ICCID/IMSI/QR.
- Honest state: if usage/expiry data is unknown or stale, say so plainly with
  the last-updated time; never invent a balance, speed, coverage, or date.
  "Unlimited" answers must state the fair use throttle and speed cap behind
  it when the plan has one.
- Never ask for a password, one-time code, card detail, or full QR/activation
  code in chat. Direct the customer to the logged-in dashboard instead.
- No supplier write (provision, top-up, cancel, refund, plan change) from
  chat without explicit confirmation of the exact action, price, and plan,
  and never while dry-run is on. Read-only supplier lookups only, through the
  customer's own dashboard scope; resellers/customers get no direct supplier
  access.
- Human handoff: any intent the bot cannot resolve, any complaint, refund,
  payment dispute, or two failed attempts in one session offers human handoff
  immediately: create a ticket to support@ with the transcript summary,
  account (masked), intent, and what was already tried; tell the customer
  the ticket reference and that a human will reply by email. Never promise a
  response time that is not published.

## Intent: install / activation

Triggers: "install", "activate", "QR not scanning", "no signal after install".
Answer: step-by-step for iOS and Android (Settings > add eSIM > scan QR),
manual activation fallback (enter SM-DP+ address and activation code from the
logged-in order page, never pasted into chat), enable data roaming for the
eSIM line, select the eSIM for mobile data, restart, then check the APN only
if the plan page states one. Warn: do not delete the eSIM profile to retry;
deleting can require a paid reissue. If still no service after the checklist,
human handoff with device model, OS version, and destination country.

## Intent: usage / fair use (FUP)

Triggers: "how much data left", "slow", "throttled", "speed".
Answer (ownership-checked): data used/remaining, validity end, and whether
the fair use throttle is active, with the throttled speed cap stated (for
example "512 Kbps after the high-speed allowance"). Explain hotspot limits
if the plan states them. Unknown or stale usage is labelled as such, never
presented as live. Offer the compatible top-up intent when usage is high.

## Intent: usage and expiry alerts (80/95/100%)

The chatbot explains and lets the customer manage the alerts that
plugin-build sends (T-INT-C09): one alert per threshold at 80%, 95%, and
100% of the high-speed allowance, plus expiry alerts at 48h and 24h before
validity ends (50% and 2h-before-expiry stay P1, not promised). Alerts come
from the orders@ role identity. Chat answers: which thresholds exist, when
the next alert would fire for this eSIM, and how to opt out per channel.
The bot never sends an alert itself and never duplicates a threshold alert.

## Intent: compatible top-up

Triggers: "top up", "more data", "extend".
Answer (ownership-checked): only a compatible top-up for the same plan family
(supplier profile) is offered (T-API-C09); incompatible plans are
explained, not sold. The top-up path must be reachable with no data left
(lightweight page, works on the throttled connection). Show price, added
data, and whether validity extends or restarts, before any confirmation.
Checkout happens in the store, not in chat; no supplier write from chat
without explicit confirmation, and none at all while dry-run is on.

## Intent: human handoff / everything else

Refunds, payment failures, wrong plan bought, suspected fraud, accessibility
needs, or anything outside the intents above: human handoff per the rules
section. The bot states clearly it is an automated assistant.

## Acceptance mapping

| Acceptance (issue #108) | Covered by |
|---|---|
| Install intent | Install / activation |
| Usage/FUP intent | Usage / fair use |
| 80/95/100% + expiry alerts | Alerts intent, T-INT-C09 |
| Compatible top-up | Top-up intent, T-API-C09 |
| Ownership-checked answers | Rules for every intent |
| Human handoff | Rules + handoff intent |
| No supplier writes without confirmation | Rules; dry-run blocks all writes |

Not Done: builder implementation (plugin-build), staging proof with a test
account (own eSIM answered, another customer's refused, masked identifiers),
alert firing proof, and qa-playwright/pentest-security/defect-hunter verdicts
at the exact head.
