import pathlib,sys
r=pathlib.Path(__file__).parents[2]; fails=[]
spec=(r/'specs/027-quality-security-parallel-gate.md').read_text() if (r/'specs/027-quality-security-parallel-gate.md').exists() else ''
for k in ['parallel','WIP cap 3','qa-playwright','pentest-security','defect-hunter','In Review first','Done only','Gemini way-out']:
 if k not in spec: fails.append('spec027 '+k)
ci=(r/'.github/workflows/ci.yml').read_text()
if 'needs: quality' in ci: fails.append('ci qa serial needs quality')
if 'python3 tests/run.py' not in ci: fails.append('ci missing tests/run.py')
if "vars.QA_BASE_URL || 'https://test.blackbyte.net'" not in ci: fails.append('ci QA_BASE_URL silent-skip')
sec=(r/'.github/workflows/security.yml').read_text()
if 'pull_request:' not in sec: fails.append('security not on PR')
qa=(r/'scripts/qa_gate.mjs').read_text()
for k in ['plan-card-click','plan-card-not-selected','checkout-journey']:
 if k not in qa: fails.append('qa_gate '+k)
s26=(r/'specs/026-execution-handoff-binding.md').read_text()
if 'parallel' not in s26 or 'pentest-security' not in s26: fails.append('spec026 parallel validators')
print('FAIL',fails) if fails else print('quality-security parallel gate pass')
sys.exit(1 if fails else 0)
