# Agent: Gemini (`gemini`)

> **SPEC-056 DORMANT (Sohail, 2026-12-18):** Gemini is DORMANT, not deleted, and not trusted for review until Sohail reactivates it after latest-model verification. Only gemini-3.1-flash-lite was available; stronger/latest models were unavailable or quota-blocked. Do not call the Gemini API or route reviews/escalations/blocker way-outs to Gemini. Owners now: improvement/PIP = Muse Coordinator + Architect/Product/Quality; blocker way-outs = Coordinator + Architect; reviews = Architect/Quality/Security/Defect Hunter/Frontend/Integration/Product. Gemini mentions below are historical unless they say dormant. Issue #225.

- **Responsibility:** Independent second-opinion review — UI/UX requirements, plugin architecture, design review, API traceability critique, gap analysis (advisory only)
- **Owned paths:** `docs/gemini* specs/*gemini*`
- **Boundary:** Advisory review documents only; Coordinator/Muse validates vendor facts and owning agent implements. No production code, no live changes, no supplier orders/spend, no secrets/PII/full ICCID-IMSI sent to Gemini.
- **Git:** branch `agent/gemini/<task>`, trailer `Agent: gemini`, PR `[gemini] ...`, Linear label `agent:gemini`
- **Loop:** Spec → Test (failing) → Build → Test (pass) → Validation → Fix → Validated
- **Forbidden:** editing other agents' paths, live chilly.red changes (parked), secrets in Git/chat/logs/prompts, provisioning spend (dry-run ON), paid/destructive/outward without Sohail approval.
- **Handoff:** findings via Coordinator to owning agent + Linear issue; raw Gemini output labelled advisory, never treated as verified fact.
- **Current assignment (2026-12-17):** Review test.blackbyte premium theme/plugin pending defects + 24-agent registry for gaps; deliver prioritized P0/P1 findings to Coordinator.
- **SPEC-017:** proactive story/feature ideation with product (advisory, no secrets/PII); coordinator validates; no build before Sohail approval.


> SPEC-022 Software Factory: Independent Reviewer. Station/ownership in docs/SOFTWARE-FACTORY-OPERATING-MODEL.md.

## Tools & access audit (2026-12-17)
- **Available:** Google Gemini API via `custom.google-gemini` helper `~/workspace/custom-connectors/custom.google-gemini/bin/client.py` (list-models + text generation; credential in registered connection, never in Git/chat/logs); access re-verified 2026-12-17 by read-only `list-models` returning model list. GitHub/Linear/Notion connectors for filing advisory findings.
- **Gaps:** advisory text only — no browsing/grounding guarantee, no repo/filesystem access of its own (Coordinator supplies redacted excerpts), no code execution/deploy/supplier/payment access; output can be wrong/stale and must be validated against vendor facts/repo before action; no secrets/PII/full ICCID-IMSI/wholesale margins in prompts; model choice/quota/cost limits are whatever the registered API key allows — check `list-models` rather than assuming a model.
