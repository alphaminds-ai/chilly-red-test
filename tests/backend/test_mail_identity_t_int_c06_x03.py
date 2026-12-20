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

# Issue #105 SMTP wiring (2026-12-20): accounts-type mail only must go
# out over authenticated SMTP mail.chilly.red:587 STARTTLS as
# accounts@chilly.red with envelope Sender accounts@chilly.red, so Exim
# DKIM-signs with an aligned envelope. Password comes only from the
# CHILLY_SMTP_PASS constant in the private config outside public_html
# (/home/xdev/.chilly-private/staging-mail.php); never repo/DB/logs.
for needle, label in [
    ('phpmailer_init', 'phpmailer_init SMTP hook not registered'),
    ('mail.chilly.red', 'SMTP host mail.chilly.red missing'),
    ('587', 'SMTP port 587 missing'),
    ("'tls'", 'SMTP STARTTLS (tls) missing'),
    ('isSMTP', 'PHPMailer isSMTP() not used'),
    ('SMTPAuth', 'SMTPAuth not set'),
    ('CHILLY_SMTP_PASS', 'CHILLY_SMTP_PASS constant not read'),
    ('/home/xdev/.chilly-private/staging-mail.php',
     'private staging-mail.php path missing'),
    ('->Sender', 'envelope Sender not set'),
    ('smtp_config_status', 'redacted smtp_config_status read-back missing'),
]:
    if needle not in s:
        fails.append(label)
if re.search(r"get_option\([^)]*(pass|smtp)", s, re.I):
    fails.append('SMTP password must never come from a DB option')
if re.search(r"Password\s*=\s*['\"]", s):
    fails.append('SMTP password literal in plugin source')

HARNESS = r'''<?php
define('ABSPATH', '/tmp/');
$GLOBALS['marketing_enabled'] = 'no';
$GLOBALS['hooks'] = [];
function add_filter(...$a) { $GLOBALS['hooks'][$a[0]][] = $a[1]; return true; }
function get_option($k, $d = false) {
    return $k === 'chilly_mail_identity_marketing_enabled'
        ? $GLOBALS['marketing_enabled'] : $d;
}
// Stubs for executing the real login-code sender (argv[2]) below.
function add_action(...$a) { $GLOBALS['hooks'][$a[0]][] = $a[1]; return true; }
function remove_action(...$a) {
    $GLOBALS['hooks'][$a[0]] = array_values(array_filter(
        $GLOBALS['hooks'][$a[0]] ?? [], static function ($cb) use ($a) {
            return $cb !== $a[1];
        }));
    return true;
}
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
if (($argv[3] ?? 'none') !== 'none') {
    define('CHILLY_SMTP_PRIVATE_CONFIG_FILE', $argv[3]);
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
// WP core then filters the parsed From through wp_mail_from: the
// accounts identity must survive (Gmail resend arrived support@).
check('core wp_mail_from keeps accounts',
    Chilly_Mail_Identity::default_from('accounts@chilly.red') === 'accounts@chilly.red');
check('core wp_mail_from_name keeps accounts name',
    Chilly_Mail_Identity::default_from_name('Chilly Accounts') === 'Chilly Accounts');
identity(['X-Chilly-Mail-Type: orders']);
check('core wp_mail_from keeps orders role',
    Chilly_Mail_Identity::default_from('orders@chilly.red') === 'orders@chilly.red');
identity(['From: Person <person@example.com>']);
check('core wp_mail_from fails closed personal',
    Chilly_Mail_Identity::default_from('person@example.com') === 'support@chilly.red');


// --- Issue #105 SMTP wiring: accounts-type only, private-config pass ---
class FakeMailer {
    public $Host = 'localhost'; public $Port = 25; public $SMTPSecure = '';
    public $SMTPAuth = false; public $SMTPAutoTLS = true; public $Username = ''; public $Password = '';
    public $Sender = 'xdev@blackbyte.net'; public $From = '';
    public $FromName = ''; public $Mailer = 'mail';
    public $reply_to = ['support@chilly.red']; public $AltBody = '';
    public function isSMTP() { $this->Mailer = 'smtp'; }
}
function mailer_for($headers, $from, $name) {
    identity($headers);
    // WP core sequence (issue #105 Gmail FAIL 2026-12-20): wp_mail()
    // parses the From header, then applies wp_mail_from /
    // wp_mail_from_name filters to the parsed values before
    // phpmailer_init. Simulate exactly that; bypassing it hid the bug
    // where default_from() unconditionally returned support@.
    $from = Chilly_Mail_Identity::default_from($from);
    $name = Chilly_Mail_Identity::default_from_name($name);
    $m = new FakeMailer(); $m->From = $from; $m->FromName = $name;
    $cbs = $GLOBALS['hooks']['phpmailer_init'] ?? [];
    check('phpmailer_init hook registered', $cbs !== []);
    foreach ($cbs as $cb) call_user_func($cb, $m);
    return $m;
}
$with_pass = (($argv[3] ?? 'none') !== 'none');
$m = mailer_for(['X-Chilly-Mail-Type: accounts'], 'accounts@chilly.red', 'Chilly Accounts');
if ($with_pass) {
    check('accounts uses SMTP', $m->Mailer === 'smtp');
    check('accounts SMTP host', $m->Host === 'mail.chilly.red');
    check('accounts SMTP port 587', $m->Port === 587);
    check('accounts SMTP STARTTLS', $m->SMTPSecure === 'tls');
    check('accounts SMTP auth on', $m->SMTPAuth === true);
    check('accounts SMTP username', $m->Username === 'accounts@chilly.red');
    check('accounts SMTP password from private config',
        $m->Password === str_repeat('x', 8));
    check('accounts envelope Sender', $m->Sender === 'accounts@chilly.red');
    // Flag is consumed: a second phpmailer_init with no fresh accounts
    // identity must not reuse SMTP even if From says accounts@.
    $m2 = new FakeMailer(); $m2->From = 'accounts@chilly.red';
    foreach ($GLOBALS['hooks']['phpmailer_init'] ?? [] as $cb) {
        call_user_func($cb, $m2);
    }
    check('SMTP flag consumed after one send', $m2->Mailer === 'mail'
        && $m2->Sender === 'xdev@blackbyte.net');
    // Untagged mail already From exact accounts@ (login shape) also wires.
    $m3 = mailer_for(['From: Chilly Accounts <accounts@chilly.red>'],
        'accounts@chilly.red', 'Chilly Accounts');
    check('untagged accounts From uses SMTP', $m3->Mailer === 'smtp'
        && $m3->Sender === 'accounts@chilly.red');
    // Defence in depth: bypassing the core From filters, an accounts
    // identity whose transport From is not accounts@ is not wired.
    identity(['X-Chilly-Mail-Type: accounts']);
    $m4 = new FakeMailer(); $m4->From = 'support@chilly.red';
    foreach ($GLOBALS['hooks']['phpmailer_init'] ?? [] as $cb) {
        call_user_func($cb, $m4);
    }
    check('From mismatch not wired', $m4->Mailer === 'mail'
        && $m4->Sender === 'xdev@blackbyte.net');
} else {
    check('no private password: accounts transport unchanged',
        $m->Mailer === 'mail' && $m->Host === 'localhost'
        && $m->Sender === 'xdev@blackbyte.net' && $m->Password === '');
}
check('accounts From unchanged', $m->From === 'accounts@chilly.red'
    && $m->FromName === 'Chilly Accounts');
check('accounts Reply-To unchanged', $m->reply_to === ['support@chilly.red']);
// Other mail types keep the existing transport untouched.
foreach ([['orders', 'orders@chilly.red', 'Chilly Orders'],
          ['support', 'support@chilly.red', 'Chilly Support'],
          ['partners', 'partners@chilly.red', 'Chilly Partners'],
          ['marketing', 'support@chilly.red', 'Chilly']] as [$t, $f, $n]) {
    $o = mailer_for(["X-Chilly-Mail-Type: $t"], $f, $n);
    check("$t transport unchanged", $o->Mailer === 'mail'
        && $o->Host === 'localhost' && $o->Port === 25
        && $o->SMTPAuth === false && $o->Username === ''
        && $o->Password === '' && $o->Sender === 'xdev@blackbyte.net'
        && $o->From === $f && $o->FromName === $n);
}
$o = mailer_for(["From: $personal"], 'support@chilly.red', 'Chilly Support');
check('untagged personal transport unchanged', $o->Mailer === 'mail'
    && $o->Sender === 'xdev@blackbyte.net');
// Redacted read-back: config present, password boolean only.
$status = Chilly_Mail_Identity::smtp_config_status();
check('status host/port/secure', ($status['host'] ?? '') === 'mail.chilly.red'
    && ($status['port'] ?? 0) === 587 && ($status['secure'] ?? '') === 'tls');
check('status user/from/envelope',
    ($status['username'] ?? '') === 'accounts@chilly.red'
    && ($status['from'] ?? '') === 'accounts@chilly.red'
    && ($status['envelope'] ?? '') === 'accounts@chilly.red');
check('status password boolean only',
    ($status['password_present'] ?? null) === $with_pass
    && strpos(json_encode($status), str_repeat('x', 8)) === false);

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
        priv = pathlib.Path(td) / '.chilly-private' / 'staging-mail.php'
        priv.parent.mkdir()
        priv.write_text("<?php define('CHILLY_SMTP_PASS', str_repeat('x', 8));")
        for mode, extra in [('with-private-pass', str(priv)),
                            ('without-private-pass', 'none')]:
            r = subprocess.run([php, str(harness), str(PLUGIN), str(LOGIN), extra],
                               capture_output=True, text=True, timeout=60)
            if r.returncode != 0 or 'PASS behavioral' not in r.stdout:
                fails.append(f'behavioral harness {mode}: '
                             + (r.stdout + r.stderr).strip()[-800:])

if fails:
    print('FAIL T-INT-C06/T-INT-X03: ' + '; '.join(fails)); sys.exit(1)
print('PASS T-INT-C06/T-INT-X03 role-mail identity map, filters, marketing gate, behavioral string/unknown/personal cases, accounts-only SMTP wiring (private-config password, other types unchanged)')
