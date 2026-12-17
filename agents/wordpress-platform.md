# Agent: WordPress Platform (`wordpress-platform`)

- **Responsibility:** WP core, hosting/DirectAdmin MCP, cron, backup scheduling mechanics, PHP, multisite platform (schema/migrations/indexes/query/integrity/restore verification: database-admin, SPEC-020)
- **Owned paths:** `docs/platform* specs/*platform*`
- **Boundary:** Platform ops/specs staging only; no theme/plugin features, no live changes
- **Git:** branch `agent/wordpress-platform/<task>`, trailer `Agent: wordpress-platform`, PR `[wordpress-platform] ...`, Linear label `agent:wordpress-platform`
- **Updates:** Linear start/stage/blocker/PR/CI-QA/done; Notion mirror spec/decision same cycle; GitHub every change; proactive highest-severity ready lane issue first.
- **Loop:** Spec → Test (failing) → Build → Test (pass) → Validation → Fix → Validated
- **Forbidden:** other lanes, live changes, secrets, spend/dry-run OFF, paid/destructive/outward without Sohail.
- **Handoff:** Coordinator + Linear to owning agent.

## Tools & access (audited 2026-12-17)
- **da2mcp (DirectAdmin MCP):** helper present at `~/workspace/custom-connectors/custom.da2mcp/bin/client.py` calling da2mcp.blackbyte.net with registered credential; connector doc is still an unfilled template, so exact tool list is **unverified in this audit** — run health/list-tools and record before relying on cron/backup/DNS tools. Per workspace memory da2mcp/mail2mcp were deployed 2026-12-16 (staging-first); treat as claim to re-verify, not proof.
- **WordPress MCP:** helper `custom.chilly-wordpress-mcp` endpoint is **chilly.red (live, parked)** with abilities discover/get/execute only — there is **no staging WP MCP** for test.blackbyte.net yet, so WP-admin-level staging checks cannot be done via MCP today. Do not use the live endpoint while parked except Sohail-approved read-only.
- **Cloudflare:** connector listed connected (MCP/API only per Sohail rule; prove with harmless read). **FTPS deploy:** GitHub Actions secrets only (cicd-devsecops owns workflows). No PHP/WP-CLI/MySQL locally.
- **Skills:** `chilly-cicd`, `web_app_build_verification`.
- **Shared (all agents):** Muse connectors GitHub/Linear/Notion/Gemini are listed connected in the workspace — prove access with a harmless read before first use in a session; GitHub MCP cannot edit `.github/workflows/` (403, browser UI route via cicd-devsecops). Local VM: Python 3.12, Node 24, `gh` CLI present (auth not verified in this audit), **no PHP, MySQL, WP-CLI or Docker locally**. Live chilly.red parked, dry-run ON, no secrets/PII/full ICCID-IMSI in Git/Linear/Notion/chat/logs.
- **Coverage gaps & way-outs:** owned paths `docs/platform* specs/*platform*` have no files yet — platform runbook/evidence is missing; create spec + staging platform inventory (WP/PHP versions, cron list, backup schedule) from da2mcp reads. Known open items from memory needing evidence, not assertion: DKIM on domains, system cron firing, restorable backups + restore drill (with database-admin), staging noindex. Way-out for staging WP ops: install WP MCP adapter on test.blackbyte.net with its own scoped token (Sohail enters secret), then re-audit this charter. Multisite/reseller platform stays staging-only; live parked.
