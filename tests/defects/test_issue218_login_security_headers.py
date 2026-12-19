#!/usr/bin/env python3
"""Issue #218 wp-login.php security headers contract (fp:230a607457c3).

Staging probe 2026-12-20 (backend): a request that reaches WordPress
(curl/Wget user agent) returns the full host header set on
/wp-login.php, but a browser user agent from a datacentre egress is
intercepted before WordPress by the LiteSpeed reCAPTCHA bot
verification page (/.lsrecap/recaptcha), which carries only
X-Frame-Options + Cache-Control. No repo code can add headers to
that hosting interstitial; that part is a hosting/Cloudflare blocker
recorded on #218.

Repo-owned slice: WordPress itself must emit the same security
header set on the login screen (login_init) so wp-login.php never
depends solely on host/edge configuration, without duplicating a
header PHP already sent and without breaking captcha/translate
(CSP keeps the host allowances). Live header proof on the deployed
head remains validator-owned; provisioning dry-run ON, no order.
"""
import pathlib, sys
root = pathlib.Path(__file__).resolve().parents[2]
fails = []
def read(path):
    p = root / path
    if not p.exists():
        fails.append(f"{path} missing"); return ""
    return p.read_text()

g = read("wp-content/plugins/chilly-premium-ui/includes/guards.php")
slice218 = ""
if "cpui_guard_login_security_headers" in g:
    slice218 = g.split("cpui_guard_login_security_headers", 1)[-1][:4000]
else:
    fails.append("cpui_guard_login_security_headers missing from guards.php")

if "add_action( 'login_init', 'cpui_guard_login_security_headers'" not in g:
    fails.append("login headers must hook login_init (send_headers never fires on wp-login.php)")

for needle in [
    "Strict-Transport-Security", "max-age=31536000; includeSubDomains",
    "Content-Security-Policy",
    "default-src 'self'",
    "object-src 'none'",
    "frame-ancestors 'self'",
    "https://challenges.cloudflare.com",
    "https://hcaptcha.com",
    "https://www.google.com",
    "X-Content-Type-Options", "nosniff",
    "Referrer-Policy", "strict-origin-when-cross-origin",
    "Permissions-Policy", "camera=(), microphone=(), geolocation=(), payment=(self), usb=(), interest-cohort=()",
]:
    if needle not in slice218:
        fails.append(f"login header set missing: {needle}")

# Never duplicate a header PHP already sent; never send after output.
if "headers_list()" not in slice218:
    fails.append("must check headers_list() before sending (no duplicates)")
if "headers_sent()" not in slice218:
    fails.append("must bail when headers_sent()")
# HSTS only over HTTPS.
if "is_ssl()" not in slice218:
    fails.append("HSTS must be gated on is_ssl()")

run = read("tests/run.py")
if "test_issue218_login_security_headers" not in run:
    fails.append("tests/run.py must wire test_issue218_login_security_headers")
print("FAIL", fails) if fails else print("issue218 login security headers contracts pass")
sys.exit(1 if fails else 0)
