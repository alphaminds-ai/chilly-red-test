# SPEC-060 Gemini retired/removed (Sohail, 2026-12-18 18:02 Asia/Dubai)

Supersedes SPEC-056 (dormant, not deleted), which is retained as historical
record. Live parked, dry-run ON. Issue #225.

Given Sohail directed removal (not dormancy), when the factory assigns,
reviews, escalates or wakes agents, then Gemini is absent from the roster
(22 -> 21 active), `agents/gemini.md` is deleted, CODEOWNERS has no Gemini
lines, no open issue/PR carries a Gemini label, and dispatcher/watchdog
(`scripts/idle_watchdog.py` KNOWN, no DORMANT lane) never spawn or notify it.
The Gemini API is not called.

Owners replacing Gemini: continuous improvement/PIP = Muse Coordinator +
Architect/Product/Quality; blocker way-outs = Coordinator + Architect;
reviews = protected owners Architect/Quality/Security/Defect Hunter/
Frontend/Integration/Product; keep/fix/rebuild escalation = Coordinator +
Architect + Product. PR #242 owners Coordinator+Product; PR #243 owners
Quality+Frontend; both stay open for those owners.

Historical specs/evidence mentioning Gemini are labelled
retired/superseded and retained unaltered below their banners; history is
not rewritten. Reactivation would require Sohail's explicit new-agent
approval plus latest-model verification.

Test: `tests/agents/test_gemini_retired.py`, wired in `tests/run.py`
(roster, charter absence, CODEOWNERS, watchdog KNOWN/DORMANT, pull-wiring
next-owner, registry active-21 list).
