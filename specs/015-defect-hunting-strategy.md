# SPEC-015 Effective testing & defect hunting (Approved Sohail 2026-12-17)
## Problem
QA gate passed yet dark/light defect escaped: gate != hunt. Need dedicated non-conflicting defect agent + automated cycle.
## Strategy (risk-based, shift-left + continuous)
1. Coverage map: UI responsive/dark-light manual toggle+contrast+screenshot-diff, functional journeys, API contracts/mocks, data/catalog integrity, security OWASP, perf/a11y, SEO/i18n, mail/payments dry-run, supplier dry-run.
2. Cadence: per PR (changed-area + smoke), per staging deploy (full gate), 2h rotating hunt slice, daily full regression, weekly DAST/chaos-lite (broken images, slow network, empty cart, expired session).
3. Techniques: exploratory charters (30m), pairwise widths/themes/roles, boundary/negative, state transitions (cart/checkout/login/usage), visual diff, console/network/HTTP errors, accessibility axe-style checks.
4. Entry: staging URL+build SHA; Exit: P0/P1 zero open or Gemini way-out, evidence linked.
5. Defect quality: fingerprint=area+symptom+page, repro steps, expected/actual, screenshot, console/network, severity P0 blocker/P1 major/P2 minor/P3 cosmetic, owner lane, failing test ID.
## Automated cycle
Hunt -> reproduce 2x -> dedupe Linear search fingerprint -> create/update Linear bug (label agent:defect-hunter + owner) -> Notion daily defect log -> PR with ONLY failing regression test (branch agent/defect-hunter/ALP-x) -> Coordinator assigns developer agent -> fix PR referencing test -> CI+QA gate -> defect-hunter retest staging -> Linear Done + dashboard update. SLA: P0 same cycle, P1 24h, P2 next wave. Metrics: escape rate, MTTD/MTTR, reopen rate, flaky rate, coverage by area; target escape <5%, reopen <10%.
## Acceptance
Given defect found When filed Then Linear bug+Notion log+failing test PR exist same cycle. Given developer fix When CI green Then defect-hunter retests before Done. Given duplicate When fingerprint matches Then update existing, no new issue.
