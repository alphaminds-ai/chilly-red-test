#!/usr/bin/env python3
"""Issue #268 behavioural login-code security tests.

Runs the real plugin class under a stubbed WordPress harness (fake clock,
transients with TTL, wp_mail capture, fake $wpdb named locks, error_log
capture). No real mail, no real codes: codes are read only from the captured
stub mail body inside the harness and never printed.
"""
import pathlib, re, shutil, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
SRC = ROOT / 'wp-content/plugins/chilly-social-login/chilly-social-login.php'
fails = []
if not SRC.exists():
    print('FAIL plugin not in repo:', SRC); sys.exit(1)
s = SRC.read_text()
# Static guards: every subject assignment code-free; no attempts-left oracle.
for m in re.finditer(r"\$subject\s*=\s*([^;]+);", s):
    if '$code' in m.group(1) or '$token' in m.group(1):
        fails.append('code/token in email subject assignment')
if 'attempts left' in s:
    fails.append('verify response still reveals attempts left')
ver = re.search(r'Version:\s*([0-9.]+)', s)
if not ver or tuple(map(int, ver.group(1).split('.'))) <= (2, 4, 5):
    fails.append('plugin version not bumped above 2.4.5 (fix loop)')

php = shutil.which('php')
if not php:
    print('FAIL php binary required for behavioural harness (CI setup-php provides it)')
    sys.exit(1)

HARNESS = r'''<?php
error_reporting(E_ALL & ~E_DEPRECATED);
define('ABSPATH', '/tmp/');
define('MINUTE_IN_SECONDS', 60);
define('HOUR_IN_SECONDS', 3600);
$GLOBALS['now'] = time();
$GLOBALS['base'] = $GLOBALS['now'];
$GLOBALS['transients'] = [];
$GLOBALS['mail'] = [];
$GLOBALS['mail_fail'] = false;
$GLOBALS['users'] = [];      // email => object
$GLOBALS['users_by_id'] = [];
$GLOBALS['next_uid'] = 100;
$GLOBALS['logfile'] = tempnam(sys_get_temp_dir(), 'csl_log_');
ini_set('error_log', $GLOBALS['logfile']);
$_SERVER['REMOTE_ADDR'] = '203.0.113.7';

function apply_filters($tag, $value = null, ...$a) {
    if ($tag === 'csl_now') return $GLOBALS['now'];
    return $value;
}
function add_action(...$a) { return true; }
function remove_action(...$a) { return true; }
function add_filter(...$a) { return true; }
function add_shortcode(...$a) { return true; }
function register_activation_hook(...$a) {}
function register_deactivation_hook(...$a) {}
function do_action(...$a) {}
function get_site_option($k, $d = false) {
    return ['magiclink' => ['enabled' => 'yes', 'include_link' => 'yes',
        'from_name' => 'Chilly', 'from_email' => 'accounts@chilly.red', 'reply_to' => '']];
}
function get_option($k, $d = false) { return $d; }
function update_option(...$a) { return true; }
function update_site_option(...$a) { return true; }
function wp_salt() { return str_repeat('s', 8); }
function sanitize_email($e) { return strtolower(trim((string)$e)); }
function sanitize_text_field($v) { return is_scalar($v) ? trim((string)$v) : ''; }
function sanitize_user($u, $strict = false) { return preg_replace('/[^a-z0-9_]/i', '', (string)$u); }
function is_email($e) { return (bool)filter_var($e, FILTER_VALIDATE_EMAIL); }
function esc_html($v) { return htmlspecialchars((string)$v, ENT_QUOTES); }
function esc_attr($v) { return htmlspecialchars((string)$v, ENT_QUOTES); }
function esc_url($v) { return (string)$v; }
function home_url($p = '/') { return 'https://staging.example' . $p; }
function get_current_user_id() { return 0; }
function wp_unslash($v) { return $v; }
function wp_verify_nonce($n, $a) { return $n === 'ok'; }
function wp_nonce_field($a, $n, $r = true, $echo = true) { return '<input type="hidden" name="_wpnonce" value="ok">'; }
function get_transient($k) {
    $t = $GLOBALS['transients'][$k] ?? null;
    if (!$t) return false;
    if ($t['exp'] !== null && $GLOBALS['now'] >= $t['exp']) { unset($GLOBALS['transients'][$k]); return false; }
    return $t['v'];
}
function set_transient($k, $v, $ttl = 0) {
    $GLOBALS['transients'][$k] = ['v' => $v, 'exp' => $ttl > 0 ? $GLOBALS['now'] + $ttl : null];
    return true;
}
function delete_transient($k) { unset($GLOBALS['transients'][$k]); return true; }
function wp_mail($to, $subject, $body, $headers = []) {
    $GLOBALS['mail'][] = ['to' => $to, 'subject' => $subject, 'body' => $body];
    return !$GLOBALS['mail_fail'];
}
function get_user_by($field, $val) { return $GLOBALS['users'][strtolower((string)$val)] ?? false; }
function get_userdata($id) { return $GLOBALS['users_by_id'][(int)$id] ?? false; }
function username_exists($u) { return false; }
function get_role($r) { return $r === 'customer' ? new stdClass : null; }
function wp_generate_password($l = 12, $s = true, $x = false) { return str_repeat('x', $l); }
function is_wp_error($v) { return $v instanceof WP_Error; }
class WP_Error { public function get_error_message() { return 'err'; } }
function wp_insert_user($a) {
    $u = new stdClass; $u->ID = $GLOBALS['next_uid']++; $u->roles = [$a['role']];
    $u->user_email = $a['user_email'];
    $GLOBALS['users'][strtolower($a['user_email'])] = $u;
    $GLOBALS['users_by_id'][$u->ID] = $u;
    return $u->ID;
}
function is_multisite() { return false; }
function is_super_admin($id = 0) { return false; }
function wp_set_current_user($id) { $GLOBALS['current_uid'] = $id; }
function wp_set_auth_cookie($id, $remember = false) { $GLOBALS['auth_uid'] = $id; }
class CSLDie extends Exception { public $payload; public $status;
    public function __construct($msg, $payload = null, $status = 0) {
        parent::__construct((string)$msg); $this->payload = $payload; $this->status = $status; } }
function wp_die($msg = '') { throw new CSLDie(is_string($msg) ? $msg : 'die'); }
function wp_safe_redirect($url) { throw new CSLDie('redirect:' . $url); }
function wp_send_json_success($data = null, $status = 200) { throw new CSLDie('json_success', $data, $status); }
function wp_send_json_error($data = null, $status = 400) { throw new CSLDie('json_error', $data, $status); }
class FakeWPDB {
    public $locks = [];   // name => owner ('self'|'other')
    public $fail_mode = false;
    public $on_get_lock = null; // one-shot interleaving hook (race tests)
    public function prepare($q, ...$args) {
        foreach ($args as $a) {
            $rep = is_int($a) ? (string)$a : "'" . str_replace("'", "''", (string)$a) . "'";
            $q = preg_replace('/%[sd]/', $rep, $q, 1);
        }
        return $q;
    }
    public function get_var($q) {
        if ($this->fail_mode) return null;
        if (preg_match("/GET_LOCK\('([^']+)'/", $q, $m)) {
            if ($this->on_get_lock) { $cb = $this->on_get_lock; $this->on_get_lock = null; $cb(); }
            $owner = $this->locks[$m[1]] ?? null;
            if ($owner === 'other') return 0;
            $this->locks[$m[1]] = 'self'; return 1;
        }
        if (preg_match("/RELEASE_LOCK\('([^']+)'/", $q, $m)) {
            if (($this->locks[$m[1]] ?? null) === 'self') { unset($this->locks[$m[1]]); return 1; }
            return 0;
        }
        return null;
    }
}
$GLOBALS['wpdb'] = new FakeWPDB();

require $argv[1];

$FAIL = [];
function check($name, $cond) { global $FAIL; if (!$cond) $FAIL[] = $name; }
function reset_state() {
    $GLOBALS['now'] = $GLOBALS['base'];
    $GLOBALS['transients'] = []; $GLOBALS['mail'] = []; $GLOBALS['mail_fail'] = false;
    $GLOBALS['users'] = []; $GLOBALS['users_by_id'] = []; $GLOBALS['next_uid'] = 100;
    $GLOBALS['wpdb']->locks = []; $GLOBALS['wpdb']->fail_mode = false; $GLOBALS['wpdb']->on_get_lock = null;
    $_SERVER['REMOTE_ADDR'] = '203.0.113.7'; $_POST = [];
    file_put_contents($GLOBALS['logfile'], '');
}
function add_user($email, $roles) {
    $u = new stdClass; $u->ID = $GLOBALS['next_uid']++; $u->roles = $roles; $u->user_email = $email;
    $GLOBALS['users'][strtolower($email)] = $u; $GLOBALS['users_by_id'][$u->ID] = $u; return $u;
}
function challenge_post() {
    $iat = $GLOBALS['now'] - 10;
    $payload = '3.4.' . $iat . '.abc123nonce';
    $sig = hash_hmac('sha256', $payload, wp_salt() . '|csl-challenge');
    $_POST['csl_challenge'] = $payload . '.' . $sig;
    $_POST['csl_challenge_answer'] = '7';
    $_POST['csl_website'] = '';
}
function ajax_send($email) {
    $_POST = ['_wpnonce' => 'ok', 'chilly_magic_email' => $email];
    challenge_post();
    try { Chilly_Social_Login::ajax_send_code(); return ['ok' => false, 'msg' => 'no-die']; }
    catch (CSLDie $e) {
        return ['ok' => $e->getMessage() === 'json_success', 'status' => $e->status,
                'msg' => $e->payload['message'] ?? $e->getMessage()];
    }
}
function ajax_verify($email, $code) {
    $_POST = ['_wpnonce' => 'ok', 'chilly_code_email' => $email, 'chilly_code' => $code];
    try { Chilly_Social_Login::ajax_verify_code(); return ['ok' => false, 'msg' => 'no-die']; }
    catch (CSLDie $e) {
        return ['ok' => $e->getMessage() === 'json_success', 'status' => $e->status,
                'msg' => $e->payload['message'] ?? ($e->payload['redirect'] ?? $e->getMessage())];
    }
}
function last_code() {
    $m = end($GLOBALS['mail']);
    if (!$m || !preg_match('/letter-spacing:6px[^>]*>(\d{6})</', $m['body'], $mm)) return null;
    return $mm[1];
}
function last_token() {
    $m = end($GLOBALS['mail']);
    if (!$m || !preg_match('/chilly_magic=([a-f0-9]{64})/', $m['body'], $mm)) return null;
    return $mm[1];
}
function wrong_of($code) { return $code === '000000' ? '000001' : '000000'; }
function magic_consume($token) {
    $ref = new ReflectionMethod('Chilly_Social_Login', 'magic_consume'); $ref->setAccessible(true);
    try { $ref->invoke(null, $token); return ['ok' => false, 'msg' => 'no-die']; }
    catch (CSLDie $e) { return ['ok' => str_starts_with($e->getMessage(), 'redirect:'), 'msg' => $e->getMessage()]; }
    catch (Throwable $e) { return ['ok' => false, 'msg' => get_class($e)]; }
}
function nojs_send($email) {
    $_POST = ['_wpnonce' => 'ok', 'chilly_magic_email' => $email];
    challenge_post();
    $ref = new ReflectionMethod('Chilly_Social_Login', 'magic_request'); $ref->setAccessible(true);
    try { $ref->invoke(null); return ['ok' => false, 'msg' => 'no-die']; }
    catch (CSLDie $e) { return ['ok' => str_contains($e->getMessage(), 'Login code sent'), 'msg' => $e->getMessage()]; }
}

/* 1. Subject code-free on AJAX + resend + no-JS; auto-register sends no mail */
reset_state();
$r = ajax_send('alice@example.test'); check('ajax send ok', $r['ok']);
$c1 = last_code(); check('code captured from body', $c1 !== null);
check('ajax subject constant no code', ($GLOBALS['mail'][0]['subject'] ?? '') === 'Your Chilly login code');
$GLOBALS['now'] += 21; // past cooldown; challenge re-crafted at new now
$r = ajax_send('alice@example.test'); check('resend ok', $r['ok']);
check('resend subject constant no code', ($GLOBALS['mail'][1]['subject'] ?? '') === 'Your Chilly login code');
$c2 = last_code();
check('new request invalidates old code', !ajax_verify('alice@example.test', $c1)['ok'] || $c1 === $c2);
$mail_before = count($GLOBALS['mail']);
$v = ajax_verify('alice@example.test', $c2);
check('verify success auto-registers', $v['ok'] && isset($GLOBALS['users']['alice@example.test']));
check('auto-register sends no extra mail', count($GLOBALS['mail']) === $mail_before);
check('success single-use replay fails', !ajax_verify('alice@example.test', $c2)['ok']);
reset_state();
$r = nojs_send('bob@example.test'); check('no-js send ok', $r['ok']);
check('no-js subject constant no code', ($GLOBALS['mail'][0]['subject'] ?? '') === 'Your Chilly login code');

/* 2. Expiry boundary despite wrong attempts (wrong at +540 must not extend) */
reset_state(); ajax_send('carol@example.test'); $c = last_code();
$GLOBALS['now'] += 599;
check('correct at 9:59 passes', ajax_verify('carol@example.test', $c)['ok']);
reset_state(); ajax_send('carol@example.test'); $c = last_code();
$GLOBALS['now'] += 540;
check('wrong at 9:00 fails', !ajax_verify('carol@example.test', wrong_of($c))['ok']);
$GLOBALS['now'] += 61; // +601 from issue
check('correct at 10:01 after wrong attempt fails (no TTL extension)',
      !ajax_verify('carol@example.test', $c)['ok']);

/* 3. Magic token invalidated on resend and on code success; reverse too */
reset_state(); ajax_send('dan@example.test'); $t1 = last_token(); $c = last_code();
check('magic token issued', $t1 !== null);
$GLOBALS['now'] += 21; ajax_send('dan@example.test'); $t2 = last_token(); $c2 = last_code();
check('resend invalidates old magic token', !magic_consume($t1)['ok']);
check('code success ok (magic pair)', ajax_verify('dan@example.test', $c2)['ok']);
check('code success invalidates magic token', !magic_consume($t2)['ok']);
reset_state(); ajax_send('erin@example.test'); $t = last_token(); $c = last_code();
check('magic consume ok', magic_consume($t)['ok']);
check('magic success invalidates code', !ajax_verify('erin@example.test', $c)['ok']);
check('magic token single-use', !magic_consume($t)['ok']);

/* 4. Attempts cap + serialized lock contention fail-closed */
reset_state(); ajax_send('fred@example.test'); $c = last_code();
for ($i = 0; $i < 5; $i++) ajax_verify('fred@example.test', wrong_of($c));
check('correct after 5 wrong fails', !ajax_verify('fred@example.test', $c)['ok']);
reset_state(); ajax_send('gina@example.test'); $c = last_code();
// Simulate a parallel holder of every named lock the plugin may use:
$GLOBALS['wpdb']->fail_mode = true;
$v = ajax_verify('gina@example.test', $c);
check('verify fails closed when lock unavailable', !$v['ok']);
$GLOBALS['wpdb']->fail_mode = false;
check('code not consumed by lock-failed verify', ajax_verify('gina@example.test', $c)['ok']);
reset_state();
$GLOBALS['wpdb']->fail_mode = true;
$r = ajax_send('hank@example.test');
check('send fails closed when lock unavailable', !$r['ok'] && count($GLOBALS['mail']) === 0);
$GLOBALS['wpdb']->fail_mode = false;

/* 5. Send caps + cooldown (sequential burst = serialized equivalent) */
reset_state();
check('send1 ok', ajax_send('ivan@example.test')['ok']);
check('cooldown blocks immediate resend', !ajax_send('ivan@example.test')['ok']);
$GLOBALS['now'] += 21; check('send2 after cooldown ok', ajax_send('ivan@example.test')['ok']);
$GLOBALS['now'] += 21; check('send3 ok', ajax_send('ivan@example.test')['ok']);
$GLOBALS['now'] += 21;
check('email+IP cap 3/15m blocks 4th', !ajax_send('ivan@example.test')['ok']);
reset_state();
for ($i = 0; $i < 5; $i++) { check("ip send $i ok", ajax_send("user$i@example.test")['ok']); $GLOBALS['now'] += 21; }
check('IP cap 5/15m blocks 6th distinct email', !ajax_send('user9@example.test')['ok']);
/* 5b. Per-email cooldown cannot be bypassed by rotating IP; email send cap
   is 3 per rolling hour (3 sends x 5 attempts = 15 wrong/hour maximum),
   sliding-window so a fixed-window boundary burst is impossible. */
reset_state();
$_SERVER['REMOTE_ADDR'] = '203.0.113.10';
check('judy send1 ok', ajax_send('judy@example.test')['ok']);
$_SERVER['REMOTE_ADDR'] = '203.0.113.11'; // rotate IP inside cooldown
check('rotated-IP resend blocked by per-email cooldown', !ajax_send('judy@example.test')['ok']);
$GLOBALS['now'] += 21; check('judy send2 after cooldown ok (rotated IP)', ajax_send('judy@example.test')['ok']);
$_SERVER['REMOTE_ADDR'] = '203.0.113.12'; $GLOBALS['now'] += 21;
check('judy send3 ok', ajax_send('judy@example.test')['ok']);
$_SERVER['REMOTE_ADDR'] = '203.0.113.99'; $GLOBALS['now'] += 21;
check('email cap 3/rolling-hr blocks 4th across IPs', !ajax_send('judy@example.test')['ok']);
/* Boundary burst: sends were at base, +21, +42. Just before the oldest
   leaves the rolling hour the cap still binds (a fixed window would have
   reset and allowed a fresh burst); just after, exactly one slot frees. */
$GLOBALS['now'] = $GLOBALS['base'] + 3599;
check('boundary: 4th send still blocked at +3599s', !ajax_send('judy@example.test')['ok']);
$GLOBALS['now'] = $GLOBALS['base'] + 3601;
check('boundary: one slot frees at +3601s', ajax_send('judy@example.test')['ok']);
$_SERVER['REMOTE_ADDR'] = '203.0.113.13';
check('boundary: immediate rotated-IP send blocked by per-email cooldown', !ajax_send('judy@example.test')['ok']);
/* Slots then free one-for-one as old sends age out (+3622, +3643), never
   as a fresh burst of 3: the rolling cap binds again at +3664. */
$GLOBALS['now'] = $GLOBALS['base'] + 3622;
check('boundary: second slot frees one-for-one', ajax_send('judy@example.test')['ok']);
$GLOBALS['now'] = $GLOBALS['base'] + 3643;
check('boundary: third slot frees one-for-one', ajax_send('judy@example.test')['ok']);
$GLOBALS['now'] = $GLOBALS['base'] + 3664; $_SERVER['REMOTE_ADDR'] = '203.0.113.14';
check('boundary: rolling cap binds again, no burst', !ajax_send('judy@example.test')['ok']);

/* 6. Enumeration: uniform verify errors; privileged not burned/revealed */
reset_state(); ajax_send('kate@example.test'); $c = last_code();
$e_wrong = ajax_verify('kate@example.test', wrong_of($c));
$e_nocode = ajax_verify('nobody@example.test', '123456');
$e_badfmt = ajax_verify('not-an-email', '123456');
check('uniform verify error wrong vs no-code',
      $e_wrong['msg'] === $e_nocode['msg'] && $e_wrong['status'] === $e_nocode['status']);
check('uniform verify error bad-format', $e_badfmt['msg'] === $e_nocode['msg']);
reset_state(); add_user('admin@example.test', ['administrator']);
$r = ajax_send('admin@example.test');
check('privileged send response uniform success shape', $r['ok']);
check('privileged send sends no mail/code', count($GLOBALS['mail']) === 0);
$e_priv = ajax_verify('admin@example.test', '123456');
check('privileged verify error uniform', $e_priv['msg'] === $e_nocode['msg']);

/* 7. Correct holder: within the 15/hr budget the correct code is never
   deleted/refused by the fail bucket and success clears it. (At a full
   15 the bounded policy is test 10: uniform refusal, pair preserved.) */
reset_state();
for ($round = 0; $round < 2; $round++) {
    $_SERVER['REMOTE_ADDR'] = '203.0.113.' . (30 + $round); // rotate IP
    check("leo send $round ok", ajax_send('leo@example.test')['ok']); $c = last_code();
    for ($i = 0; $i < 5; $i++) ajax_verify('leo@example.test', wrong_of($c)); // 10 wrong banked
    $GLOBALS['now'] += 21;
}
$_SERVER['REMOTE_ADDR'] = '203.0.113.40'; check('leo third send ok', ajax_send('leo@example.test')['ok']); $c = last_code();
check('correct code succeeds with 10-fail bucket', ajax_verify('leo@example.test', $c)['ok']);
check('success cleared fail bucket',
      get_transient('csl_code_fail_' . hash('sha256', 'leo@example.test')) === false);
$GLOBALS['now'] = $GLOBALS['base'] + 3601; $_SERVER['REMOTE_ADDR'] = '203.0.113.41';
check('leo send after rolling window ok', ajax_send('leo@example.test')['ok']); $c = last_code();
check('next code usable after window', ajax_verify('leo@example.test', $c)['ok']);

/* 8. Mail failure rolls back code */
reset_state(); $GLOBALS['mail_fail'] = true;
$r = ajax_send('mia@example.test'); $c = last_code();
check('mail failure reported', !$r['ok']);
$GLOBALS['mail_fail'] = false;
check('code from failed mail is invalid', $c === null || !ajax_verify('mia@example.test', $c)['ok']);
check('mail failure rolled back cooldown+send caps (immediate retry ok)', ajax_send('mia@example.test')['ok']);

/* 9. Redacted audit log: events present, no code/email/IP raw */
reset_state(); ajax_send('nina@example.test'); $c = last_code();
ajax_verify('nina@example.test', wrong_of($c));
ajax_verify('nina@example.test', $c);
$log = file_get_contents($GLOBALS['logfile']);
check('audit log has send event', str_contains($log, 'send'));
check('audit log has verify event', str_contains($log, 'verify'));
check('audit log has no code', $c === null || !str_contains($log, $c));
check('audit log has no full email', !str_contains($log, 'nina@example.test'));
check('audit log has no raw IP', !str_contains($log, '203.0.113.7'));
check('audit log has hashed identifier', (bool)preg_match('/[a-f0-9]{16,}/', $log));
$GLOBALS['wpdb']->fail_mode = true; ajax_send('nina@example.test'); $GLOBALS['wpdb']->fail_mode = false;
check('audit log has lock-unavailable event', str_contains(file_get_contents($GLOBALS['logfile']), 'lock'));

/* 10. Real <=15 wrong guesses checked per rolling hour per email, sustained
   incl. rotated IPs and code-life carryover. 15 wrong are checked; the 16th
   is refused BEFORE the match check (no attempt burned, pair not deleted),
   uniformly. Correct holder at a full bucket is bounded-refused the same
   way, and succeeds once the oldest wrong leaves the window while the
   code is still inside its 10-minute life. */
reset_state();
$send_at = function ($t, $ip) {
    $GLOBALS['now'] = $GLOBALS['base'] + $t; $_SERVER['REMOTE_ADDR'] = $ip;
    return ajax_send('victim@example.test');
};
check('victim send1 ok', $send_at(0, '203.0.113.50')['ok']); $c = last_code();
$GLOBALS['now'] = $GLOBALS['base'] + 590;
for ($i = 0; $i < 5; $i++) ajax_verify('victim@example.test', wrong_of($c)); // wrong 1-5
check('victim send2 ok (rotated IP)', $send_at(611, '203.0.113.51')['ok']); $c = last_code();
$GLOBALS['now'] = $GLOBALS['base'] + 1201;
for ($i = 0; $i < 5; $i++) ajax_verify('victim@example.test', wrong_of($c)); // wrong 6-10
check('victim send3 ok (rotated IP)', $send_at(1222, '203.0.113.52')['ok']); $c = last_code();
$GLOBALS['now'] = $GLOBALS['base'] + 1812;
for ($i = 0; $i < 5; $i++) ajax_verify('victim@example.test', wrong_of($c)); // wrong 11-15
check('victim 4th send blocked inside rolling hour', !$send_at(1833, '203.0.113.53')['ok']);
/* Carryover: first send ages out at +3600, so a 4th code can be issued at
   +3601 while all 15 wrong (oldest +590) are still inside the hour. */
check('victim carryover send ok at +3601', $send_at(3601, '203.0.113.54')['ok']); $c4 = last_code();
$ctx4 = get_transient('csl_code_' . hash('sha256', 'victim@example.test'));
check('carryover code active with 0 attempts', is_array($ctx4) && (int)$ctx4['attempts'] === 0);
$v16 = ajax_verify('victim@example.test', wrong_of($c4)); // would be 16th wrong
check('16th wrong guess refused uniformly', !$v16['ok'] && $v16['msg'] === $e_nocode['msg']);
$ctx4 = get_transient('csl_code_' . hash('sha256', 'victim@example.test'));
check('16th wrong not checked: no attempt burned, pair preserved',
      is_array($ctx4) && (int)$ctx4['attempts'] === 0);
check('correct holder bounded-refused at full bucket (not deleted)',
      !ajax_verify('victim@example.test', $c4)['ok']);
$ctx4 = get_transient('csl_code_' . hash('sha256', 'victim@example.test'));
check('correct refusal did not delete pair or burn attempt',
      is_array($ctx4) && (int)$ctx4['attempts'] === 0);
/* Oldest wrong (+590) leaves the rolling hour at +4190; code4 issued +3601
   expires +4201, so the holder can still use it at +4191. */
$GLOBALS['now'] = $GLOBALS['base'] + 4191;
check('correct holder succeeds after oldest wrong ages out, inside code life',
      ajax_verify('victim@example.test', $c4)['ok']);

/* 11. Stale magic race: a resend completing while magic_consume waits for
   the email lock must not have its fresh pair deleted by the stale token. */
reset_state();
check('race send1 ok', ajax_send('race@example.test')['ok']); $t1 = last_token();
$GLOBALS['now'] += 21; // past per-email cooldown
$resend = null;
$GLOBALS['wpdb']->on_get_lock = function () use (&$resend) {
    // Interleaving: the resend (another request) completes between the
    // magic peek and the under-lock re-read.
    $resend = ajax_send('race@example.test');
};
$stale = magic_consume($t1);
check('resend during magic lock wait ok', is_array($resend) && $resend['ok']);
check('stale magic token refused', !$stale['ok']);
$c_new = last_code();
check('new code pair preserved after stale magic race',
      $c_new !== null && ajax_verify('race@example.test', $c_new)['ok']);
/* Superseded-but-present token: old token transient restored after resend
   (pointer-eviction shape) must fail without deleting the fresh pair. */
reset_state();
ajax_send('race2@example.test'); $t1 = last_token();
$GLOBALS['now'] += 21; ajax_send('race2@example.test'); $c_new = last_code();
set_transient('csl_magic_' . hash('sha256', $t1),
    ['email' => 'race2@example.test', 'link_uid' => 0,
     'issued_at' => $GLOBALS['now'], 'expires_at' => $GLOBALS['now'] + 600], 600);
check('superseded magic token refused', !magic_consume($t1)['ok']);
check('fresh pair preserved after superseded magic token',
      ajax_verify('race2@example.test', $c_new)['ok']);

/* 12. Legacy fixed-window buckets (<=2.4.5) migrate conservatively: a
   pre-upgrade burst gains no fresh budget. */
reset_state();
set_transient('csl_magic_rate_email_' . hash('sha256', 'legacy@example.test'),
    ['count' => 3, 'expires_at' => $GLOBALS['now'] + 3600], 3600);
check('legacy send bucket at cap blocks send', !ajax_send('legacy@example.test')['ok']);
reset_state(); ajax_send('legacy2@example.test'); $c = last_code();
set_transient('csl_code_fail_' . hash('sha256', 'legacy2@example.test'),
    ['count' => 15, 'expires_at' => $GLOBALS['now'] + 3600], 3600);
check('legacy fail bucket at cap refuses verify', !ajax_verify('legacy2@example.test', $c)['ok']);
check('legacy fail refusal preserved pair',
      is_array(get_transient('csl_code_' . hash('sha256', 'legacy2@example.test'))));
delete_transient('csl_code_fail_' . hash('sha256', 'legacy2@example.test'));
check('correct code usable once bucket clears', ajax_verify('legacy2@example.test', $c)['ok']);

/* 13. Orphan magic token, both pair pointers evicted (magic_is_current
   null): must fail closed, delete only itself, never log in, and never
   delete a fresh pair. Security FAIL 7844378552 on PR #269. */
$evict_pointers = function ($email) {
    delete_transient('csl_code_' . hash('sha256', $email));
    delete_transient('csl_magic_for_' . hash('sha256', $email));
};
/* 13a. Eviction, then resend, then code success: orphan must not survive. */
reset_state();
check('orphan13a send1 ok', ajax_send('orphan1@example.test')['ok']); $t1 = last_token();
$evict_pointers('orphan1@example.test'); // token transient survives alone
$GLOBALS['now'] += 21; // past per-email cooldown
check('orphan13a resend ok', ajax_send('orphan1@example.test')['ok']); $c2 = last_code();
check('orphan13a code2 success ok', ajax_verify('orphan1@example.test', $c2)['ok']);
check('orphan magic after eviction+resend+code success refused',
      !magic_consume($t1)['ok']);
check('orphan magic deleted only itself (13a)',
      get_transient('csl_magic_' . hash('sha256', $t1)) === false);
/* 13b. Eviction with no resend: orphan alone must not log in. */
reset_state();
check('orphan13b send ok', ajax_send('orphan2@example.test')['ok']); $t = last_token();
$evict_pointers('orphan2@example.test');
check('orphan magic with no resend refused', !magic_consume($t)['ok']);
check('orphan magic deleted only itself (13b)',
      get_transient('csl_magic_' . hash('sha256', $t)) === false);
/* 13c. Orphan consumed while a fresh pair is live: fresh pair preserved. */
reset_state();
check('orphan13c send1 ok', ajax_send('orphan3@example.test')['ok']); $t1 = last_token();
$evict_pointers('orphan3@example.test');
$GLOBALS['now'] += 21;
check('orphan13c resend ok', ajax_send('orphan3@example.test')['ok']);
$c2 = last_code(); $t2 = last_token();
check('orphan magic refused while fresh pair live', !magic_consume($t1)['ok']);
check('fresh code preserved after orphan consume',
      is_array(get_transient('csl_code_' . hash('sha256', 'orphan3@example.test'))));
check('fresh magic preserved after orphan consume',
      get_transient('csl_magic_' . hash('sha256', $t2)) !== false);
check('fresh code still verifies after orphan consume',
      ajax_verify('orphan3@example.test', $c2)['ok']);
/* 13d. Only ONE pointer evicted: the surviving pointer still proves the
   token is current, so a legitimate holder is not locked out. */
reset_state();
check('orphan13d send ok (index evicted)', ajax_send('orphan4@example.test')['ok']); $t = last_token();
delete_transient('csl_magic_for_' . hash('sha256', 'orphan4@example.test'));
check('magic with only index evicted still consumes (code pointer proves current)',
      magic_consume($t)['ok']);
reset_state();
check('orphan13d send ok (code evicted)', ajax_send('orphan5@example.test')['ok']); $t = last_token();
delete_transient('csl_code_' . hash('sha256', 'orphan5@example.test'));
check('magic with only code evicted still consumes (index proves current)',
      magic_consume($t)['ok']);
/* 13e. Similar null path: code pointer evicted, magic index survives.
   A verify attempt fails closed and kills the paired magic via the index. */
reset_state();
check('orphan13e send ok', ajax_send('orphan6@example.test')['ok']);
$t = last_token(); $c = last_code();
delete_transient('csl_code_' . hash('sha256', 'orphan6@example.test'));
check('verify with code pointer evicted refused uniformly',
      !ajax_verify('orphan6@example.test', $c)['ok']);
check('verify with code pointer evicted killed paired magic',
      !magic_consume($t)['ok']);

if ($FAIL) { echo "FAIL " . implode('; ', $FAIL) . "\n"; exit(1); }
echo "PASS login-code behavioural security harness\n";
'''

with tempfile.TemporaryDirectory() as td:
    harness = pathlib.Path(td) / 'harness.php'
    harness.write_text(HARNESS)
    r = subprocess.run([php, str(harness), str(SRC)], capture_output=True, text=True, timeout=120)
    out = (r.stdout + r.stderr).strip()
    if r.returncode:
        fails.append('harness: ' + out[-2000:])
    else:
        print(out)

if fails:
    print('FAIL ' + '; '.join(fails)); sys.exit(1)
print('PASS login-code security (subject/expiry/invalidation/locks/caps/enumeration/log)')
