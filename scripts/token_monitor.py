#!/usr/bin/env python3
"""SPEC-051 token monitoring entire factory. Proxy estimate only, labelled."""
import argparse, json, sys
BUDGETS={"stage1":8000,"stage2":10000,"stage3":25000,"stage4":5000,"stage5":5000,
"stage6":20000,"stage6_functional":5000,"stage6_security":5000,"stage6_defect":5000,"stage6_frontend":5000,
"stage7":5000,"coordinator":3000,"tracker":2000,"dashboard":1000,"status":2000}
LINES={"line_a":["stage1","stage2","stage3","stage4","stage5"],"line_b":["stage6"],"line_c":["stage7"],
"control":["coordinator","tracker","dashboard","status"]}
def alert(pct):
    return "stop-replan" if pct>=200 else "coordinator-review" if pct>=150 else "flag" if pct>=100 else "warn" if pct>=75 else "ok"
def check(scope,used):
    b=BUDGETS[scope]; pct=round(100*used/b,1)
    return {"scope":scope,"used_proxy":used,"budget":b,"pct":pct,"alert":alert(pct),"label":"proxy estimate"}
def main():
    p=argparse.ArgumentParser(); s=p.add_subparsers(dest="cmd",required=True)
    s.add_parser("budgets")
    c=s.add_parser("check"); c.add_argument("--scope",required=True,choices=sorted(BUDGETS)); c.add_argument("--used",type=int,required=True)
    r=s.add_parser("report"); r.add_argument("--used",required=True,help='JSON map scope->proxy tokens'); r.add_argument("--validated",type=int,default=0)
    a=p.parse_args()
    if a.cmd=="budgets":
        print(json.dumps({"budgets":BUDGETS,"lines":LINES,"label":"proxy estimate"},indent=2)); return 0
    if a.cmd=="check":
        print(json.dumps(check(a.scope,a.used),indent=2)); return 0
    used=json.loads(a.used); rows=[check(k,int(v)) for k,v in used.items() if k in BUDGETS]
    total=sum(r["used_proxy"] for r in rows)
    out={"label":"proxy estimate","rows":rows,"total_proxy":total,
         "tokens_per_validated_outcome":round(total/a.validated) if a.validated else None,
         "alerts":{x:sum(1 for r in rows if r["alert"]==x) for x in ("warn","flag","coordinator-review","stop-replan")}}
    print(json.dumps(out,indent=2)); return 0
if __name__=="__main__": sys.exit(main())
