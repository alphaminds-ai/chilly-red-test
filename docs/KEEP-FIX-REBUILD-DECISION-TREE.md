# Keep / Fix / Rebuild decision tree (SPEC-053, 2026-12-18)

> **SPEC-060 RETIRED (Sohail, 2026-12-18 18:02 Asia/Dubai, supersedes SPEC-056 dormant):** Gemini is retired and removed from the agent roster, assignment, next-owner labels, dispatcher/watchdog and dashboard. Do not call the Gemini API and do not route reviews, escalations, blocker way-outs, continuous improvement or PIP to Gemini. Owners: improvement/PIP = Muse Coordinator + Architect/Product/Quality; blocker way-outs = Coordinator + Architect; reviews = Architect/Quality/Security/Defect Hunter/Frontend/Integration/Product; keep/fix/rebuild = Coordinator + Architect + Product. Historical Gemini mentions below are retired/superseded record only. Issue #225.

Owner: Solution Architect + Product Owner. Reviewers: Architect, Quality,
Security, Defect Hunter, Frontend, Integration, Product (Gemini retired/removed SPEC-060,
SPEC-056). Coordinator enforces. Live
chilly.red parked, provisioning dry-run ON.

## Why
Defect volume was repaired before asking whether the surface should be
kept, fixed, or rebuilt, wasting tokens and runner minutes. This gate
stops sunk-cost patching. Historical: Gemini review 2026-12-18 amended the draft:
criteria are OR tripwires, not all-at-once; repair-vs-rebuild and
validated-story rate are review outputs, not preconditions.

## Tier 1 tripwires — any one triggers, same cycle
- >=10 open defects on one surface/component, OR
- >=2 open P1 defects on one surface, OR
- >=3 repeated escapes (user-found or reopened same root cause), OR
- repair estimate exceeds rebuild estimate, OR
- validated stories for the surface <20% while defects keep arriving.

Current staging theme/cache surface trips this today (P1 #219, #223 plus
defect cluster #215-224). Non-critical patching on that surface pauses
until the gate decides; P1 containment (cache exclusion) may proceed.

## Escalation (basic etiquette, binding on every agent)
Finder -> Coordinator + Architect + Product same cycle, with surface,
counts, severity, escapes, evidence links. Halt non-critical fix PRs
<2h. Architect+Product triage/cost spike <=24h. Gate decision <=48h.
Roadmap impact >1 sprint or rebuild/scrap: Sohail decides. No agent
keeps fixing past a tripwire silently; silence is a defect.

## Decision tree
1. Core to product and validated? No -> KEEP/contain: feature-flag off,
   bypass, deprecate, divert spend. Yes -> 2.
2. Root cause architectural (cache/session boundary, coupling, state
   desync, no single source of truth) or code-level?
   Code-level and fixable <=3 days with <3 regression risks and
   deterministic test -> FIX, timeboxed, failing test first.
   Otherwise -> 3.
3. Repair estimate (tokens + runner + days + defect drag) vs modular
   rebuild estimate. Repair >= rebuild, or architectural root cause
   with repeated escapes -> REBUILD that layer only (keep working
   catalog/supplier/checkout/plugin foundations; rebuild presentation/
   cache-boundary layer cleanly). Else FIX with hard timebox; expiry
   re-trips the gate automatically.

## Efficiency aids beyond skills (agents must use)
- Governance as code: tracker counts defects per surface each cycle and
  flags tripwires; dashboard Bugs view shows gate state.
- Architecture fitness checks in CI: cache/session boundary, duplicate
  controls/IDs, dummy controls, overflow (existing gates SPEC-034/037/040).
- Deterministic cache/session harness: fresh-context Playwright cart,
  checkout, account, affiliate, notices; no-store assertions.
- One-page cost sheet per gate: fix burn vs rebuild cost, tokens/runner
  proxy labelled estimate, validated stories, escapes.
- Shared operating files every agent reads: this doc, AGENTS registry/
  charters, docs/SOFTWARE-FACTORY-OPERATING-MODEL.md, docs/TOKEN-
  MONITORING.md, docs/ASSEMBLY-LINE-OPTIMIZATION.md, chilly-cicd skill,
  Minutes of Meetings (Projects toggle).
- Structured handoff <=12 lines: surface, tripwire, evidence, owner,
  next action, decision needed. Diff-only reviews, impact tests, cache,
  cancel superseded runs (SPEC-050/051).

## Evidence / exit
Gate record in GitHub issue + Minutes card: decision, estimates,
owner, timebox, retest evidence. Done only red->green + Playwright
mobile/desktop light/dark + Quality/Security verdict. Rewards only
validated Done.
