# Test-Driven Development (TDD)

Write failing test first, build minimum, pass, refactor, validate.

- `tests/unit/` PHP unit (no WP bootstrap, pure helpers)
- `tests/integration/` PHP integration (WP/Woo stubs or staging)
- `tests/api/` supplier contract tests with mocks/fixtures, no live keys/orders
- `tests/e2e/` Playwright QA gate (`scripts/qa_gate.mjs`)
Run: `python3 tests/run.py` (structure + contract fixtures), `node scripts/qa_gate.mjs` with QA_BASE_URL, PHP lint in CI.
CI fails if tests fail. No test may place order/spend supplier balance.
