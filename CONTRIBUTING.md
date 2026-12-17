# Contributing — TDD + SDD
1. Spec first (`specs/NNN-*.md`), acceptance criteria Given/When/Then mapped to tests.
2. Failing test first (`tests/`), then build, pass, refactor.
3. Test repo/staging first, single owner per file, README+CHANGELOG+version every release.
4. CI green + Playwright QA gate + screenshot defect list before live.
5. Live manual DEPLOY-LIVE dry-run first, backup/rollback ready, Sohail approval.
Dos: native WP/Woo first, separate plugin per feature, data-driven catalog, local avatars, lazy Translate.
Don'ts: no direct live edits, no secrets in code/chat/logs, no Gravatar, no hardcoded products/prices, no supplier access for resellers/customers, no order/spend in tests, dry-run stays ON.

Security: run `python3 scripts/security_gate.py` before PR; no new action/dependency without spec+pin+CODEOWNERS review; rotate any leaked secret immediately.

Notion/Linear: Linear issue before build, spec/story in Git synced to Notion, CI/QA evidence linked in Linear, Done only after validated staging. No secrets/PII in Notion/Linear. See docs/NOTION-LINEAR-PIPELINE.md.
