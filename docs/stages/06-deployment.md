# Stage 06 Deployment & Release (SPEC-059)

Owner: cicd-devsecops. Agents: `cicd-devsecops` (owner), `wordpress-platform`, `qa-playwright` smoke, `pentest-security` gate.
Index: `docs/SEVEN-STAGE-ASSEMBLY-LINE.md`. Live parked, dry-run ON.
Gemini retired/removed (2026-12-18, supersedes SPEC-056 dormant) — never owner/validator/next owner here.

## Purpose
Release only validated artifacts through deterministic CI/CD; staging automatic, live only after Sohail approval.

## Trigger
Stage 05 PASS verdicts + all required checks green + no conflicts.

## Agent execution
GitHub Actions deterministic pipeline: build, lint, secret scan, tests, zip + SHA256SUMS/SBOM, FTPS deploy to staging test.blackbyte.net, smoke + Playwright check, rollback by redeploying previous artifact/tag on failure. Provisioning dry-run stays ON; live chilly.red parked — no live deploy, no auto-merge to live, ever.

## Inputs
Validated artifact identity: issue, commit SHA, PR, version, checksum, evidence links, owner, validators.

## Outputs
Release tag & changelog entry (`CHANGELOG.md` updated every release, version bumped).

## Versioned artifact
Release tag & changelog entry (`CHANGELOG.md` updated every release, version bumped).

## Entry gate
Validated artifact identity: issue, commit SHA, PR, version, checksum, evidence links, owner, validators.

## Exit gate
Staging deploy + smoke PASS; release queue cap 2; live gate = explicit Sohail approval + backup + rollback artifact ready (not met while live is parked).

## SLA
Release queue cap 2; ACK ≤15m; smoke verdict ≤1h; dashboard refresh ≤10m.

## Evidence
Actions run ID, tag, changelog commit, smoke report, rollback artifact reference. Unknown = unknown; no claim without a link/path/run ID.

## Handoff (all stages, SPEC-055 pull wiring)
Finisher, same turn the job is done: set status + next-owner agent labels,
post HANDOFF comment (handoff_at, next owners, pickup-ACK due +15m, verdict
due +1h), release lease, spawn/notify next owners — never wait for
tracker/coordinator. Receiver ACKs immediately (`ACK <agent> <time
Asia/Dubai> lease-30m` + heartbeat lease), updates ≤30m, verdict PASS/FAIL
+ evidence ≤1h. Blocked >30m escalates to Coordinator + Architect.
Gemini is retired/removed (2026-12-18, supersedes SPEC-056 dormant): never a next owner, validator, or escalation.
Live parked, dry-run ON.

## References
`docs/CICD.md`, `docs/RELEASE.md`, `docs/OWASP-DEVSECOPS-CHECKLIST.md`, `docs/FACTORY-SLA.md`.
