# Autonomous DevSecOps cycle — 22 agents, GitHub
Coordinator (Muse) orchestrates; notion-linear tracker follows up. Sohail only for: live deploy, dry-run OFF/paid order, spend, outward mail/posts, destructive, new credentials/scopes, legal/pricing decisions.
## Cycle (continuous)
1 PLAN product/user-stories/tdd-sdd: Linear issue + spec + acceptance + failing test.
2 BUILD owning agent branch agent/<slug>/<issue>, single owner/file, commit trailer Agent: <slug>.
3 PR template: issue, spec, tests, screenshots, security impact, rollback. Labels agent:<slug>.
4 CI GitHub Actions (red = blocked): validate→test→security→build→QA.
5 REVIEW qa-playwright + pentest-security (security paths) + Gemini advisory; coordinator merges only green.
6 CD staging auto FTPS test.blackbyte.net, smoke, Playwright validate, DAST scheduled.
7 REPORT notion-linear updates Linear/Notion/dashboards with evidence links only; bugs auto-filed deduped.
8 LOOP next ready issue; 3 failed attempts → Blocked/escalate. Daily release-manager tag candidate; rollback manual ROLLBACK-STAGING.
## Agent → stage map
product/user-stories/tdd-sdd=Plan; ui-ux-design/theme-build/plugin-build/localization=Build; supplier-api/payments/finance-billing/legal-compliance/analytics/support-chatbot/seo-backlinks/mail-role-email=lane build+validate; qa-playwright/performance-accessibility=QA gate; pentest-security/cicd-devsecops=Security/CI; browser-github=GitHub workflows/secrets UI; release-manager/incident-oncall=Release/operate; notion-linear=tracker; gemini=advisory review; coordinator=orchestrate/merge/escalate.
## Schedules (autonomous)
Every 30m: status + notion-linear tracker (existing crons). Every 2h: coordinator loop picks ready issues, assigns, reviews PRs, files bugs. Daily: DAST, dependency/SBOM rescan, release candidate, dashboard/Notion digest. Weekly: ZAP, secret-rotation check, retro/gap review.
## Gaps found 2026-12-17
1 GitHub is the pipeline (Sohail clarified 2026-12-17: GitLab means GitHub) — no GitLab account needed; optional GitLab config archived docs/archive/gitlab-ci.optional.yml.
2 GitHub free private: no required-reviewer/branch protection enforcement; agents not GitHub users (CODEOWNERS approver Sohail) — coordinator merge discipline substitutes until Pro.
3 No auto-merge/bug-filing API integration approved (Linear/GitHub Actions tokens) — coordinator/notion-linear do it via connectors each loop.
4 Logged-in QA test account, supplier rates, analytics IDs, DKIM, Stitch create_project still blocked inputs.
5 OSS Semgrep/Trivy/Gitleaks/ZAP used in GitHub Actions.
## Safety
Live parked (no live job), dry-run ON, staging only, secrets in CI variables only never echo, FTPS only, no spend/outward/destructive without Sohail, stop conditions above.
## Continuous QA + activity (SPEC-014)
QA continuously tests all aspects; all agents update Linear/Notion/dashboard at every stage; tracker 30m chase stale, coordinator 2h reassign idle/blocked, daily full QA+digest.

## Loop closure SPEC-025
22 agents, In Review handoff, PR discipline, dashboard full-sync/stale flag, QA destination/logged-in, Scrum pickup trigger, Done-only rewards, daily DAST/digest cron. See docs/LOOP-CLOSURE.md.
