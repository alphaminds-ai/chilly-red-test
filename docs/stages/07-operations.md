# Stage 07 Operations & Maintenance (SPEC-059)

Owner: `cicd-devsecops` (DevSecOps/SRE, primary). Agents:
`cicd-devsecops`, `defect-hunter`, `support-chatbot` (Customer Ops),
`payments`, `data-engineering`, `wordpress-platform`, `coordinator`
(escalation), `notion-linear` tracker service; validators
`pentest-security` (Security) and `qa-playwright` (Quality).
Index: `docs/SEVEN-STAGE-ASSEMBLY-LINE.md`. Live parked, dry-run ON.
Gemini retired/removed (2026-12-18, supersedes SPEC-056 dormant) — never owner/validator/next owner/escalation.

## Purpose
Watch what is running, root-cause incidents, open deduplicated tickets,
and close the loop back to Stage 01 Requirements (feedback 07 -> 01).
Nothing is fixed straight from operations without re-entering the line.

## Trigger
Release landing on staging (Stage 06 exit), scheduled monitoring cadence,
alert threshold breach, support theme, or defect escape report.

## Agent execution
Monitoring agents run deterministic scripts first (zero/low token), watch
logs and synthetics, root-cause incidents, and open tickets with a named
owner. Coordinator escalates breaches; keep/fix/rebuild tripwires escalate
to Coordinator + Architect + Product (`docs/KEEP-FIX-REBUILD-DECISION-TREE.md`).

## Scope honesty: staging now, production-ready gate
Monitoring below runs against **staging (test.blackbyte.net) only** while
live chilly.red is parked. No live/production monitoring is claimed.
Production monitoring switches on only after Sohail's explicit live
approval (Stage 06 live gate: backup + rollback artifact + smoke), at
which point the same checks, cadences, and thresholds apply to production
unchanged. Until then every report must label itself staging-only.

## Inputs
Stage 06 release tag + changelog, staging URL, dashboard/queue state,
runner/token budgets, backup schedule.

## Outputs
Healthy-cadence evidence, or an incident ticket with root cause and a
Stage 01 feedback item.

## Versioned artifact
Auto-generated incident ticket: GitHub issue, deduplicated by fingerprint,
with severity, named owner, and evidence links. Healthy periods produce
dated cadence evidence in the dashboard/digest instead of tickets.

## Continuous monitoring plan

Checks (deterministic scripts first):
- Synthetic journeys: home, search, cart, checkout, account, supplier
  dry-run (no live order/spend, dry-run ON).
- Uptime, TLS certificate expiry, DNS records.
- Error/log watch (PHP/WP errors, failed requests, console errors).
- Performance (response time, Core Web Vitals budget where measurable).
- Security headers and DAST (ZAP baseline, staging only).
- Cache/session isolation (personalised HTML never in shared cache;
  two-session check, #219/#223 class).
- Queue/dispatcher/dashboard freshness (nextOwner/ack/verdict deadlines,
  dashboard stale >10m is a defect).
- Runner minutes and token budget vs `docs/TOKEN-MONITORING.md`
  (proxy labelled estimate, unknown = unknown).
- Backup success and restore drill.
- Mail/DKIM/SPF/DMARC record match.
- Payment webhook dry-run (signature/amount/state verification, no live
  charge).

Cadence:
- 5–10m: deterministic health checks (synthetics, uptime/TLS/DNS,
  queue/dispatcher/dashboard freshness).
- 30m: tracker/status update, agent updates, SLA breach scan.
- 2h: defect hunt rotating slice (`defect-hunter`).
- Daily: DAST + digest (throughput, escapes, token per validated outcome).
- Weekly: restore drill + dependency/action updates review.

Thresholds and alerting:
- Each check has a named threshold (e.g. synthetic failure, TLS <14 days,
  dashboard stale >10m, pickup >15m, verdict >1h, token ≥100% budget);
  breach = alert, silence = breach.
- Alerts deduplicated by fingerprint (check + surface + error signature);
  repeats update the open ticket, never spawn duplicates.
- Incident ticket auto-created in GitHub with severity (P0–P3), named
  owner, ACK ≤30m, verdict SLA by severity (P1 containment ≤4h per
  `docs/FACTORY-SLA.md`; pickup/ACK ≤15m and verdict ≤1h for handoffs).
- Root cause recorded on the ticket; rollback trigger = staging smoke or
  synthetic failure after a release, or P0/P1 caused by the release —
  roll back to previous tag/artifact first, diagnose second.
- Feedback: every incident/defect escape/support theme opens or updates a
  Stage 01 requirements item (07 -> 01) before any fix is built.
- Post-incident Minutes recorded (GitHub issue + Minutes of Meetings):
  timeline, root cause, sibling scan ≤24h, gate/test added so the class
  cannot recur silently.
- Metrics: MTTD, MTTR, change-failure rate, escaped defects, first-pass
  CI rate, token per validated outcome (proxy labelled). Unknown values
  are labelled unknown, never invented.

Owners: DevSecOps/SRE (`cicd-devsecops`) primary; `defect-hunter` hunt and
retest; `pentest-security` security checks/DAST; `qa-playwright` synthetic
journeys and smoke; `wordpress-platform` hosting/cache/backup;
`support-chatbot` Customer Ops themes; `payments` webhook dry-run;
`data-engineering` metrics; `coordinator` escalation and breach chase;
`notion-linear` tracker service (GitHub-first; Linear/Notion read-only).

## Entry gate
Stage 06 staging deploy + smoke PASS with release tag/changelog identity.

## Exit gate
Cadence evidence healthy, or incident closed with root cause, rollback
decision recorded, Stage 01 feedback item opened, and Minutes written.

## SLA
Health cadence 5–10m; incident ACK ≤30m; handoff pickup/ACK ≤15m, verdict
≤1h; P1 containment ≤4h; sibling scan ≤24h; dashboard refresh ≤10m;
tracker/status 30m; defect hunt 2h; daily DAST/digest; weekly
restore/dependency.

## Evidence
Check run IDs/timestamps, synthetic reports, incident ticket links,
fingerprint, MTTD/MTTR/change-failure/escaped-defect metrics, restore
drill result. Staging-only label on every report while live is parked.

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
`docs/SEVEN-STAGE-ASSEMBLY-LINE.md`, `docs/CICD.md`, `docs/RELEASE.md`,
`docs/FACTORY-SLA.md`, `docs/PULL-WIRING.md`, `docs/TOKEN-MONITORING.md`,
`docs/KEEP-FIX-REBUILD-DECISION-TREE.md`,
`docs/OWASP-DEVSECOPS-CHECKLIST.md`.
