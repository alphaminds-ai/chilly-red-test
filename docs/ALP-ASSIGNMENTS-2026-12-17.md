# ALP Assignment Matrix — 2026-12-17 (test only)

Project: Linear P-ALP-1 "Chilly test.blackbyte Wave 1-2"
(https://linear.app/alphaminds/project/chilly-testblackbyte-wave-1-2-1b175eb65b28),
team AlphaMinds (ALP). Coordinator + notion-linear assignment pass,
2026-12-17 ~18:02-18:10 Asia/Dubai.

Guardrails (binding): staging test.blackbyte.net only; live chilly.red
parked/deprecated, no live changes; provisioning dry-run ON, no paid
order/spend; no secrets/tokens/passwords/full ICCID-IMSI/PII/supplier keys
in Linear/Notion/Git/chat/logs; single owner per issue/file, stay in lane,
cross-lane handoff via Coordinator + Linear; Done only after CI + QA
validated on staging.

Labels: `agent:<slug>` applied to every issue below. New labels created
this pass: `agent:qa-playwright`, `agent:supplier-api`, `agent:analytics`
(existing: plugin-build, theme-build, cicd-devsecops, pentest-security,
product, notion-linear, etc.). An assignment comment was posted on each
issue ALP-5..ALP-12.

| Issue | Title | Owner (label) | Validator / support | Linear status (verified 2026-12-17) | Next step / blocker |
|---|---|---|---|---|---|
| [ALP-5](https://linear.app/alphaminds/issue/ALP-5/plugin-build-fix-intermittent-empty-checkout-session) | [plugin-build] Fix intermittent empty checkout session | `agent:plugin-build` | qa-playwright | Todo | Earlier duplicate of ALP-11; ALP-11 is canonical, no parallel fix. Coordinator to confirm duplicate closure. |
| [ALP-6](https://linear.app/alphaminds/issue/ALP-6/theme-build-fix-my-esimsreseller-soft-404-and-search-redirect) | [theme-build] Fix My eSIMs/reseller soft-404 and search redirect | `agent:theme-build` | qa-playwright | Todo | Theme route/search-redirect lane only; plugin route guards owned via ALP-12. |
| [ALP-7](https://linear.app/alphaminds/issue/ALP-7/cicd-devsecops-fix-semgrep-and-get-actions-green) | [cicd-devsecops] Fix Semgrep and get Actions green | `agent:cicd-devsecops` | pentest-security + browser-github | In Progress | Semgrep triage done locally, 0 findings (docs/SEMGREP-TRIAGE-2026-12-17.md, commit 5e9021e); browser-github to sync security.yml (MCP 403 workflows) and verify Actions green. Related canonical: ALP-13 (SPEC-008 G3). |
| [ALP-8](https://linear.app/alphaminds/issue/ALP-8/qa-playwright-rerun-full-98-matrix-logged-in-checkout) | [qa-playwright] Rerun full 98 matrix logged-in checkout | `agent:qa-playwright` | coordinator | Todo | Queued after ALP-11/12 fixes land on staging; mobile/desktop, light/dark, defect-list evidence. |
| [ALP-9](https://linear.app/alphaminds/issue/ALP-9/supplier-api-multibyte-rate-sheet-and-quadcell-mapping) | [supplier-api] Multibyte rate sheet and Quadcell mapping | `agent:supplier-api` (+ `agent:product` scope) | finance-billing | In Review | SPEC-010 + blank intake template/validator landed (commit d0fedff). Blocked: Multibyte rate sheet/apiToken/Rate Plan ID/endpoint, Quadcell codes+wholesale export, Sohail margin rule + publish approval. No invented/published prices. |
| [ALP-10](https://linear.app/alphaminds/issue/ALP-10/analytics-ga4-gtm-pixel-search-console-ids) | [analytics] GA4 GTM Pixel Search Console IDs | `agent:analytics` (+ `agent:product` KPIs) | coordinator | In Review | SPEC-011 + disabled blank-ID config/consent/event taxonomy landed (commit d0fedff). Blocked on Sohail: GA4/GTM/Pixel/Search Console values + consent copy approval. No tag enabled, no IDs invented. |
| [ALP-11](https://linear.app/alphaminds/issue/ALP-11/spec-008-g1us-c04-fix-intermittent-empty-checkout-gemini-001) | [SPEC-008 G1][US-C04] Fix intermittent empty checkout (Gemini 001) | `agent:plugin-build` | qa-playwright | In Progress | Canonical G1. Acceptance T-E2E-C04: add to cart, refresh 10x, checkout item+total persist 100%, never empty 0.00. |
| [ALP-12](https://linear.app/alphaminds/issue/ALP-12/spec-008-g2us-c08-fix-my-esimsreseller-soft-404-gemini-002) | [SPEC-008 G2][US-C08] Fix My eSIMs/reseller soft-404 (Gemini 002) | `agent:plugin-build` | qa-playwright + pentest-security | In Progress | Canonical G2. Acceptance T-E2E-C08 logged-in /my-esims/ 200 own data; T-SEC-C08 cross-customer denied, masked ICCID only. |

## Notes

- ALP-13..ALP-20 (SPEC-008 G3/W1/W2, incident rules) exist in the same
  project and were out of scope for this pass; ALP-7 overlaps ALP-13.
- Duplicate handling (ALP-5 vs ALP-11, ALP-6 vs ALP-12) needs Coordinator/
  Sohail confirmation before closing anything; nothing was closed here.
- Notion mirror: "Chilly test.blackbyte.net — progress & pending"
  (search-before-create; updated by comment, no duplicate page).
- Dashboards: chilly-agent-working-dashboard (updateAgent) and
  chilly-linear-notion-dashboard (refreshSnapshot/saveSnapshot) values
  prepared by notion-linear+coordinator for parent to apply.

Agent: notion-linear
Agent: coordinator
