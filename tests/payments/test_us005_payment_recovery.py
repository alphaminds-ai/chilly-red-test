#!/usr/bin/env python3
"""US-005 (#145): run the PHP unit test when php exists (CI sets up PHP 8.2);
otherwise static contract checks only, reported as such — never fake a pass."""
import pathlib, shutil, subprocess, sys

root = pathlib.Path(__file__).resolve().parents[2]
plugin = root / "wp-content/plugins/chilly-payments-nowpayments/chilly-payments-nowpayments.php"
spec = root / "specs/payments-us005-recovery.md"
fails = []
if not plugin.exists():
    fails.append("plugin missing: wp-content/plugins/chilly-payments-nowpayments/")
if not spec.exists():
    fails.append("spec missing: specs/payments-us005-recovery.md")
if plugin.exists():
    text = plugin.read_text()
    for needle in ("woocommerce_available_payment_gateways",
                   "chilly_payments_nowpayments_configured",
                   "hash_equals", "get_checkout_payment_url"):
        if needle not in text:
            fails.append(f"plugin missing contract: {needle}")
php = shutil.which("php")
if php and not fails:
    r = subprocess.run([php, str(root / "tests/payments/test_us005_payment_recovery.php")],
                       capture_output=True, text=True)
    print(r.stdout, end="")
    if r.returncode:
        fails.append("php unit: " + (r.stdout + r.stderr)[-500:])
elif not php:
    print("php not available locally: static contract checks only (CI runs php unit)")
print("FAIL", fails) if fails else print("us005 payments wrapper ok")
sys.exit(1 if fails else 0)
