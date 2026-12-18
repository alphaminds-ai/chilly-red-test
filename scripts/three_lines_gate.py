#!/usr/bin/env python3
import json,sys
CAPS={"build_to_validation":6,"validation_active":3,"release":2}
def decide(q):
    if q.get("unvalidated_release",0)>0: return "BLOCK unvalidated release"
    if q.get("build_to_validation",0)>=CAPS["build_to_validation"]: return "BACKPRESSURE stop new build artifacts, escalate oldest validation"
    if q.get("validation_active",0)>=CAPS["validation_active"]: return "QUEUE validation active cap reached"
    if q.get("release",0)>=CAPS["release"]: return "QUEUE release cap reached"
    return "FLOW pull next artifact"
if __name__=="__main__":
    q=json.loads(sys.argv[1]) if len(sys.argv)>1 else {}
    print(decide(q))
