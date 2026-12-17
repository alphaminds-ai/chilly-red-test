# SPEC-018 Architect Agent + Integration Ownership
Status: Implemented 2026-12-17 (test only, live chilly.red parked/deprecated, dry-run ON) | Owner: architect | Coordinator: coordinator | Tracker: notion-linear

Sohail 2026-12-17: Architect missing from agent family; integration/plumbing/wiring unowned. Where are story changes documented, who implements, who tests, who ensures effective integration?

## Decision: 25 active agents
Add `architect` as 25th active agent (24 active SPEC-016 + architect). Aliases unchanged: user-stories->product, browser-github->cicd-devsecops, release-manager->cicd-devsecops, finance-billing->payments.

## Responsibility model (RACI-lite, binding every story)
| Stage | Responsible | Accountable / gate |
|---|---|---|
| Ideate/draft story, AC, recommendation | product + gemini (advisory) | coordinator validates; Sohail approves each story |
| Document source of truth | product: `docs/PRODUCT-STORY-BACKLOG.md` + `specs/004-user-stories.md`; architect: `docs/ARCHITECTURE-INTEGRATION.md` + ADR/interface note | Git source of truth; Notion mirror, Linear status |
| Architecture/integration design (plumbing/wiring, contracts, data flow, auth, idempotency, failure/rollback, observability) | architect | coordinator assigns; pentest reviews security-sensitive wiring |
| Implement feature code | owning lane agent only (e.g. plugin-build, theme-build, supplier-api) | architect PR wiring review; CODEOWNERS |
| Failing test first (TDD) | owning lane + tdd-sdd structure; defect-hunter for defects | tests/run.py + CI |
| Functional/visual/API test + release gate | qa-playwright (Playwright MCP, mobile/desktop light/dark) | no Done without QA evidence |
| Security test | pentest-security | OWASP gate |
| Integration validation (end-to-end wiring works together) | architect sign-off + qa-playwright evidence | coordinator closes only with both |
| Deploy staging / rollback / release | cicd-devsecops | GitHub Actions green; live parked |
| Track/update | notion-linear + every agent own activity | Linear issue, Notion mirror, Software Factories dashboard, GitHub PR/commit |
| Defect hunt/retest | defect-hunter | developer lane fixes; QA gate |

## Batch 1 story responsibility (Sohail decision 2026-12-17 18:42)
| Story | Documented | Implement | Test | Integration |
|---|---|---|---|---|
| 01 Offline install pack APPROVED, US-C12, ALP-33 | PRODUCT-STORY-BACKLOG + SPEC-004 + ARCHITECTURE-INTEGRATION | plugin-build | qa-playwright + pentest-security (QR cache) + defect-hunter retest | architect: My eSIMs->QR/install data flow, device-local cache, ownership/expiry, offline fallback |
| 02 Scheduled activation RESEARCH-ONLY, US-C13, ALP-34 | backlog + SPEC-004 + architecture research note | supplier-api + product (research only, no build) | supplier-api contract/mocks; qa only if build approved later | architect: supplier capability matrix, activation timing wiring options, honest hide-if-unsupported |
| 03 Gift eSIM DEFERRED | backlog only | none | none | architect note only if revived |
| 04 Credit wallet DEFERRED | backlog only | none | none | legal-compliance+payments+architect if revived |
| 05 Family/team pool DEFERRED | backlog only | none | none | supplier-api+architect if Multibyte pool confirmed |
| 06 Dynamic pricing REJECTED | backlog only | none | none | none, not re-pitched 30d |

## Acceptance
- T-ARCH-01 validator: architect in registry/charters/CODEOWNERS, 25 active, 4 aliases, SPEC-018 + architecture doc present, Batch1 matrix complete.
- T-ARCH-02: every approved story has implement/test/integration owners named before build; no Done without architect integration sign-off + QA evidence.
- Updates: GitHub commit/PR, Linear label agent:architect + issue, Notion mirror comment, dashboard agent activity.
