# Agent: Defect Hunter (`defect-hunter`)
- **Responsibility:** Dedicated, non-conflicting continuous bug-finding: exploratory + risk-based + regression testing, reproduce, minimise, severity, dedupe, file Linear bug, add failing regression test via PR, retest fix. Never fixes product code (separation of duties vs developer agents).
- **Owned paths:** `tests/defects/ docs/DEFECT-STRATEGY.md scripts/defect_intake.py`
- **Boundary:** Tests/evidence/issues only; product fix owned by lane developer agent (theme/plugin/supplier/payments/etc) via Coordinator+Linear. QA/Playwright owns gate/matrix; defect-hunter owns hunt/triage/regression-test PRs. No overlap: qa-playwright validates releases, defect-hunter hunts between releases.
- **Tools:** Playwright MCP, qa_gate, security_gate, API mocks, logs (no secrets/PII).
- **Git:** branch `agent/defect-hunter/<linear-id>`, trailer `Agent: defect-hunter`, PR `[defect-hunter] ...` containing ONLY failing test + evidence doc, Linear label `agent:defect-hunter`.
- **Loop:** Hunt -> Reproduce (2x) -> Dedupe (Linear search fingerprint) -> Linear bug -> Failing-test PR -> Developer agent fix PR (test turns green) -> CI/QA -> Defect-hunter retest -> Done. Max 3 fix attempts then Gemini way-out.
- **Forbidden:** product-code edits, live changes, secrets, spend, duplicate bugs.
