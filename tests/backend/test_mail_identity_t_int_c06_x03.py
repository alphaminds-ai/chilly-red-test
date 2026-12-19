#!/usr/bin/env python3
"""T-INT-C06 / T-INT-X03 (#105): role-mail From/Reply-To identity.

Acceptance (docs/support-role-mail-identity-105.md role map):
- email-code login: From accounts@chilly.red, Reply-To support@chilly.red,
  code expiry + rate limit present in login plugin (T-INT-C06)
- orders: From orders@, Reply-To support@; support: support@/support@;
  partners: partners@/partners@; marketing gated off until alignment (T-INT-X03)
- role addresses only, never a personal address; native WP filters only.
"""
import pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parents[2]
PLUGIN = ROOT / 'wp-content/plugins/chilly-mail-identity/chilly-mail-identity.php'
LOGIN = ROOT / 'wp-content/plugins/chilly-social-login/chilly-social-login.php'
fails = []
if not PLUGIN.exists():
    print('FAIL T-INT-C06/T-INT-X03 chilly-mail-identity plugin missing'); sys.exit(1)
s = PLUGIN.read_text()
for role, frm, reply in [
    ('accounts', 'accounts@chilly.red', 'support@chilly.red'),
    ('orders', 'orders@chilly.red', 'support@chilly.red'),
    ('support', 'support@chilly.red', 'support@chilly.red'),
    ('partners', 'partners@chilly.red', 'partners@chilly.red'),
]:
    if frm not in s or reply not in s:
        fails.append(f'role map missing {role}: {frm} -> {reply}')
for hook in ('wp_mail_from', 'wp_mail_from_name', 'wp_mail',
             'woocommerce_email_from_address', 'pre_wp_mail'):
    if hook not in s:
        fails.append(f'native filter not registered: {hook}')
if 'Reply-To' not in s:
    fails.append('Reply-To header never set')
if 'marketing' not in s or 'chilly_mail_identity_marketing_enabled' not in s:
    fails.append('marketing gate (DKIM/SPF/DMARC alignment) missing')
# Role addresses only: no personal-looking local parts in defaults.
for bad in re.findall(r'[\w.+-]+@chilly\.red', s):
    if bad.split('@')[0] not in ('accounts','orders','support','partners',
                                  'contact','admin','billing','noreply','privacy'):
        fails.append(f'non-role address in plugin: {bad}')
if LOGIN.exists():
    login = LOGIN.read_text()
    if '10 * MINUTE_IN_SECONDS' not in login:
        fails.append('T-INT-C06 login code expiry missing')
    if 'csl_magic_rate_' not in login:
        fails.append('T-INT-C06 login code rate limit missing')
if fails:
    print('FAIL T-INT-C06/T-INT-X03: ' + '; '.join(fails)); sys.exit(1)
print('PASS T-INT-C06/T-INT-X03 role-mail identity map, filters, marketing gate')
