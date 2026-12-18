#!/usr/bin/env python3
import json, sys
# Input: JSON list of deployments {lead_time_hours, failed, recovery_hours}
data=json.load(sys.stdin) if not sys.stdin.isatty() else []
def avg(k):
    v=[d[k] for d in data if isinstance(d.get(k),(int,float))]
    return round(sum(v)/len(v),2) if v else 'unknown'
print(json.dumps({'deployments':len(data),'lead_time_hours_avg':avg('lead_time_hours'),'change_failure_rate':round(sum(1 for d in data if d.get('failed'))/len(data),3) if data else 'unknown','recovery_hours_avg':avg('recovery_hours')}))
