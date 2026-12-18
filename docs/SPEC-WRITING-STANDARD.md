# Spec-Writing Standard (SPEC-058, 2026-12-18)

Binding for every agent lane. One slice = one page: a spec is at most
60 lines (epics are containers only, marked `Type: epic`, never In
Progress; their slices each get their own one-page spec). Copy
`specs/000-template.md`; do not invent a new shape. Applies to every
new or materially changed spec from SPEC-058 onward; older specs are
historical and are not retroactively failed, but any spec touched for
new work is brought up to this standard in the same change.

## Required sections (all, in template order)
1. **Problem** — who hurts, what breaks, evidence (issue/defect/data),
   in plain sentences. No solution smuggled into the problem.
2. **Scope / Non-scope** — In: the one slice. Out: explicit non-scope,
   including anything a reader might assume is included.
3. **Acceptance criteria (Given/When/Then)** — every criterion is
   Given/When/Then and carries a test ID (`T-<SPEC>-<n>`). No
   criterion without a test ID; no test ID without a criterion.
4. **Test IDs / test plan** — failing test first (red), then build
   (green); unit/integration/API-mock/Playwright as applicable; the
   wired test path under `tests/` named exactly.
5. **Affected pages/controls/plugins** — every page, control and
   plugin/theme surface touched, or explicit `none` with why. UI
   slices name viewports (mobile/tablet/desktop), light + dark, and
   the interactive controls exercised, not just rendered.
6. **Security/privacy** — capability/nonce/ownership, input validation,
   fail-closed behaviour, data/PII handling, secret handling (never
   in Git/chat/logs), rate limits where relevant; or explicit `none`
   with why. Security validator named here, not after build.
7. **Error/empty/loading states** — what the user sees on error,
   empty result and loading, for every affected surface; honest
   states only, no dummy/no-effect controls, no fabricated data.
8. **Rollout/rollback** — staging first (test.blackbyte.net), feature
   flag/host gate if any, rollback = revert/previous artifact, data
   or migration note. Live chilly.red stays parked; provisioning
   dry-run stays ON unless Sohail approves a controlled paid test.
9. **Evidence** — what proves Done: PR, CI/Security run IDs, wired
   test output red->green, Playwright screenshots/defect list for UI,
   staging smoke. Unknown is stated as unknown; no claim without it.
10. **Owner/validators** — one owning agent lane; validators named at
    Build start (qa-playwright + pentest-security + defect-hunter in
    parallel, ui-ux-design slice for UI, architect sign-off for
    integration/UI). Assignment alone is not execution: ack +
    heartbeat + evidence (SPEC-055 pull wiring).
11. **Risk gate** — stop-and-ask triggers: live change, spend or
    dry-run OFF, destructive/irreversible, credentials/scopes,
    legal/pricing, outward communication. Any trigger present means
    Sohail approval before that step; the rest of the slice proceeds.

## Gemini dormant reassignment (SPEC-056)
Gemini is dormant, not deleted, and is never named owner, validator,
reviewer or escalation in a spec. Reviews: Architect/Quality/
Security/Defect Hunter/Frontend/Integration/Product. Blocker
way-outs: Coordinator + Architect. Keep/fix/rebuild escalation:
Coordinator + Architect + Product. Improvement/PIP: Muse Coordinator
+ Architect/Product/Quality. Reactivation only on Sohail approval
after latest-model verification; do not call the Gemini API.

## Deterministic gate
`python3 scripts/spec_gate.py` checks the template and every spec
numbered 058 or later; `python3 scripts/spec_gate.py <path>...`
checks named files. It fails on: over 60 lines (non-epic), a missing
required section, no Given/When/Then, no test ID, unnamed
owner/validators, missing risk-gate triggers, placeholder text
(TBD/TODO), a criterion missing Given/When/Then or its own test ID
(checked per criterion, not once anywhere), or Gemini named as
owner/validator/reviewer/escalation (multi-line scan; a stray "not"
after Gemini does not exempt an assignment).
Wired test: `tests/agents/test_spec_writing_standard.py` in
`tests/run.py`, so CI fails a non-conforming new spec. The gate
checks shape, not truth: validators still judge content, and a
green gate alone never marks work Done.
