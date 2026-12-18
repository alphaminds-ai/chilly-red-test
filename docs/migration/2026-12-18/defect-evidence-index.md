# Defect evidence index (SPEC-046)

Defect evidence lives in GitHub; Linear defect issues link here. Status is
authoritative in Linear only — this index never claims completion.

## Hunt reports migrated 2026-12-18

- `docs/evidence/defect-hunt-1000-REPORT.md` — 94 deduplicated defects,
  about 80 root causes, more than 1,000 occurrences (Linear ALP-74 and its
  children ALP-83 to ALP-90).
- `docs/evidence/frontend-functional-1000-REPORT.md` — about 75 unique root
  causes, more than 1,250 occurrences across 364 views and 78 interactive
  checks.

## Standing evidence in GitHub

- `docs/DEFECT-RED-REGISTRY.md` — failing-test-first registry; CI fails on
  unwired or unregistered defect tests.
- `tests/defects/` — one wired regression test per fixed defect slice,
  run by `tests/run.py` in CI on every pull request.
- `scripts/qa_gate.mjs` — interactive-control, duplicate-control, header,
  login-form and visual gate evidence per run.
- Pull requests carry check runs and staging deployment evidence; Linear
  issues link the pull request before any completion claim.

## Rule for new evidence

New defect reports are committed under `docs/evidence/` through the GitHub
CLI in the same cycle they are produced, linked from the Linear defect,
and summarised in Notion. Local-only evidence is a sync defect.
