# Incident Standard Rules — Chilly (approved 2026-12-17, DEC-2026-12-17-04)

Owner: `incident-oncall`. Scope: test.blackbyte.net + chilly-red-test.
Live chilly.red is parked/deprecated: no incident action touches live, and
no emergency authorises dry-run OFF, spend, or a paid order — those always
need Sohail's explicit approval, incident or not.

## Severity
| Sev | Meaning | Examples | Ack target | Update cadence |
|---|---|---|---|---|
| P0 | Revenue/delivery/security broken or data/secret exposure | empty checkout, My eSIMs 404 for logged-in users, IPN/provisioning double-charge, secret in Git/log, auth bypass | immediate, stop other work | every 30 min to Sohail until mitigated |
| P1 | Major feature broken, workaround exists | duplicate login prompt, search redirect wrong, flag 404s, header collapse | same working session | at mitigation + closure |
| P2 | Minor/visual, no functional loss | alignment, copy, non-critical console warning | next cycle | in status update |
| P3 | Cosmetic/backlog | polish, tech debt | backlog | Linear only |

## Roles (single owner each, registry rules apply)
- **Incident Commander:** `incident-oncall` — declares severity, owns the
  Linear incident issue, timeline, and postmortem. Does not edit code.
- **Fix owner:** the owning agent for the affected path (registry) — only
  they edit their files; cross-lane help is a handoff via Coordinator.
- **Coordinator:** `coordinator` — reassigns/sequences agents, keeps the
  pending/blocker split in front of Sohail.
- **Validators (read-only):** `qa-playwright` (repro + regression matrix),
  `pentest-security` (any security-flavoured incident).
- **Comms:** `coordinator` to Sohail; `notion-linear` mirrors stage changes
  to Notion. Role emails only externally; never personal name/email.

## Standard response
1. **Declare:** Linear issue `[INC-P0] …` label `agent:incident-oncall` +
   owning-agent label; state impact, scope (staging only), dry-run state.
2. **Stop the line:** freeze merges/deploys to staging for the affected
   area; P0 security = rotate/revoke first if a secret may be exposed
   (values never pasted anywhere), then investigate.
3. **Mitigate before root-cause:** rollback to last green staging build /
   disable the feature flag / host-gate the route — whichever restores
   service fastest. Rollback drill: `docs/ROLLBACK-DRILL.md`.
4. **Reproduce with a failing test** mapped to the story/spec AC (TDD loop:
   Spec → Test failing → Build → Test pass → Validation → Fix → Validated).
5. **Fix in lane,** CI + OWASP + Playwright gates green, staging smoke,
   defect list reported (not just the fix), mobile+desktop light/dark.
6. **Close only with evidence:** test IDs green, commit/PR + Actions links
   in Linear, Notion progress note. "Done" without proof is not done.
7. **Postmortem (P0/P1, within 48h):** timeline, root cause, why gates
   missed it, action items as Linear issues with single owners. Blameless;
   no secrets/PII/full ICCID-IMSI in the write-up.

## Hard rules
- No live changes, no dry-run OFF, no supplier/payment writes, no deletions
  during an incident without Sohail approval — urgency does not waive this.
- Never paste secrets, tokens, passwords, full ICCID/IMSI, customer PII, or
  wholesale margins into Linear/Notion/Git/chat/logs, even mid-incident.
- If blocked >1 update cycle, name the blocker and its owner
  (Sohail/supplier/vendor/agent) explicitly; do not silently wait.
- Duplicate incidents: search Linear first, update the existing issue.

## Acceptance tests
- T-INC-01: tabletop P0 (empty checkout) → issue created, freeze declared,
  rollback path named, Sohail update sent within one cycle.
- T-INC-02: secret-pattern commit → security gate fails, incident declared,
  rotation action item created, secret value appears nowhere in records.
- T-INC-03: P1 closure → postmortem + regression test ID linked in Linear
  before Done.

Agent: incident-oncall
