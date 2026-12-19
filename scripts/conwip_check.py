#!/usr/bin/env python3
"""SPEC-043/055 CONWIP gate. Decision cards are records, not active work:
exclude type:decision / [decision] titles from CONWIP and station caps.
Input: issue-summary JSON file (org CLI) or stdin. Exit 1 on cap breach."""
import json, sys
CAPS={"conwip":9,"station:build":3,"station:quality":3,"station:design":2,"station:platform":2}
def is_decision(a):
 return "type:decision" in a.get("labels",[]) or a.get("title","").lstrip().lower().startswith("[decision]")
def check(active):
 work=[a for a in active if not is_decision(a)]
 counts={"conwip":len(work)}
 for a in work:
  for l in a.get("labels",[]):
   if l in CAPS: counts[l]=counts.get(l,0)+1
 breaches={k:(v,CAPS[k]) for k,v in counts.items() if v>CAPS[k]}
 return {"active_work":len(work),"decision_cards_excluded":len(active)-len(work),
         "counts":counts,"caps":CAPS,"breaches":breaches,
         "work":[a["number"] for a in work]}
if __name__=="__main__":
 data=json.load(open(sys.argv[1])) if len(sys.argv)>1 else json.load(sys.stdin)
 out=check(data.get("active",[])); print(json.dumps(out))
 sys.exit(1 if out["breaches"] else 0)
