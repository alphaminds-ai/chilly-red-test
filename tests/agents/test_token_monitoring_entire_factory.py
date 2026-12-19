#!/usr/bin/env python3
import pathlib,subprocess,sys,json
root=pathlib.Path(__file__).resolve().parents[2]
fails=[]
spec=(root/'specs/051-token-monitoring-entire-factory.md').read_text() if (root/'specs/051-token-monitoring-entire-factory.md').exists() else ''
doc=(root/'docs/TOKEN-MONITORING.md').read_text() if (root/'docs/TOKEN-MONITORING.md').exists() else ''
for k in ['Line A','Stage 6','Stage 7','coordinator','tracker','dashboard','proxy','validated outcome','200%']:
    if k not in spec+doc: fails.append(f'missing {k}')
r=subprocess.run([sys.executable,'scripts/token_monitor.py','budgets'],capture_output=True,text=True,cwd=root)
if r.returncode: fails.append('budgets fail '+r.stdout[-300:])
else:
    b=json.loads(r.stdout)['budgets']
    for k in ['stage1','stage2','stage3','stage4','stage5','stage6','stage7','coordinator','tracker','dashboard']:
        if k not in b: fails.append(f'budget missing {k}')
r=subprocess.run([sys.executable,'scripts/token_monitor.py','check','--scope','stage3','--used','50000'],capture_output=True,text=True,cwd=root)
if r.returncode or json.loads(r.stdout)['alert']!='stop-replan': fails.append('alert 200 fail')
r=subprocess.run([sys.executable,'scripts/token_monitor.py','report','--used','{"stage1":4000,"stage6":10000}','--validated','1'],capture_output=True,text=True,cwd=root)
if r.returncode or json.loads(r.stdout)['tokens_per_validated_outcome']!=14000: fails.append('report fail')
print('FAIL',fails) if fails else print('token monitoring entire factory pass')
sys.exit(1 if fails else 0)
