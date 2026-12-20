# #266 regression: QA gate must not hang silently to the 20m job timeout
# (CI 50316780050 cancelled, zero output 19m39s).
import pathlib, sys
root = pathlib.Path(__file__).resolve().parents[2]
qa = (root/'scripts/qa_gate.mjs').read_text()
ci = (root/'.github/workflows/ci.yml').read_text()
checks = {
 'deadline': 'QA_DEADLINE_MS' in qa and 'checkDeadline' in qa,
 'progress-log': 'QA cell' in qa,
 'bounded-nav': 'timeout:45000' not in qa and 'setDefaultNavigationTimeout(30000)' in qa,
 'bounded-evaluate': 'setDefaultTimeout(15000)' in qa,
 'step-timeout': 'timeout-minutes: 15' in ci.split('Run QA gate')[0].split('qa:')[-1] or "QA_DEADLINE_MS: '720000'" in ci,
 'required-job-name-kept': 'name: QA gate (Playwright)' in ci,
 # Issue #382: device-checker lock select effect depends on the model
 # sibling input; probe must set a model first (user journey), not
 # exempt the select from the no-effect check.
 'device-checker-model-context': 'data-cpui-device-check' in qa and 'cpui-device-model' in qa and 'select-no-effect' in qa,
}
bad = [k for k,v in checks.items() if not v]
print('qa_gate_timeout', 'FAIL '+','.join(bad) if bad else f'ok ({len(checks)} checks)')
sys.exit(1 if bad else 0)
