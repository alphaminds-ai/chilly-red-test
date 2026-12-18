# SPEC-053 Keep/Fix/Rebuild gate
Given a surface trips Tier 1 (>=10 open defects, >=2 P1, >=3 escapes,
repair>=rebuild, validated <20%), when any agent finds it, then same
cycle escalate Coordinator+Architect+Product+Gemini, pause non-critical
patching, decide keep/fix/rebuild <=48h, record GitHub issue + Minutes.
Fix only timeboxed <=3d code-level with failing test; architectural or
repair>=rebuild rebuilds that layer only. Live parked, dry-run ON.
Doc: docs/KEEP-FIX-REBUILD-DECISION-TREE.md
