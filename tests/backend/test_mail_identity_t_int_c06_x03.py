#!/usr/bin/env python3
"""T-INT-C06 / T-INT-X03 (#105): role-mail From/Reply-To identity.

Acceptance (docs/support-role-mail-identity-105.md role map):
- email-code login: From accounts@chilly.red, Reply-To support@chilly.red,
  code expiry + rate limit present in login plugin (T-INT-C06)
- orders: From orders@, Reply-To support@; support: support@/support@;
  partners: partners@/partners@; marketing gated off until alignment (T-INT-X03)
- role addresses only, never a personal address; native WP filters only.
- wp_mail headers may be a string, an array of lines, or an array with
  embedded newlines: the mail-type tag and the marketing gate must work
  in every shape, and unknown/untagged mail must fail closed to the
  support@ role identity instead of keeping a personal From.

Behavioral checks execute the real plugin under PHP (CI provides PHP);
a missing PHP binary or a missing login plugin is a loud FAIL, never a
silent skip.
"""
import pathlib, re, shutil, subprocess, sys, tempfile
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
# Login expiry/rate-limit are T-INT-C06 acceptance: absence fails loudly.
if not LOGIN.exists():
    fails.append('T-INT-C06 login plugin missing, expiry/rate-limit unverifiable')
else:
    login = LOGIN.read_text()
    if '10 * MINUTE_IN_SECONDS' not in login:
        fails.append('T-INT-C06 login code expiry missing')
    if 'csl_magic_rate_' not in login:
        fails.append('T-INT-C06 login code rate limit missing')
    # Issue #105 header proof 2026-12-20: staging login-code mail arrived
    # From Chilly <support@chilly.red>. The sender must tag itself as the
    # accounts role so chilly-mail-identity enforces the role map, and a
    # stored support@ From config must never win over the role map.
    if 'X-Chilly-Mail-Type: accounts' not in login:
        fails.append('login-code sender does not tag X-Chilly-Mail-Type: accounts')

HARNESS = r'''<?php
define('ABSPATH', '/tmp/');
$GLOBALS['marketing_enabled'] = 'no';
function add_filter(...$a) { return true; }
function get_option($k, $d = false) {
    return $k === 'chilly_mail_identity_marketing_enabled'
        ? $GLOBALS['marketing_enabled'] : $d;
}
// Stubs for executing the real login-code sender (argv[2]) below.
function add_action(...$a) { return true; }
function remove_action(...$a) { return true; }
function add_shortcode(...$a) { return true; }
function register_activation_hook(...$a) { return true; }
function register_deactivation_hook(...$a) { return true; }
function sanitize_email($e) { return trim((string) $e); }
function sanitize_text_field($t) { return trim((string) $t); }
function esc_html($t) { return htmlspecialchars((string) $t, ENT_QUOTES); }
function get_site_option($k, $d = false) {
    // Exact staging shape behind the 2026-12-20 header FAIL: stored
    // config says From Chilly <support@chilly.red>, Reply-To support@.
    return $k === 'chilly_social_login'
        ? ['magiclink' => ['enabled' => 'yes', 'include_link' => 'no',
                           'from_name' => 'Chilly',
                           'from_email' => 'support@chilly.red',
                           'reply_to' => 'support@chilly.red']]
        : $d;
}
$GLOBALS['captured_mail'] = null;
function wp_mail($to, $subject, $message, $headers = []) {
    $GLOBALS['captured_mail'] = ['to' => $to, 'subject' => $subject,
                                 'message' => $message, 'headers' => $headers];
    return true;
}
require $argv[1];
$fails = [];
function check($label, $cond) { global $fails; if (!$cond) $fails[] = $label; }
function values($headers, $name) {
    $out = [];
    foreach ((array) $headers as $h) {
        if (preg_match('/^\s*' . preg_quote($name, '/') . '\s*:\s*(.*)$/i', $h, $m)) $out[] = trim($m[1]);
    }
    return $out;
}
function identity($headers) {
    return Chilly_Mail_Identity::apply_role_identity(['headers' => $headers])['headers'];
}
function gate($headers) {
    return Chilly_Mail_Identity::marketing_gate(null, ['headers' => $headers]);
}
$personal = 'Person <person@example.com>';

// FAIL 1 shape: string headers must not hide the tag behind another line.
check('string marketing gated',
    gate("Content-Type: text/html\nX-Chilly-Mail-Type: marketing") === false);
check('string CRLF marketing gated',
    gate("Content-Type: text/html\r\nX-Chilly-Mail-Type: marketing\r\n") === false);
$h = identity("Content-Type: text/html\r\nX-Chilly-Mail-Type: orders\r\nFrom: $personal");
check('string orders From', values($h, 'From') === ['Chilly Orders <orders@chilly.red>']);
check('string orders Reply-To', values($h, 'Reply-To') === ['support@chilly.red']);
check('string tag stripped', values($h, 'X-Chilly-Mail-Type') === []);
check('string other headers kept', values($h, 'Content-Type') === ['text/html']);
// Array element with embedded newline is the same bypass in array shape.
check('embedded-newline marketing gated',
    gate(["Content-Type: text/html\nX-Chilly-Mail-Type: marketing"]) === false);
$h = identity(["X-Chilly-Mail-Type: accounts\nFrom: $personal"]);
check('embedded-newline accounts From',
    values($h, 'From') === ['Chilly Accounts <accounts@chilly.red>']);
// A second marketing tag beside another tag still gates and wins.
check('duplicate-tag marketing gated',
    gate(['X-Chilly-Mail-Type: support', 'X-Chilly-Mail-Type: marketing']) === false);
$h = identity(['X-Chilly-Mail-Type: support', 'X-Chilly-Mail-Type: marketing']);
check('duplicate-tag marketing identity', values($h, 'From') === ['Chilly <support@chilly.red>']);
// Case/whitespace variants of the tag still parse.
$h = identity("x-chilly-mail-type :  Partners ");
check('tag case/space variant', values($h, 'From') === ['Chilly Partners <partners@chilly.red>']
    && values($h, 'Reply-To') === ['partners@chilly.red']);

// FAIL 2 shape: unknown/untagged mail fails closed to support@.
$h = identity(['X-Chilly-Mail-Type: bogus', "From: $personal", 'Reply-To: person@example.com']);
check('unknown type fails closed', values($h, 'From') === ['Chilly Support <support@chilly.red>']
    && values($h, 'Reply-To') === ['support@chilly.red']);
$h = identity(["From: $personal", 'Reply-To: person@example.com']);
check('untagged personal fails closed', values($h, 'From') === ['Chilly Support <support@chilly.red>']
    && values($h, 'Reply-To') === ['support@chilly.red']);
$h = identity([]);
check('no headers fails closed', values($h, 'From') === ['Chilly Support <support@chilly.red>']
    && values($h, 'Reply-To') === ['support@chilly.red']);
// Exact known-role From is kept with its mapped Reply-To.
$h = identity(['From: Chilly Accounts <accounts@chilly.red>', 'Reply-To: person@example.com']);
check('untagged role From kept', values($h, 'From') === ['Chilly Accounts <accounts@chilly.red>']
    && values($h, 'Reply-To') === ['support@chilly.red']);
// Substring / display-name lookalikes are not role senders.
$h = identity(['From: <accounts@chilly.red.evil.example>']);
check('substring role spoof fails closed',
    values($h, 'From') === ['Chilly Support <support@chilly.red>']);
$h = identity(['From: accounts@chilly.red <person@example.com>']);
check('display-name role spoof fails closed',
    values($h, 'From') === ['Chilly Support <support@chilly.red>']);
// Tagged mail replaces duplicate From/Reply-To with exactly one each.
$h = identity(['X-Chilly-Mail-Type: accounts', "From: $personal",
               'Reply-To: a@example.com', 'Reply-To: b@example.com']);
check('tagged duplicates replaced', values($h, 'From') === ['Chilly Accounts <accounts@chilly.red>']
    && values($h, 'Reply-To') === ['support@chilly.red']);
// Marketing gate opens only when explicitly enabled.
$GLOBALS['marketing_enabled'] = 'yes';
check('marketing enabled passes gate',
    gate("X-Chilly-Mail-Type: marketing") === null);
$GLOBALS['marketing_enabled'] = 'no';
// WooCommerce headers: string shape, personal Reply-To replaced.
$woo = Chilly_Mail_Identity::woo_headers("Content-Type: text/html\r\nReply-To: person@example.com");
check('woo string Reply-To', values(explode("\n", $woo), 'Reply-To') === ['support@chilly.red']);

// Real login-code sender under the staging stored config above: raw
// headers must already be the accounts role (correct even if the
// identity plugin were inactive), tagged accounts, subject clean;
// after the identity filter the tag is stripped and identity holds.
require $argv[2];
$send = new ReflectionMethod('Chilly_Social_Login', 'send_login_email');
$send->setAccessible(true);
check('login sender returns sent', $send->invoke(null, 'user@example.com', '123456', '') === true);
$mail = $GLOBALS['captured_mail'];
check('login subject clean', $mail !== null
    && $mail['subject'] === 'Your Chilly login code'
    && strpos($mail['subject'], '123456') === false);
$raw = $mail['headers'] ?? [];
check('login raw From accounts', values($raw, 'From') === ['Chilly Accounts <accounts@chilly.red>']);
check('login raw Reply-To support', values($raw, 'Reply-To') === ['support@chilly.red']);
check('login raw tagged accounts', values($raw, 'X-Chilly-Mail-Type') === ['accounts']);
$final = identity($raw);
check('login final From accounts', values($final, 'From') === ['Chilly Accounts <accounts@chilly.red>']);
check('login final Reply-To support', values($final, 'Reply-To') === ['support@chilly.red']);
check('login final tag stripped', values($final, 'X-Chilly-Mail-Type') === []);

if ($fails) { echo 'FAIL behavioral: ' . implode('; ', $fails) . "\n"; exit(1); }
echo "PASS behavioral mail identity\n";
'''

php = shutil.which('php')
if php is None:
    fails.append('php binary missing, behavioral mail-identity checks cannot run')
else:
    with tempfile.TemporaryDirectory() as td:
        harness = pathlib.Path(td) / 'harness.php'
        harness.write_text(HARNESS)
        r = subprocess.run([php, str(harness), str(PLUGIN), str(LOGIN)],
                           capture_output=True, text=True, timeout=60)
        if r.returncode != 0 or 'PASS behavioral' not in r.stdout:
            fails.append('behavioral harness: ' + (r.stdout + r.stderr).strip()[-800:])

if fails:
    print('FAIL T-INT-C06/T-INT-X03: ' + '; '.join(fails)); sys.exit(1)
print('PASS T-INT-C06/T-INT-X03 role-mail identity map, filters, marketing gate, behavioral string/unknown/personal cases')
