# ADR-158: Modular plugin extraction from the chilly-premium-ui monolith

Status: Proposed — for product + qa-playwright validation (issue #158, ALP-75)
Owner: architect | Date: 2026-12-19 | Repo: alphaminds-ai/chilly-red-test
Guardrails: live chilly.red parked, provisioning dry-run ON, staging first,
no merge without validator verdicts and green required checks.

## Context (evidence, with unknowns stated)

- Issue #158 records the 2026-12-17 gap analysis: High46 needs 17 modular
  plugin surfaces; the test repo then held 1 plugin (`chilly-premium-ui`)
  plus the theme. Missing entirely: `chilly-chatbot-support`,
  `chilly-usage-analytics`, `chilly-core`. Extract/split candidates:
  provisioning, reseller, catalog, security-auth, admin-ops, supplier-core,
  payments, backup, esimaccess/quadcell/multibyte adapters, mcp-abilities,
  customer-dashboard.
- Architect verdict 2026-12-18 (comment 7841385570): FAIL/NOT READY,
  extraction not started; US-007 install-wizard landed inside the monolith
  (`chilly-premium-ui/includes`), so the gap was unchanged. The local mirror
  is stale and must not be used as main evidence.
- Verified 2026-12-19 by architect: `docs/ARCHITECT-PLUGIN-GAP-ANALYSIS-2026-12-17.md`
  returns 404 on main, so the referenced analysis is not in the repo today.
  This ADR is the in-repo decision record; it does not re-assert a fresh
  main inventory. First build slice must re-verify main inventory before
  moving code (unknown until then).

## Decision

1. **Strangler extraction, one plugin per PR.** No big-bang rewrite and no
   new feature code inside `chilly-premium-ui` except defect fixes. Each
   extraction is behaviour-preserving first; behaviour changes are separate
   stories with their own spec.
2. **Order** (defects/CI gate first, build WIP ≤3, design ≤2):
   `chilly-core` (dry-run guard, audit log, feature flags) →
   `chilly-supplier-core` (interface + registry, adapters stubbed) →
   `chilly-esimaccess` adapter (mock/dry-run first) → `chilly-catalog` →
   `chilly-provisioning` → `chilly-security-auth` → payments →
   customer-dashboard → usage-analytics → admin-ops → chatbot-support →
   reseller (staging-only) → mcp-abilities/backup-ops → P1 surfaces.
   Quadcell/Multibyte adapters stay gated until price/QR/rate-sheet are
   confirmed; no sellable surface without confirmed supplier terms.
3. **Native WordPress/WooCommerce first.** Products, cart, checkout, orders,
   coupons, My Account, users/roles, REST and block theme stay native.
   A custom plugin exists only for a named gap, one feature per plugin,
   no duplicated UI/code, nothing product-related hardcoded (homepage,
   destinations, search and prices derive from published Woo products).
4. **Contracts before code.** Each plugin ships: spec (template
   `specs/000-template.md`), failing test wired into the test runner before
   the move, capability/ownership checks on every entry point, and a
   documented public interface (hooks/REST) so other plugins never reach
   into its internals. Supplier access remains super-admin only;
   resellers/customers/affiliates get frontend dashboards, never wp-admin
   and never direct supplier access.
5. **Secrets and money stay fail-closed.** No secret values in repo, issues,
   logs or workflows (public repo). Provisioning stays dry-run until Sohail
   approves a controlled paid order. Payment webhooks/IPN fail closed.

## Alternatives rejected

- **Keep growing the monolith**: rejected — US-007 already proved features
  land unextracted, CI/QA cannot prove surfaces independently, and defect
  blast radius covers the whole store.
- **Big-bang rewrite into 17 plugins at once**: rejected — violates WIP
  caps, unreviewable, and legacy staging code is not confirmed as the
  source of truth; copying from live is prohibited (live parked).
- **Buy freemium plugins for gaps**: rejected as default — build own per
  standing rule; any paid plugin needs cost stated and Sohail approval.

## Acceptance criteria (validators: product + qa-playwright)

- AC1 Product: order in Decision §2 matches High46 value/risk, or product
  records the reprioritisation on #158 before slice 1 starts.
- AC2 Product: monolith freeze (§1) is acceptable; defect-fix exception is
  the only carve-out.
- AC3 QA: per-plugin gate is sufficient — spec + failing test first, CI
  green, Playwright CLI visual+functional at mobile and desktop widths,
  light and dark, hard-refreshed, on staging before Done.
- AC4 QA: slice 1 (`chilly-core`) acceptance is testable as: dry-run guard
  blocks provisioning calls, audit entries are written and redacted,
  feature flags default off, and disabling the plugin restores prior
  behaviour (rollback by deactivation, no data migration in slice 1).
- AC5 Both: unknowns above (fresh main inventory, legacy source of truth)
  are resolved in slice 1 evidence, not assumed.

## Risks

- Extraction without a confirmed legacy source re-creates behaviour wrongly;
  mitigate by re-verifying main + staging inventory in slice 1 and
  extract-as-is before any change.
- Shared helpers in the monolith create hidden coupling; mitigate by moving
  shared code to `chilly-core` first and banning cross-plugin internal calls.
- Quota/CI cost of many small PRs; mitigate with quota-safe CLI use and
  one plugin per PR inside existing caps.

## Rollback

This ADR is documentation only. Each extraction PR must be revertible by
deactivating the new plugin and re-enabling the monolith path until its
validator verdict passes; no database migration in an extraction PR.
