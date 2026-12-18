# Software Factory Operating Model (SPEC-022, 2026-12-17)

> **SPEC-056 DORMANT (Sohail, 2026-12-18):** Gemini is DORMANT, not deleted, and not trusted for review until Sohail reactivates it after latest-model verification. Only gemini-3.1-flash-lite was available; stronger/latest models were unavailable or quota-blocked. Do not call the Gemini API or route reviews/escalations/blocker way-outs to Gemini. Owners now: improvement/PIP = Muse Coordinator + Architect/Product/Quality; blocker way-outs = Coordinator + Architect; reviews = Architect/Quality/Security/Defect Hunter/Frontend/Integration/Product. Gemini mentions below are historical unless they say dormant. Issue #225.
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
coordinator=Factory Director, notion-linear=Factory Tracker, gemini=Independent Reviewer (DORMANT SPEC-056), product=Product Owner, sdlc-management=Lifecycle Manager, architect=Solution Architect, ui-ux-design=Experience Designer, theme-build=Frontend Engineer, backend=Backend Engineer, supplier-api=Integration Engineer, cicd-devsecops=DevSecOps/SRE Engineer, qa-playwright=Quality Engineer, pentest-security=Security Engineer, support-chatbot=Customer Operations, payments=Payments & Finance.

## Merges
See SPEC-022 alias table (13 aliases). Skills of merged agents are sub-skills of absorbing agent; alias charters retained for history, no new work.

## Seven-stage assembly line (SPEC-059, 2026-12-18) — supersedes 8 stations above
The 8-station model above is historical. Operative model: 01 Requirements & Analysis -> 02 Design & Architecture -> 03 Planning & Decomposition -> 04 Implementation & Build -> 05 Tests & Verification -> 06 Deployment & Release -> 07 Operations & Maintenance, feedback 07 -> 01. Index `docs/SEVEN-STAGE-ASSEMBLY-LINE.md`, stage MDs `docs/stages/01-requirements.md` … `07-operations.md`, spec `specs/059-seven-stage-assembly-line.md`, issue #250. Three lines: Line A stages 01–04 build queue (CONWIP 9, Build WIP 3), Line B stage 05 validation (queue cap 6, active cap 3, backpressure), Line C stages 06–07 release/operate (release queue cap 2, validated artifacts only, staging auto, live Sohail approval, dry-run ON). Gemini dormant SPEC-056, never owner/validator/next owner. Protected roles (Quality, Security, Defect Hunter, Frontend, Integration, Architect sign-off) not weakened.
