#!/usr/bin/env python3
"""ALP-85: wired availability/TTFB budget gate must catch 503 + spikes."""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parents[2] / "scripts"))
from alp85_availability_probe import PATHS, BUDGETS, evaluate, p95

fails = []
paths = [p for p, _ in PATHS]
for required in ["/my-account/", "/cart/", "/checkout/", "/privacy-policy/"]:
    if required not in paths:
        fails.append(f"defined crawl missing {required}")
if BUDGETS != {"cached": 2.0, "woo": 2.5}:
    fails.append(f"budgets drifted: {BUDGETS}")
if p95([1.0] * 19 + [9.0]) != 1.0 or p95([0.5, 3.0]) != 3.0:
    fails.append("p95 calculation wrong")

good = [{"path": p, "cls": c, "status": 200, "ttfb_s": 1.0} for p, c in PATHS]
ok, f, _ = evaluate(good)
if not ok:
    fails.append(f"clean sample should pass: {f}")

spike = [dict(s) for s in good]
spike[2] = {"path": "/cart/", "cls": "woo", "status": 503, "ttfb_s": 12.0}
ok, f, _ = evaluate(spike)
if ok or not any("503" in x for x in f):
    fails.append("503 spike sample must fail")

slow = [{"path": p, "cls": c, "status": 200, "ttfb_s": 3.0} for p, c in PATHS]
ok, f, _ = evaluate(slow)
if ok or len(f) < 2:
    fails.append(f"over-budget p95 in both classes must fail: {f}")

print("FAIL", fails) if fails else print("alp85 availability probe PASS")
sys.exit(1 if fails else 0)
