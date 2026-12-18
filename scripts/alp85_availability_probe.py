#!/usr/bin/env python3
"""ALP-85 wired availability/TTFB regression probe (cicd-devsecops).

Defined gentle sequential crawl of staging paths that showed intermittent
503 / 12-29s TTFB. Budgets (proposed 2026-12-18 01:35 Dubai, accepted in
validator samples): 0 responses >=500, p95 TTFB <=2.0s cached/static
paths, <=2.5s WooCommerce no-cache paths, same-method measurement.
Staging only by default; never places an order or spends. Exit 1 on breach.
Usage: python3 scripts/alp85_availability_probe.py [--base URL] [--rounds N]
"""
import argparse, json, math, sys, time, urllib.request, urllib.error

PATHS = [  # (path, budget_class)
    ("/", "cached"),
    ("/my-account/", "woo"),
    ("/cart/", "woo"),
    ("/checkout/", "woo"),
    ("/privacy-policy/", "cached"),
]
BUDGETS = {"cached": 2.0, "woo": 2.5}

def p95(values):
    if not values:
        return None
    s = sorted(values)
    return s[max(0, math.ceil(0.95 * len(s)) - 1)]

def evaluate(samples):
    """samples: [{path, cls, status, ttfb_s}] -> (ok, failures, summary)"""
    failures = []
    for s in samples:
        if s["status"] >= 500 or s["status"] == 0:
            failures.append(f"{s['path']} status {s['status']}")
    summary = {}
    for cls, budget in BUDGETS.items():
        vals = [s["ttfb_s"] for s in samples if s["cls"] == cls]
        p = p95(vals)
        summary[cls] = {"n": len(vals), "p95_ttfb_s": None if p is None else round(p, 3),
                        "max_ttfb_s": None if not vals else round(max(vals), 3), "budget_s": budget}
        if p is not None and p > budget:
            failures.append(f"{cls} p95 TTFB {p:.3f}s > budget {budget}s")
    return (not failures), failures, summary

def fetch(base, path, timeout=30):
    req = urllib.request.Request(base.rstrip("/") + path,
                                 headers={"User-Agent": "chilly-alp85-probe/1.0"})
    t0 = time.monotonic()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            ttfb = time.monotonic() - t0
            r.read(2048)
            return r.status, ttfb, ""
    except urllib.error.HTTPError as e:
        return e.code, time.monotonic() - t0, ""
    except Exception as e:
        return 0, time.monotonic() - t0, f"{type(e).__name__}: {e}"

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="https://test.blackbyte.net")
    ap.add_argument("--rounds", type=int, default=2)
    a = ap.parse_args()
    if "chilly.red" in a.base and "test." not in a.base:
        print("REFUSED: live chilly.red is parked"); return 2
    samples = []
    for _ in range(a.rounds):
        for path, cls in PATHS:
            status, ttfb, error = fetch(a.base, path)
            samples.append({"path": path, "cls": cls, "status": status,
                            "ttfb_s": round(ttfb, 3), "error": error})
    ok, failures, summary = evaluate(samples)
    print(json.dumps({"base": a.base, "rounds": a.rounds, "samples": samples,
                      "summary": summary, "failures": failures, "ok": ok}, indent=1))
    return 0 if ok else 1

if __name__ == "__main__":
    sys.exit(main())
