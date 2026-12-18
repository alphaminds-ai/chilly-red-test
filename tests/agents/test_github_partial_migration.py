import pathlib, sys
root = pathlib.Path(__file__).resolve().parents[2]
fails = []
checks = [
    ("specs/046-github-partial-migration.md",
     ["SPEC-046", "2027-01-17", "GitHub CLI before GitHub MCP", "dry-run ON"]),
    ("docs/GITHUB-PARTIAL-MIGRATION.md",
     ["Source of truth", "2027-01-17", "second", "tracker is a defect"]),
    ("docs/migration/2026-12-18/MANIFEST.md",
     ["99 issues", "SHA-256", "Secret scan", "2027-01-17"]),
    ("docs/migration/2026-12-18/defect-evidence-index.md",
     ["ALP-74", "docs/evidence/", "authoritative in Linear"]),
    ("docs/DECISION-LOG.md", ["SPEC-046", "2027-01-17"]),
    ("docs/NOTION-LINEAR-PIPELINE.md", ["SPEC-046", "GitHub CLI before GitHub MCP"]),
]
for path, keys in checks:
    text = (root / path).read_text() if (root / path).exists() else ""
    for key in keys:
        if key not in text:
            fails.append(f"{path} missing {key}")
for path in [
    "docs/migration/2026-12-18/linear-issue-map.csv",
    "docs/migration/2026-12-18/linear-github-migration-assessment.md",
    "docs/evidence/defect-hunt-1000-REPORT.md",
    "docs/evidence/frontend-functional-1000-REPORT.md",
]:
    if not (root / path).exists() or (root / path).stat().st_size == 0:
        fails.append(f"{path} missing or empty")
map_text = (root / "docs/migration/2026-12-18/linear-issue-map.csv").read_text() \
    if (root / "docs/migration/2026-12-18/linear-issue-map.csv").exists() else ""
rows = [line for line in map_text.splitlines() if line.strip()]
if len(rows) != 100:
    fails.append(f"linear-issue-map.csv expected 100 lines (header+99), got {len(rows)}")
print("FAIL", fails) if fails else print("github_partial_migration PASS")
sys.exit(1 if fails else 0)
