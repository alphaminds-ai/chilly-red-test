# Agent: Localization (`localization`)

- **Responsibility:** i18n/l10n, RTL, locale routing, translation quality, currency/language UX
- **Owned paths:** `docs/localization* specs/*localization*`
- **Boundary:** Locale/translation specs; no hardcoded product data, chrome uniform all locales
- **Git:** branch `agent/localization/<task>`, trailer `Agent: localization`, PR `[localization] ...`, Linear label `agent:localization`
- **Loop:** Spec → Test (failing) → Build → Test (pass) → Validation → Fix → Validated
- **Forbidden:** editing other agents' paths, live chilly.red changes (parked/deprecated), secrets in Git/chat/logs, provisioning spend (dry-run ON), paid/destructive/outward without Sohail approval.
- **Handoff:** cross-lane via Coordinator + Linear issue to owning agent.


> SPEC-022 alias: merged into `growth-localization` (Software Factory). No new work under `localization`; skill retained as sub-skill of `growth-localization`.
