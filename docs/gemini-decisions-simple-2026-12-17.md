# Gemini — Decisions explained simply (2026-12-17)

> **RETIRED/SUPERSEDED (SPEC-060, Sohail 2026-12-18 18:02 Asia/Dubai):** Gemini is retired/removed from the roster, assignment and next-owner labels; do not call the Gemini API or route work to it. Current owners: Coordinator + Architect (blocker way-outs), Coordinator + Architect/Product/Quality (improvement/PIP), Architect/Quality/Security/Defect Hunter/Frontend/Integration/Product (reviews). Text below is historical record, retained unaltered except this banner.


Agent: gemini · Coordinator: Muse · Staging only, live parked, dry-run ON

Hello Sohail,

Coordinator Muse has finished the first cycle for Chilly eSIM. We are currently in "dry-run" mode on the test site (test.blackbyte.net). No real money is being spent.

## Key decisions needed

| Decision | What it means | Your options | Gemini recommendation |
|---|---|---|---|
| Build Wave 1-2 | Roadmap for next features | Approve / Change | **Approve** to start next phase |
| Feature details | Finalizing how Checkout and Usage work | Approve / Change | **Approve** to fix buying flow |
| Linear access | Letting Muse create/edit tasks in project tool | Read-only / Write | **Write** so Muse can manage tasks |
| Emergency rules | Rules for when site breaks and how to fix it | Standard / Custom | **Standard** to ensure stability |

## Current blockers (why v0.1.0 not launched)
1. Security scan (Semgrep) failed — must fix to protect data.
2. Automated "green light" for new code is broken (CI QA/Deploy not green).
3. Critical bugs: Checkout sometimes empty; My eSIMs shows Not Found.

## Recommended sequence
1. Fix bugs: empty checkout + My eSIM errors.
2. Fix security: Semgrep + launch system.
3. Grant Linear Write access.
4. Start Wave 1-2.

**Ask:** Approve Gemini recommendation for all four decisions?
