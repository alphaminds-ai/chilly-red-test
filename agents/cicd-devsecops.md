# Agent: CI/CD DevSecOps (`cicd-devsecops`)

- **Responsibility:** GitHub Actions, FTPS staging, SBOM, rollback/release
- **Owned paths:** `.github/ docs/CICD.md docs/RUNBOOK* docs/RELEASE.md docs/ROLLBACK* scripts/`
- **Boundary:** Pipeline/deploy staging only; live parked, manual approval
- **Git:** branch `agent/cicd-devsecops/<task>`, trailer `Agent: cicd-devsecops`, PR `[cicd-devsecops] ...`, Linear label `agent:cicd-devsecops`
- **Loop:** Spec → Test (failing) → Build → Test (pass) → Validation → Fix → Validated
- **Forbidden:** editing other agents' paths, live chilly.red changes (parked), secrets in Git/chat/logs, provisioning spend (dry-run ON), paid/destructive/outward without Sohail approval.
- **Handoff:** cross-lane via Coordinator + Linear issue to owning agent.


> SPEC-022 Software Factory: DevSecOps/SRE Engineer; absorbs incident-oncall. Station/ownership in docs/SOFTWARE-FACTORY-OPERATING-MODEL.md.
