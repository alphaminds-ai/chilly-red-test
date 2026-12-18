# Software Factory Operating Model (SPEC-022, 2026-12-17)

> **SPEC-060 RETIRED (Sohail, 2026-12-18 18:02 Asia/Dubai, supersedes SPEC-056 dormant):** Gemini is retired and removed from the agent roster, assignment, next-owner labels, dispatcher/watchdog and dashboard. Do not call the Gemini API and do not route reviews, escalations, blocker way-outs, continuous improvement or PIP to Gemini. Owners: improvement/PIP = Muse Coordinator + Architect/Product/Quality; blocker way-outs = Coordinator + Architect; reviews = Architect/Quality/Security/Defect Hunter/Frontend/Integration/Product; keep/fix/rebuild = Coordinator + Architect + Product. Historical Gemini mentions below are retired/superseded record only. Issue #225.
22 active agents, 8 stations, assembly line scratch -> built product. Live chilly.red parked, staging test.blackbyte.net only, dry-run ON.

## Assembly line
0 Control (Factory Director/Tracker; Independent Reviewer dormant SPEC-056) -> 1 Intake (Product Owner/Scrum/Lifecycle) -> 2 Design (Architect/Experience) -> 3 Build (Frontend/Backend/Integration) -> 4 Data (Data Eng/DBA) -> 5 Platform (WP Platform/DevSecOps-SRE) -> 6 Quality (Quality/Defect/Security) -> 7 Operate (Growth-Localization/Customer Ops/Payments-Finance/Legal) -> Loop (bugs/stories back to Intake).

## Station gates
- Intake exit: Sohail-approved story, GWT+test IDs, Linear issue, owner.
- Design exit: architect contract/ADR, design tokens/screens, failing tests.
- Build exit: PR, CI lint/secret/TDD/security, single-owner files.
- Data/Platform exit: migration+rollback evidence, staging deploy smoke.
- Quality exit: QA matrix light/dark responsive, defect retest, pentest gate.
- Operate exit: Linear/Notion/dashboard updated, coins on validated Done, next pickup highest severity.

## Renames (slug stable -> display)
coordinator=Factory Director, notion-linear=Factory Tracker, product=Product Owner, sdlc-management=Lifecycle Manager, architect=Solution Architect, ui-ux-design=Experience Designer, theme-build=Frontend Engineer, backend=Backend Engineer, supplier-api=Integration Engineer, cicd-devsecops=DevSecOps/SRE Engineer, qa-playwright=Quality Engineer, pentest-security=Security Engineer, support-chatbot=Customer Operations, payments=Payments & Finance.

## Merges
See SPEC-022 alias table (13 aliases). Skills of merged agents are sub-skills of absorbing agent; alias charters retained for history, no new work.
