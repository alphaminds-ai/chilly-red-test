#!/usr/bin/env python3
"""ALP-85: staging-only checkout diagnostics must be safe and bounded."""
import pathlib, sys
root = pathlib.Path(__file__).resolve().parents[2]
p = root / "wp-content/mu-plugins/chilly-alp85-diagnostics.php"
fails = []
if not p.exists():
    fails.append("diagnostics mu-plugin missing")
else:
    s = p.read_text()
    for needle in [
        "test.blackbyte.net",
        "/cart/",
        "/checkout/",
        "/my-account/",
        "dirname(ABSPATH)",
        "alp85-diagnostics.txt",
        "REQUEST_TIME_FLOAT",
        "num_queries",
        "memory_get_peak_usage",
        "error_get_last",
        "1.5",
        "262144", "request_id", "phase", "query_callers", "save_queries", "marks", "http_hosts", "pre_http_request", "http_api_debug", "rename($log", "$log . '.1'",
    ]:
        if needle not in s:
            fails.append(f"missing {needle}")
    for banned in ["QUERY_STRING", "$_GET", "$_POST", "$_COOKIE", "chilly.red"]:
        if banned in s:
            fails.append(f"banned {banned}")
run = (root / "tests/run.py").read_text()
if "test_alp85_checkout_diagnostics" not in run:
    fails.append("test not wired into tests/run.py")
print("FAIL", fails) if fails else print("ALP-85 diagnostics guard pass")
sys.exit(1 if fails else 0)
