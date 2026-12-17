# Loop closure operating rules (SPEC-025)
22 active agents. Handoff: developer -> In Review (evidence+tester named) -> tester first pickup -> Done only validated / back In Progress+bug.
PR: agent/<slug>/<issue> branch, PR, trailer; direct-main emergency/docs only Coordinator reason+retro comment.
Dashboard: full-section sync or stale flag, timestamp honesty. Rewards: Done-only coins.
QA: destination-detail/plan-card/checkout/manual dark-light in gate; logged-in env-gated explicit skip.
Scrum trigger: tracker 30m + Scrum check picks Urgent/High ready + In Review same cycle, WIP, stale>2h reassign.
Daily: chilly-daily-dast-digest cron (DAST staging, release candidate check, digest Linear/Notion/dashboard).
Quality/Security parallel gate (SPEC-027): QA (qa-playwright) + Security (pentest-security) + defect-hunter slices spawn in parallel same cycle per In Review story; WIP cap 3, epics Backlog containers; CI tests+security+QA gates parallel, fail PR on any gate; Done only QA+security evidence.
