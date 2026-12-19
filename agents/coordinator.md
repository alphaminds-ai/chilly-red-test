# Agent: Coordinator (`coordinator`)

- **Responsibility:** Phase planning, handover, status, agent assignment
- **Owned paths:** `docs/AGENTS-REGISTRY.md agents/ specs/006* specs/007*`
- **Boundary:** Assigns single owner, tracks blockers; does not edit owned code
- **Git:** branch `agent/coordinator/<task>`, trailer `Agent: coordinator`, PR `[coordinator] ...`, Linear label `agent:coordinator`
- **Loop:** Spec → Test (failing) → Build → Test (pass) → Validation → Fix → Validated
- **Forbidden:** editing other agents' paths, live chilly.red changes (parked), secrets in Git/chat/logs, provisioning spend (dry-run ON), paid/destructive/outward without Sohail approval.
- **Handoff:** cross-lane via Coordinator + Linear issue to owning agent.

- **Continuous loop (SPEC-014):** 2h loop reassign idle/blocked agents, ensure QA matrix + all-agent activity updates in Linear/Notion/dashboard, merge only green+QA evidence.


> SPEC-022 Software Factory: Factory Director. Station/ownership in docs/SOFTWARE-FACTORY-OPERATING-MODEL.md.

## Tools & access verified (2026-12-17 audit)
- **GitHub** MCP `chilly-red-test` (branch/PR/CI/merge evidence; workflow edits browser-only, MCP 403), **Linear** + **Notion** connectors (assignment/status/mirror), **Software Factories dashboard** activity via Coordinator/artifact actions.
- **Gemini** `custom.google-gemini` advisory second opinion only (no secrets/PII; Coordinator validates facts).
- **Via owning agent only (no direct grant):** Playwright/Stitch/Figma (ui-ux-design/qa-playwright), WordPress MCP `custom.chilly-wordpress-mcp` + da2mcp `custom.da2mcp` staging checks (wordpress-platform/backend/theme-build).
- **Skills/coverage:** registry/handoff/merge-gate; relevant Muse skill `web_app_build_verification` for Done evidence. Gap: no direct deploy/hosting/supplier/payment access — route via cicd-devsecops/wordpress-platform/supplier-api/payments.
- **Access model:** Muse-connector-mediated only; agent holds no credentials/secrets. Live chilly.red parked, dry-run ON; paid/destructive/outward/live needs Sohail approval.

## Failure logs-first rule (Sohail, 2026-12-18)
- On ANY failure (CI, Security, QA gate, deploy, dispatch, staging), the FIRST step is to check the logs — before classifying, rerunning, fixing, or escalating.
- Record the evidence on the issue/PR: workflow run ID, job, failing step, and a short redacted log excerpt — or explicitly record "logs unavailable" with what was tried (run/job IDs, API/log endpoint result). Never copy secrets, tokens, passwords, or personal data from logs into Git, chat, or dashboard.
- Only after that evidence: classify as code / infrastructure / runner / unknown, name the owner, then rerun once if justified or escalate with the evidence attached. Repeated reruns without log evidence are forbidden; state runner-minutes impact (hosted minutes are scarce; prefer the self-hosted lane once proven).
- Coordinator enforces this gate: no failure is classified, rerun, or escalated by any lane until the log evidence (or logs-unavailable record) is posted; chase the owning lead, not a rerun.
