import pathlib,sys
r=pathlib.Path(__file__).parents[2]; fails=[]
spec=(r/'specs/025-loop-closure.md').read_text()
for k in ['22 active','In Review','agent/<slug>','stale','destination-detail','SKIP-LOGGED-IN','Scrum pickup','ONLY validated Done','daily DAST']:
 if k not in spec: fails.append(k)
qa=(r/'scripts/qa_gate.mjs').read_text()
for k in ['/destination/united-arab-emirates/','plan-card-missing','SKIP-LOGGED-IN']:
 if k not in qa: fails.append('qa '+k)
for f in ['docs/DEVSECOPS-AUTONOMOUS-LOOP.md','docs/CONTINUOUS-QA-ACTIVITY-TRACKER.md']:
 if '25 agents' in (r/f).read_text(): fails.append('roster '+f)
print('FAIL',fails) if fails else print('loop closure pass')
sys.exit(1 if fails else 0)
