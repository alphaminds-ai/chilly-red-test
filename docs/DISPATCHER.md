# Pull dispatcher (SPEC-055) — operating rules
Decision 2026-12-18: keep current Muse factory, fix dispatcher only. No Muse Code pilot/subscription/API key. Gemini retired/removed 2026-12-18 18:02 Asia/Dubai (supersedes SPEC-056 dormant), do not call/assign/wake.
- Trigger: GitHub issue status/label/HANDOFF comment -> 5m dispatcher cron -> orchestrator spawns bounded lane subagent (sandboxed workspace, single owner/file).
- Shared versioned knowledge: specs/, docs/, agent charters in this repo only; Linear/Notion read-only retention.
- Specs/rules in repo: AGENTS registry, slice spec, acceptance+test IDs before build; failing test first.
- Review loops: QA+Security+Defect parallel, verdict PASS/FAIL+evidence; fix loop max 3 retries per slice, then escalate coordinator+architect (no infinite retry).
- Risk-based human gates: Sohail approval only live/spend/credentials/legal-pricing/destructive/dry-run-off; staging green PR auto-merge with QA+Security evidence.
- Auditability: ACK comment + heartbeat lease + HANDOFF (ack+15m/verdict+1h) + evidence links; assignment alone is not execution.
- Spawn on HANDOFF, not on tracker/coordinator cycles (2026-12-19 proof: PR #317/#318/#320 and PR #316 new head had bot/finisher HANDOFFs with no PR-level ACK while validator lanes were reassigned elsewhere): the dispatcher spawns every named next owner in parallel in the same cycle it sees the HANDOFF, deduped by fingerprint item+lane+head, never spawning the builder as its own validator and never reassigning a validator lane with an unacked HANDOFF inside its pickup window. No countable `ACK <agent> ... lease-30m head=<sha>` by +15m = re-spawn/escalate once; none by +30m = coordinator escalation + dashboard blocker; no countable `VERDICT PASS|FAIL <agent> head=<sha>` by +60m = verdict breach. Templates: docs/PULL-WIRING.md exact first-line templates.
- Least-privilege non-human identity: org CLI token scoped to this repo; lanes get bounded task, no live/secret access.
- Caps: CONWIP9, build3 (derived from active build leases, never static), quality3, validation separate; decision cards type:decision excluded from active WIP (scripts/conwip_check.py).
- Token cost: deterministic scripts first, excerpt output, budgets per SPEC-051, proxy labelled estimate, unknown=unknown.
