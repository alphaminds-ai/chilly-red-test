# DevSecOps evolution
Central source: private alphaminds-ai/chilly-red-test. Live parked, dry-run ON.
## Assembly line additions
| Practice | Station | Owner | Evidence |
|---|---|---|---|
| Trunk-based development | Build | cicd-devsecops | branch age, small PR, auto-merge green only |
| Policy as code | Quality/Security | pentest-security | scripts/policy_gate.py in CI |
| Supply-chain provenance | Platform | cicd-devsecops | SBOM, SHA256SUMS, attestation verify |
| Platform self-service | Control/Platform | coordinator | catalogue below, one command per task |
| Production observability | Operate | cicd-devsecops | synthetic availability/latency/error, alert owner |
| DORA metrics | Control | notion-linear | weekly lead time, deploy frequency, failure rate, recovery |
## Platform self-service catalogue
- Status: GitHub CLI issue-summary + runs; evidence dashboard snapshot.
- Defect: duplicate fingerprint check, then issue-create with agent/priority labels.
- Dashboard sync: refresh every 10 minutes, stale >30 minutes is a defect.
- Rollback drill: staging previous artifact, smoke, evidence; live needs Sohail approval.
## Guardrails
No public Pages, no live deploy, no dry-run off, no secrets in docs/logs, unknown metrics labelled unknown.
