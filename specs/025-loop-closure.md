# SPEC-025 Loop closure (22 agents)
Status: binding 2026-12-17. Live parked, dry-run ON, staging only.
## GWT
- LOOP-01 Given roster, When any current doc/cron/dashboard runs, Then 22 active Software Factory agents (SPEC-022), aliases no new work.
- LOOP-02 Given developer finish, When evidence ready, Then same cycle move Linear In Progress -> In Review, comment commit/PR/CI/staging + named tester; tester picks In Review first; Done only tester evidence; fail returns In Progress + deduped bug.
- LOOP-03 Given change, When build starts, Then branch agent/<slug>/<issue>, PR [<slug>] trailer Agent: <slug>; direct-to-main only Coordinator emergency/docs with reason in commit + retro PR/issue comment; free-plan no branch protection = Coordinator merge gate checklist.
- LOOP-04 Given dashboard refresh, When any section stale, Then timestamp does not advance as current; stale sections flagged; agents/QA/pipeline/rewards/GitHub sync same snapshot or marked stale.
- LOOP-05 Given QA gate, When run, Then destination-detail + plan-card select + checkout journey + manual dark/light included; logged-in slice runs when QA_TEST_USER/QA_TEST_PASS env present (throwaway staging, never committed), else explicit SKIP-LOGGED-IN in output (not silent pass).
- LOOP-06 Given High/Urgent ready issue or In Review item, When tracker 30m/Scrum check runs, Then Scrum pickup trigger assigns owner+validator same cycle, WIP limit respected, stale >2h chase/reassign.
- LOOP-07 Given rewards, When coins awarded, Then ONLY validated Done (100); In Progress/In Review/Backlog/Duplicate = 0 coins; tiers/stars from Done coins.
- LOOP-08 Given daily cycle, When scheduled, Then daily DAST/release-candidate/digest job runs staging-only; weekly ZAP/retro.
