# SPEC-005: Notion + Linear pipeline sync
Status: Approved (Sohail 2026-12-17) | Repo: chilly-red-test only, live parked, dry-run ON
See docs/NOTION-LINEAR-PIPELINE.md for full process.
- AC1 Given new work, When build starts, Then Linear issue exists with priority/labels and spec/story link. (Test: T-MAN-NL01)
- AC2 Given spec/story approved, When synced, Then Notion mirror exists/updated, Git remains source of truth, no duplicate page. (Test: T-MAN-NL02)
- AC3 Given CI/QA/deploy stage change, When status syncs, Then Linear comment + Notion status note carry commit/Actions/QA evidence links only. (Test: T-MAN-NL03)
- AC4 Given any sync content, When checked, Then zero secrets/tokens/passwords/full ICCID-IMSI/PII/supplier keys. (Test: T-SEC-NL04, scripts/security_gate.py)
- AC5 Given work validated staging, When closed, Then Linear Done + Notion updated; live stays parked/manual approval. (Test: T-MAN-NL05)
