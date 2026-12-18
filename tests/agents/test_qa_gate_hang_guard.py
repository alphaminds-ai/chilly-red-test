#!/usr/bin/env python3
"""Issue #274: qa_gate must log progress and bound runtime, never hang silently."""
import pathlib, sys
s = pathlib.Path('scripts/qa_gate.mjs').read_text()
checks = {
 'per-page progress log': "progress('page start '" in s and "progress('page done '" in s,
 'elapsed timestamps': 'QA-GATE [' in s,
 'default timeout': 'page.setDefaultTimeout(20000)' in s,
 'navigation timeout': 'page.setDefaultNavigationTimeout(45000)' in s,
 'launch timeout': 'chromium.launch({timeout:60000})' in s,
 'global deadline': 'QA_GATE_DEADLINE_MS' in s and 'qa-gate-deadline-exceeded' in s,
 'close timeout': "withTimeout(ctx.close()" in s,
 'evaluate timeout': 'rawEvaluate' in s and "withTimeout(rawEvaluate" in s,
 'watchdog': 'qa-gate-watchdog-deadline-exceeded' in s,
 'checks not weakened': 'QA GATE PASS' in s and 'horizontal-overflow' in s and 'SKIP-LOGGED-IN' in s,
}
bad = [k for k, v in checks.items() if not v]
if bad:
    print('FAIL qa_gate hang guard missing: ' + ', '.join(bad)); sys.exit(1)
print('PASS qa_gate hang guard: progress logging + hard timeouts + deadline')
