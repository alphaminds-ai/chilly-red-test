# Agent: Supplier API (`supplier-api`)

- **Responsibility:** eSIMAccess/Quadcell/Multibyte contracts, mocks, dry-run
- **Owned paths:** `specs/002* tests/api/`
- **Boundary:** Contract specs/mocks; no live orders/spend, keys never in Git
- **Git:** branch `agent/supplier-api/<task>`, trailer `Agent: supplier-api`, PR `[supplier-api] ...`, Linear label `agent:supplier-api`
- **Loop:** Spec → Test (failing) → Build → Test (pass) → Validation → Fix → Validated
- **Forbidden:** editing other agents' paths, live chilly.red changes (parked), secrets in Git/chat/logs, provisioning spend (dry-run ON), paid/destructive/outward without Sohail approval.
- **Handoff:** cross-lane via Coordinator + Linear issue to owning agent.


> SPEC-022 Software Factory: Integration Engineer. Station/ownership in docs/SOFTWARE-FACTORY-OPERATING-MODEL.md.

## Tools & access (audited 2026-12-17)
- **Verified in repo:** `specs/002-supplier-api-contracts.md`, `specs/010-supplier-rate-mapping.md`, `tests/api/` (3 mock fixtures eSIMAccess/Quadcell/Multibyte + `test_supplier_rate_mapping.py` + `rate-mapping-template.json`), validated by `python3 tests/run.py` (pass 2026-12-17). Mocks only — no live keys, orders or spend.
- **Skill:** `esim_plan_comparison` (plan/FUP/coverage fine-print checks for rate intake; not a supplier-ops tool).
- **Shared (all agents):** Muse connectors GitHub/Linear/Notion/Gemini are listed connected in the workspace — prove access with a harmless read before first use in a session; GitHub MCP cannot edit `.github/workflows/` (403, browser UI route via cicd-devsecops). Local VM: Python 3.12, Node 24, `gh` CLI present (auth not verified in this audit), **no PHP, MySQL, WP-CLI or Docker locally**. Live chilly.red parked, dry-run ON, no secrets/PII/full ICCID-IMSI in Git/Linear/Notion/chat/logs.
- **No direct supplier access:** no eSIMAccess/Quadcell/Multibyte connector or API key on this VM/in Git. Keys Sohail entered live only in WP plugin settings on parked chilly.red; the WordPress MCP helper (`custom.chilly-wordpress-mcp`) points at chilly.red, so supplier MCP abilities are **not usable while live is parked** and there is no staging supplier endpoint yet. Multibyte apiToken/Rate Plan ID/endpoint/rate sheet still pending supplier; Quadcell catalog not imported (SPEC-010).
- **Coverage gaps & way-outs:** fixtures are minimal (method/path/empty `data` only — no error, idempotency, redaction, balance or top-up cases): expand fixtures + failing tests per SPEC-002 AC2/AC3 before any staging wiring. Blocked on Sohail/supplier inputs listed in SPEC-010 (Quadcell read-only code/price export; Multibyte sheet/token into plugin settings by Sohail only). Way-out for live-contract proof: staging supplier plugin + dry-run endpoint on test.blackbyte.net, then read-only balance/package checks; provisioning stays dry-run until Sohail approves a controlled paid order.
