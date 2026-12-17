# SPEC-026 Execution & handoff binding (2026-12-17)

Root cause of zero stories built: agents are lanes, not persistent workers.
Linear assignment/comment alone executes nothing; developers spent cycles on
governance/docs; High-46 was assigned as 11 epics (containers), not buildable
story slices; WIP reached 20 In Progress with 0 In Review, so no developer
completion event ever triggered tester pickup.

Binding rules:
1. Coordinator/Scrum cron MUST spawn lane subagents to execute; reporting or
   commenting alone is not pickup.
2. Build WIP cap: 3 total, 1 per lane. Epics stay Backlog containers; only a
   child story-slice (one US-xxx, DoR, acceptance, owner, validator) may be
   In Progress.
3. Developer finish = same-cycle Linear In Review + PR/CI/test/staging
   evidence + named QA (qa-playwright) AND Security (pentest-security) validators
   spawned in parallel same cycle (SPEC-027), plus defect-hunter retest.
   Validators pick In Review before new work; Done only after QA + security
   evidence both pass, else back to In Progress with defect.
4. Defects before new features. Governance/docs never count as story progress.
5. Live chilly.red parked, dry-run ON, staging only.

Acceptance: Given a ready High slice and WIP<3, when coordinator runs, then a
developer subagent is spawned and the slice reaches In Review with evidence or
a named blocker with Gemini way-out, owner, next action.
