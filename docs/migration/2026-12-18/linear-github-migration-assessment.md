# Linear to GitHub Issues/Projects — migration assessment

Date: 2026-12-18 (Asia/Dubai)
Decision: **Do not migrate yet.** Sohail's condition was to migrate only if there are no limitations between Linear and GitHub. Material limitations exist in the current account/tool setup, so creating 99 GitHub issues now would create a second, incomplete source of truth.

## Verified current state

- Linear: 99 issues. Todo 35, Backlog 31, Done 25, In Progress 5, Duplicate 3.
- Priorities: High 72, Medium 23, Urgent 4.
- One Linear project, containing 79 of the 99 issues; 20 issues have no project.
- Parent/sub-issue links: 31 issues have a parent.
- Agent ownership is represented by 37 distinct labels, mostly `agent:<slug>`, because the 23 factory agents are lanes, not GitHub/Linear human assignees.
- No Linear assignees, cycles, estimates, due dates or SLA start dates are populated in the current 99-issue set.
- GitHub repository `sohail-adnan/chilly-red-test`: 0 GitHub issues currently.
- GitHub issue types exist (Task, Bug, Feature), but `list_issue_fields` returned an empty list for this personal repository, so native Priority/Effort/date issue fields are not presently available to populate.
- The connected GitHub tool catalog exposes issue create/update/comment, planning-status update, issue types/fields listing and sub-issue writes. It exposes no GitHub Projects create/list/update/field/view tools and no issue-dependency write tool.

## Feature comparison for the factory's actual use

| Need | Linear today | GitHub Issues/Projects | Verdict |
|---|---|---|---|
| Workflow status | Backlog, Todo, In Progress, In Review, Done, Duplicate | Native planning status includes Draft, Backlog, Todo, In progress, In review, Done, Not planned, Duplicate; Projects Status is a custom single-select | Equivalent for current statuses |
| Priority | Native Urgent/High/Medium/Low | Issue fields can provide Priority in supported setups, but this repo returned no issue fields; otherwise label or Project custom field | Limitation today; label workaround |
| Agent owner | `agent:<slug>` labels | Same labels; native assignees must be GitHub users/collaborators/commenters, so 23 agent lanes cannot be native assignees | Equivalent only as labels |
| Parent/child work | Parent issue links | Sub-issues, up to 100 per parent and eight levels | Equivalent for current 31 links |
| Blocking relations | Blocking/blocked-by/related/duplicate relations | GitHub issue dependencies exist in product/CLI, but no dependency write tool is exposed in the connected GitHub catalog | Automation limitation |
| Project container | One project with status, priority, summary, dates, milestones, updates, documents | GitHub Project board/table/roadmap, custom fields, iterations, status updates, insights; milestone/label can approximate the single project | Partial |
| Cycles/iterations | Native cycles and capacity/velocity views | Project iteration field | Equivalent in Projects, but see access limitation below |
| Estimates/dates | Native estimate and due date | Issue fields or Project number/date fields in supported setups; none returned for this repo today | Limitation today; labels/body workaround |
| Triage, initiatives, SLA, insights | Linear triage inbox, initiatives across projects, SLA rules on higher plans, insights | No direct equivalent combination in GitHub Issues/Projects | Limitation, although not currently populated/used |
| Custom workflow/views | Team statuses, custom views, project/initiative views | Project views/layouts and up to 50 fields including built-ins; issue planning statuses are fixed | Partial |
| Code/PR integration | Links and branch names; separate system | Native issue references, linked PRs, closing keywords, Actions, code search | GitHub better |
| Automation access | Connected Linear tools can list/save issues, comments, projects, labels, cycles, documents | Connected GitHub tools cover issues but not Projects; fine-grained personal access tokens cannot access Projects owned by a user account | **Blocking limitation for full Projects migration** |
| Dashboard sync | Dashboard already syncs Linear status-for-status | Dashboard would need a new GitHub sync path; issue list does not expose planning status in its field list, so status reconciliation needs per-issue reads or another API path | Migration work and risk |
| History fidelity | Original IDs, URLs, timestamps, comments, status history | New GitHub numbers/URLs and migration-time authors/timestamps; original author/time can only be quoted in body/comments, not restored as native metadata | **History limitation** |

## Blocking limitations

1. **User-owned GitHub Projects automation:** GitHub documents that fine-grained personal access tokens cannot access Projects owned by a user account. The factory's GitHub automation token is fine-grained and repository-scoped. Full Projects automation would require a broader classic token with project/repo scopes, a GitHub App/organization-owned project setup, or manual Project maintenance. A broader classic token is a security downgrade and needs Sohail's explicit approval.
2. **No Projects tools in the connected GitHub catalog:** Issues can be automated, but Project creation, fields, views, iterations and item field updates cannot be driven through the currently connected GitHub tools.
3. **History cannot be preserved natively:** Linear IDs, URLs, created/updated/completed timestamps, comment authorship/timing and status transitions cannot become native GitHub metadata. They can be preserved as quoted provenance and links, with a mapping file, but that is not lossless.
4. **Native fields are not present for this repo today:** Issue fields returned empty, so priority/estimate/date would move to labels, body text or Project fields rather than equivalent native issue fields.
5. **Dashboard and scheduled jobs are Linear-shaped:** The dashboard, tracker, coordinator, defect, status and story workflows all read/write Linear identifiers and statuses. Switching the tracker before the dashboard sync is proven against GitHub would repeat the stale/false-status problem Sohail has been challenging.

## What was preserved

- `linear-github-migration-map-2026-12-18.csv` contains all 99 Linear issues with ID, title, status, priority, labels, parent, project, Linear URL, created/updated timestamps, and blank GitHub number/URL columns for a future cutover.
- No GitHub issues were created, so there is no duplicate tracker and no broken history link.
- Linear remains the single source of truth; dashboard, skill and scheduled jobs were intentionally not switched.

## Safe migration path if Sohail accepts the limitations

1. Decide the Projects ownership/access model first: organization-owned project with a GitHub App/fine-grained organization Projects permission is preferred; classic broad token only with explicit security approval; or explicitly accept Issues-only with the custom dashboard as the board.
2. Freeze Linear writes for a short cutover window and export issues plus all comments.
3. Create labels for priority, agent lane, station and type; create one milestone for the Wave 1-2 project.
4. Create GitHub issues in parent-first order, embedding `[ALP-nn]`, the Linear URL, original timestamps and quoted comment history; record every GitHub number/URL back into the mapping CSV.
5. Recreate sub-issue links and duplicate/canonical links; verify counts by status, priority, label and parent against Linear.
6. Switch dashboard sync to GitHub and prove it reconciles 99/99 before changing scheduled jobs or the factory skill.
7. Update tracker/coordinator/defect/status/story jobs and factory documentation to GitHub IDs, keeping ALP IDs as searchable aliases.
8. Keep Linear read-only as the historical archive; do not delete it.

## Recommendation

Keep Linear for now. Revisit migration only after the Projects access model is chosen and Sohail explicitly accepts quoted, non-native history. If the goal is simply to see defects beside pull requests, a safer intermediate step is to mirror only new defect/story slices to GitHub Issues while Linear remains authoritative, but that creates two trackers and is not recommended without a clear cutover date.

## Sources

- GitHub Projects overview: https://docs.github.com/en/issues/planning-and-tracking-with-projects/learning-about-projects/about-projects
- GitHub issue dependencies: https://docs.github.com/en/issues/tracking-your-work-with-issues/using-issues/creating-issue-dependencies
- GitHub token limitations: https://docs.github.com/en/enterprise-cloud@latest/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens
- Linear issue properties: https://linear.app/docs/issue-property#issue-status
