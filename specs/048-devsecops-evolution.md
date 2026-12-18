# SPEC-048 DevSecOps evolution in assembly line
Issue: #205. Sohail approved 2026-12-18. Live parked, dry-run ON, private docs.
## Outcome
Keep pull assembly line (SPEC-043/044/047) and add: trunk-based development, policy as code, supply-chain provenance, platform self-service, production observability, DORA metrics.
## Acceptance
- Given a change, when it is built, then branch age <=4h, small PR to main, auto-merge only green required checks + QA/Security evidence.
- Given policy, when CI runs, then scripts/policy_gate.py blocks live deploy without approval, dry-run off, public Pages, secrets in docs, unpinned actions.
- Given a release, when artifacts are built, then SBOM, SHA256SUMS and provenance attestation are produced and verified before staging promotion.
- Given an agent, when it needs a standard task, then platform self-service catalogue lists command, owner, guardrail and evidence.
- Given staging/production, when health is checked, then observability checks record availability, latency, errors and alert owner without personal data.
- Given delivery, when measured weekly, then DORA lead time, deployment frequency, change failure rate and recovery time are reported from GitHub evidence, unknown labelled unknown.
## First slices
1. This spec + docs/DEVSECOPS-EVOLUTION.md + policy/DORA gates + wired test.
2. Required Security checks + provenance attestation verification in release workflow.
3. Platform catalogue commands for status, defect filing, dashboard sync, rollback drill.
4. Observability synthetic checks and alert routing; production only after Sohail live approval.
