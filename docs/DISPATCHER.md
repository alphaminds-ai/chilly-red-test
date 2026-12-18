# Pull dispatcher (SPEC-055) — operating rules
Decision 2026-12-18: keep current Muse factory, fix dispatcher only. No Muse Code pilot/subscription/API key. Gemini retired/removed 2026-12-18 18:02 Asia/Dubai (supersedes SPEC-056 dormant), do not call/assign/wake.
- Trigger: GitHub issue status/label/HANDOFF comment -> 5m dispatcher cron -> orchestrator spawns bounded lane subagent (sandboxed workspace, single owner/file).
- Shared versioned knowledge: specs/, docs/, agent charters in this repo only; Linear/Notion read-only retention.
- Specs/rules in repo: AGENTS registry, slice spec, acceptance+test IDs before build; failing test first.
- Review loops: QA+Security+Defect parallel, verdict PASS/FAIL+evidence; fix loop max 3 retries per slice, then escalate coordinator+architect (no infinite retry).
- Risk-based human gates: Sohail approval only live/spend/credentials/legal-pricing/destructive/dry-run-off; staging green PR auto-merge with QA+Security evidence.
- Auditability: ACK comment + heartbeat lease + HANDOFF (ack+15m/verdict+1h) + evidence links; assignment alone is not execution.
- Least-privilege non-human identity: org CLI token scoped to this repo; lanes get bounded task, no live/secret access.
- Caps: CONWIP9, build3 (derived from active build leases, never static), quality3, validation separate; decision cards type:decision excluded from active WIP (scripts/conwip_check.py).
- Token cost: deterministic scripts first, excerpt output, budgets per SPEC-051, proxy labelled estimate, unknown=unknown.
