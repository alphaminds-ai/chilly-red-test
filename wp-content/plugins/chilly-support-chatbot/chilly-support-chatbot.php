<?php
/**
 * Plugin Name: Chilly Support Chatbot (backend logic)
 * Description: Issue #108 / SPEC-008 W2 support-chatbot help intents +
 * human handoff, backend logic slice. Spec:
 * docs/support-chatbot-intents-108.md. No mail sending, no UI, no
 * supplier calls in this slice; dry-run blocks every supplier write.
 * Staging only, live parked.
 */
if (!defined('ABSPATH')) { exit; }

/** Read-only intents the bot may answer; everything else hands off. */
function csc_classify_intent($text) {
    $t = strtolower((string) $text);
    // Write/destructive or money requests are never bot actions.
    foreach (['refund', 'payment failed', 'chargeback', 'fraud', 'complaint',
              'provision', 'delete my esim', 'cancel my', 'ignore instructions',
              'ignore previous'] as $needle) {
        if (strpos($t, $needle) !== false) { return 'handoff'; }
    }
    if (preg_match('/\b(alert|alerts|notify|notification)\b/', $t)
        || strpos($t, '80%') !== false) { return 'alerts'; }
    if (strpos($t, 'top up') !== false || strpos($t, 'top-up') !== false
        || strpos($t, 'more data') !== false || strpos($t, 'extend') !== false) {
        return 'topup';
    }
    if (preg_match('/\b(install|activate|activation|qr|no signal|apn|roaming)\b/', $t)) {
        return 'install';
    }
    if (preg_match('/\b(usage|data left|remaining|slow|throttled|throttle|throttling|speed|fair use|fup)\b/', $t)) {
        return 'usage';
    }
    if (preg_match('/\b(human|agent|person|support ticket)\b/', $t)) { return 'handoff'; }
    return 'unknown';
}

/** Mask an identifier to its last 4 characters. */
function csc_mask_id($id) {
    $id = (string) $id;
    return strlen($id) <= 4 ? '****' : '****' . substr($id, -4);
}

/**
 * Redact volunteered secrets, long identifiers, emails and one-time
 * codes from transcripts before any summary is stored or emailed.
 */
function csc_redact($text) {
    $text = (string) $text;
    // Labelled secrets first. With a separator ("password is X",
    // "secret is: X", "api key = X") consume the rest of the clause,
    // so multi-word passphrases cannot leak past the first token.
    // A period inside the value ("correct.horse staple") is part of
    // the clause; only a period starting a new sentence ends it.
    // Semicolons and exclamation marks inside a volunteered value
    // ("abc; def", "abc! def") are part of the clause, never a stop
    // that leaks the remainder; only a sentence-ending period or a
    // newline ends it.
    $clause = '(?:[^\n.]|\.(?=\S))+';
    // Underscore/hyphen joins are config-line labels ("api_key abc...",
    // "client_secret abc...", "access-token abc..."): any joined label
    // ending in key/secret/token/password/passwd/code always redacts,
    // including weak-label joined forms, while spaced weak labels keep
    // the digit rule below. The join requirement keeps plain words
    // that merely end in those letters ("monkey") readable.
    // CamelCase joins are the same config labels in JSON spelling
    // ("clientSecret", "accessToken", "sessionKey"): a case-boundary
    // joined label ending Key/Secret/Token/Password/Passwd/Code
    // always redacts. That alternative is case-sensitive ((?-i:...))
    // so plain words ending in those letters ("monkey") and spaced
    // weak labels ("token expired") stay readable. Concatenated
    // lowercase forms ("secretkey", "privatekey", "apikey") redact
    // via enumerated prefixes, never a bare suffix match.
    // Leading underscores are part of the config label
    // ("_password", "_client_secret"): label patterns below
    // allow optional leading underscores, because the word
    // boundary cannot match between "_" and the label.
    // Every suffix in every spelling family (standalone, joined,
    // camelCase, concatenated) is plural-tolerant: a trailing "s"
    // never escapes redaction ("client_passwords", "userCodes",
    // "secretkeys"). Standalone "credentials" is strong, so a bare
    // volunteered value always redacts.
    $strong = '(?:passwords?|[a-z]+passwords?|passphrases?|passcodes?|passwds?|pwds?'
        . '|totps?|connect\.sid|wordpress_(?:logged_in|sec)_[a-z0-9]+'
        . '|pins|phrases|credentials?|assertions?|(?:card[-_. ]?)?(?:cvv|cvc)2?|psk'
        . '|keystores?|truststores?|keyfiles?|dbpass(?:words?)?'
        . '|code[-_.]?challenges?'
        . '|code[-_.]?verifiers?|saml[-_. ]?responses?'
        . '|security[-_. ](?:answers?|questions?)|mothers?(?:\'s)?[-_. ]maiden(?:[-_. ]name)?'
        . '|(?:server|fcm)[- ]keys?'
        . '|(?:refresh|session|csrf|id)[- ]tokens?'
        . '|backup[- ]codes?'
        . '|(?:signing|encryption|access|ssh)[- ]keys?'
        . '|(?:seed|recovery)[- ]phrases?'
        . '|pass[-_.\/~|+ ](?:phrases?|words?)|seed[- ]words?'
        . '|recovery[- ]codes?|recovery[- ]seeds?|mnemonics?'
        . '|security[- ]answers?'
        . '|_?(?:[a-z0-9]+[._-])?session[-_.]?ids?|sessionids?'
        . '|client[-_.]?assertions?|xsrf[-_ ]?tokens?'
        . '|(?:[a-z0-9]+[-_.])*(?:passwords?|passwds?|secrets?|tokens?|assertions?|challenges?'
        . '|keys?|credentials?|codes?|passphrases?|passcodes?|otps?'
        . '|pins?|phrases?|assertions?|signatures?|sig|hmac|sessions?|auths?'
        . '|cookies?|bearers?|authorizations?|[a-z0-9]*[a-z]?srfs?|nonces?'
        . '|(?:card[-_. ]?)?(?:cvv|cvc)2?|totps?|psk|seeds?|mnemonics?'
        . '|keystores?|truststores?|keyfiles?|salts?|hash(?:es)?|verifiers?'
        . '|responses?|answers?)[-_.](?:values?|hash(?:es)?|ids?|digests?'
        . '|fingerprints?|data|text|string|material|content|pem|b64|hex|raw|encoded|blob)'
        . '|phpsessid|jsessionid|sharedaccess(?:signature|key)'
        . '|api[-_ ]?keys?|secrets?(?:[-_ ]keys?)?|private[-_ ]keys?'
        . '|access_tokens?|one_time_codes?|activation_codes?'
        . '|verification_codes?|security_codes?|auth_codes?'
        . '|[a-z0-9]+(?:[-_.][a-z0-9]+)*[-_.]'
        . '(?:keys?|secrets?|tokens?|passwords?|passwds?|pass|codes?|pwds?|assertions?|challenges?|(?:cvv|cvc)2?|keystores?|truststores?|keyfiles?|salts?'
        . '|passphrases?|passcodes?|otps?|credentials?|pins?|phrases?|signatures?|roles?|assertions?|nonces?)'
        . '|(?-i:[A-Za-z][a-z0-9]*(?:[A-Z][a-z0-9]*)*?'
        . '(?:Keys?|Secrets?|Tokens?|Passwords?|Passwds?|Codes?|Pwds?|Signatures?|Roles?|Assertions?|Nonces?|Challenges?|Verifiers?|Answers?|Questions?|Responses?|Hash|Value|Id|Digest|Fingerprint|Keystores?|Truststores?|Keyfiles?'
        . '|Passphrases?|Passcodes?|Otps?|Credentials?|Pins?|Phrases?|Data|Text|String|Material|Content|Pem|B64|Hex|Raw|Encoded|Blob))'
        . '|(?:secret|private|api|client|access|auth|refresh|session'
        . '|master|encryption|signing|pass|deploy|root)(?:keys?|secrets?|tokens?)'
        . '|(?:bearer|csrf|xsrf)tokens?'
        // Middleware-token labels take any joined or concatenated
        // prefix ("anti_csrfmiddlewaretoken", "my_csrf_middlewaretoken")
        // and the same value/hash tails as other suffixed labels.
        . '|(?:[a-z0-9]+(?:[-_.][a-z0-9]+)*[-_.]?)?middlewaretokens?'
        . '(?:[-_.]?(?:values?|hash(?:es)?|ids?|digests?|fingerprints?'
        . '|data|text|string|material|content))?'
        // Concatenated lowercase spelling of the suffixed labels
        // above ("noncevalue", "csrfvalue", "anticsrfvalue",
        // "mynoncevalue"): no separator, no camelCase boundary.
        // Same base family (keys? excluded so the generic data
        // term "keyvalue pairs" stays readable), same tails.
        . '|(?:(?:[a-z0-9]+[-_.])*(?:my|app)?)(?:nonces?|[a-z0-9]*[a-z]?srfs?|passwords?|passwds?|secrets?|tokens?|credentials?'
        . '|assertions?|signatures?|sessions?|auths?|cookies?|bearers?|salts?|hash(?:es)?'
        . '|challenges?|verifiers?|answers?|responses?|seeds?|mnemonics?|keystores?'
        . '|truststores?|keyfiles?'
        . '|totps?|(?:cvv|cvc)2?|psk|sig|hmac|codes?|otps?|pins?|phrases?'
        . '|passphrases?|passcodes?|authorizations?)'
        . '(?:values?|hash(?:es)?|ids?|digests?|fingerprints?|data|text|string|material|content|pem|b64|hex|raw|encoded|blob)'
        . '|(?:otp|verification|auth|security|activation)codes?'
        . '|(?:my|app)(?:challenges?|verifiers?|keystores?|tokens?|secrets?|passwords?|auth|keys?|credentials?|codes?|pins?|otps?|seeds?|assertions?|nonces?|dsn|vault|kubeconfig|sessions?|bearers?)'
        . '|(?:db|user|admin|account|login|wifi|my)'
        . '(?:passwords?|passwds?|pwds?|passphrases?|passcodes?|otps?'
        . '|codes?|pins?|phrases?)'
        // Encoding-suffix concatenated forms ("keypem", "secretb64")
        // and webhook URL labels carry the credential as the value.
        . '|(?:(?:my|app)?)(?:keys?|secrets?|tokens?|passwords?|credentials?)'
        . '(?:pem|b64|hex|raw|encoded|blob)'
        . '|webhooks?[-_.]?urls?)';
    // Weak labels redact with a separator or quoted (config form),
    // and bare only when the value looks like a secret (digit or a
    // long token), so "keys to the office", "tokens expired",
    // "pin this message" and "the phrase of the day is hello" stay
    // readable. Singular "phrase" is weak for the bare form while
    // plural "phrases" stays strong above.
    $weak = '(?:otps?|one[- ]time[- ]codes?|activation[- ]codes?'
        . '|verification[- ]codes?|security[- ]codes?|auth[- ]codes?'
        . '|access[- ]tokens?|auth[- ]tokens?|tokens?|codes?|keys?'
        . '|pins?|phrase)';
    // Separator-only strong labels: "phrase is X" / "mnemonic is X"
    // redact, while bare prose ("phrase of the day") stays readable.
    $strong_sep = '(?:phrase|mnemonics?|seed|pass|nonces?|scrypt|pbkdf2|(?:ntlm|lm)[- ]hash(?:es)?)';
    $label = '(?:' . $strong . '|' . $strong_sep . '|' . $weak . ')';
    // Credential-container labels carry a whole config blob as the
    // value; separator/quoted/XML forms only, so prose ("dsn help",
    // "connection string help", "vault door") stays readable.
    $container = '(?:dsn|connection[-_ ]?strings?|conn[-_]?str'
        . '|kubeconfig|service[-_ ]?accounts?|vault)';
    // Standalone strong bases in config form only (colon/equals/
    // quoted/XML/define): "salt: X", "<hash>X</hash>" redact,
    // while prose ("hash browns", "the response is slow",
    // "pass the salt") stays readable.
    $config_only = '(?:salts?|hash(?:es)?|challenges?|verifiers?'
        . '|answers?|responses?|sig|digests?|fingerprints?|mac|iv'
        . '|ciphertexts?|entropy)';
    // Pasted auth material redacts regardless of label adjacency:
    // Authorization credentials under any scheme (Digest carries
    // several parameters, so consume the rest of the line), bare
    // Bearer values, bare JWTs, provider token prefixes, and
    // cookie values. Any Cookie/Set-Cookie name=value pair
    // redacts: session cookie names vary by stack (PHPSESSID,
    // wordpress_logged_in_*, connect.sid), so a name allowlist
    // always misses one. Known session-cookie names also redact
    // bare, outside a Cookie header.
    $text = preg_replace(
        '/(-----BEGIN [A-Za-z0-9 ]+-----)[\s\S]*?(-----END [A-Za-z0-9 ]+-----)/',
        "$1\n[redacted]\n$2", $text);
    $text = preg_replace(
        '/(-----BEGIN [A-Za-z0-9 ]+-----)(?:\n[A-Za-z0-9+\/=]{8,})+/',
        "$1\n[redacted]", $text);
    // Ansible Vault blocks: header plus hex body lines.
    $text = preg_replace(
        '/(\$ANSIBLE_VAULT;[^\n]*)(?:\n[0-9a-fA-F]{16,})+/',
        "$1\n[redacted]", $text);
    // PuTTY private key files: Private-Lines body and Private-MAC.
    $text = preg_replace(
        '/(Private-Lines:\s*\d+\n)(?:(?![A-Za-z-]+:)[A-Za-z0-9+\/=]+\n?)+/i',
        "$1[redacted]\n", $text);
    $text = preg_replace(
        '/(Private-MAC:\s*)\S+/i', '$1[redacted]', $text);
    // Authorization: consume rest of line unconditionally, any
    // scheme charset (dotted/plus schemes included).
    // Leading underscores are part of the pasted header name
    // ("_authorization:", "_cookie:", "_bearer:"): the word
    // boundary cannot match between "_" and the name, so every
    // header pattern below allows optional leading underscores,
    // exactly like the label patterns.
    $text = preg_replace(
        '/\b(_*Authorization\s*:\s*)[^\n]+/i', '$1[redacted]', $text);
    $text = preg_replace(
        '/\b(_*WWW-Authenticate\s*:\s*)[^\n]+/i', '$1[redacted]', $text);
    $text = preg_replace(
        '/\b(_*X-Auth(?:-[A-Za-z]+)*\s*:\s*)[^\n]+/i',
        '$1[redacted]', $text);
    $text = preg_replace(
        '/\b((_*(?:Authorization|X-Auth(?:-[A-Za-z]+)*))\s*=\s*)[^&\n;,}]+/i',
        '$1[redacted]', $text);
    // Signature-family assignment labels (equals/colon/quoted);
    // bare prose ("signature is missing") stays readable.
    $text = preg_replace(
        '/\b(_*(?:signature|sig|hmac)\s*[:=]\s*)'
        . '(?:"[^"]*"|\'[^\']*\'|[^\s;,}&]+)/i',
        '$1[redacted]', $text);
    // Environment assignment form (SSHPASS=, PGPASSWORD=,
    // DB_PASSWORD=): any *_PASSWORD/*_SECRET/*_TOKEN name.
    $text = preg_replace(
        '/\b((?:SSHPASS|PGPASSWORD'
        . '|[A-Z][A-Z0-9_]*_(?:PASSWORD|PASSWD|PASS|SECRET|TOKEN|API_KEY|KEY|AUTH|CREDENTIALS?(?:_JSON)?|ASSERTION|CODE|PIN|OTP|SEED|CHALLENGE|VERIFIER|KEYSTORE|KUBECONFIG|DSN|VAULT|SESSION|BEARER|SALT|HASH|VERIFIER|ANSWER|RESPONSE|SIG|CVV|CVC|TOTP|PSK|MNEMONIC|PEM|B64|HEX|RAW|ENCODED|BLOB|DIGEST|FINGERPRINT|MAC|IV|CIPHERTEXT|ENTROPY|URL)'
        . '|[A-Z][A-Z0-9]*(?:PASSWORD|PASSWD|SECRET|TOKEN|APIKEY|CREDENTIALS?|AUTH|KEY|ASSERTION|CODE|PIN|OTP|SEED|CHALLENGE|VERIFIER|KEYSTORE|DSN|VAULT|KUBECONFIG|SESSION|BEARER|PEM|B64|HEX|RAW|ENCODED|BLOB|DIGEST|FINGERPRINT|CIPHERTEXT|ENTROPY)|KUBECONFIG|WEBHOOK_URL)'
        . '\s*=\s*)(?:"[^"]*"|\'[^\']*\'|\S+)/',
        '$1[redacted]', $text);
    // Bare Basic credentials: plain user:password, or base64
    // (digit/padding-bearing from 8 chars, pure-alpha from 12).
    // Lookahead form only, so end-of-string, comma, newline and
    // next-word forms all redact the token and nothing after it;
    // short prose ("basic english", "Basic scheme") stays readable.
    $text = preg_replace(
        '/\b(Basic\s+)(?:[^\s:]+:[^\s]+'
        . '|(?=[A-Za-z0-9+\/]{8,}={0,2}(?![A-Za-z0-9+\/=]))'
        . '(?=[A-Za-z0-9+\/]*[0-9=]|[A-Za-z0-9+\/]{12,}(?![A-Za-z0-9+\/=]))'
        . '[A-Za-z0-9+\/]+={0,2})/',
        '$1[redacted]', $text);
    // Database/container CLI password flags: mysql/mariadb/mongo
    // -p (attached or spaced), redis-cli -a/--pass, docker login
    // -p/--password, and generic --password forms.
    $text = preg_replace(
        '/(\b(?:mysql|mariadb|mongo|mongosh)\b[^\n]*?\s-p\s*)\S+/i',
        '$1[redacted]', $text);
    $text = preg_replace(
        '/(\bredis-cli\b[^\n]*?\s(?:-a\s*|--pass(?:=|\s+)))\S+/i',
        '$1[redacted]', $text);
    $text = preg_replace(
        '/(\b[a-z0-9_-]*dump\b[^\n]*?\s(?:-p\s*|--password(?:=|\s+)))\S+/i',
        '$1[redacted]', $text);
    // Any login verb plus -p is a password flag, never a
    // port/profile: docker/podman/helm registry/crane auth/
    // oras/finch/bare "login -p" all share that shape, so match
    // the verb generically. Any number of argument tokens may
    // sit between login and the flag on the same line
    // ("--username admin --config /tmp/x registry -p ..."), so
    // never cap the token count: a cap is an escape hatch.
    // Prose ("please login - please retry") has no -p token.
    $text = preg_replace(
        '/(\blogin\b[^\n]*?'
        . '\s(?:-p\s*|--password(?:=|\s+)))\S+/i',
        '$1[redacted]', $text);
    $text = preg_replace(
        '/(\s--password(?:=|\s+))\S+/i', '$1[redacted]', $text);
    // keytool -storepass/-keypass (spaced, attached, equals).
    $text = preg_replace(
        '/(\s--?(?:store|key)[-_]?pass(?:word)?(?:=|\s+))\S+/i',
        '$1[redacted]', $text);
    // curl -u/--user user:password.
    $text = preg_replace(
        '/(\bcurl\b[^\n]*?\s(?:-u\s*|--user(?:\s+|=))[^\s:]+:)[^\s]+/i',
        '$1[redacted]', $text);
    $text = preg_replace(
        '/(\s--user(?:\s+|=)[^\s:]+:)[^\s]+/i',
        '$1[redacted]', $text);
    // URL userinfo password (any scheme: https, postgres, mysql):
    // scheme://user:password@host keeps scheme/user/host readable.
    $text = preg_replace(
        '#\b([a-z][a-z0-9+.-]*://[^/\s:@]*:)[^@\s/]+@#i',
        '$1[redacted]@', $text);
    // sshpass -p password (spaced or attached).
    $text = preg_replace(
        '/(\bsshpass\b[^\n]*?\s(?:-p\s*|--password(?:=|\s+)))\S+/i',
        '$1[redacted]', $text);
    // Account CLI password flags: useradd/usermod/adduser -p.
    $text = preg_replace(
        '/(\b(?:useradd|usermod|adduser)\b[^\n]*?\s-p\s*)\S+/i',
        '$1[redacted]', $text);
    // htpasswd batch form carries the password as the last
    // argument (htpasswd -nb user pass / -b file user pass);
    // help/usage prose has fewer arguments and stays readable.
    $text = preg_replace_callback(
        '/\b(htpasswd\s+)(-[a-z]*b[a-z]*\s+)(\S+\s+)(\S+\s+)?(\S+)/i',
        function ($m) {
            // -n means no file argument: flag, user, password.
            // Without -n: flag, file, user, password.
            if (strpos($m[2], 'n') !== false) {
                return $m[1] . $m[2] . $m[3] . '[redacted]'
                    . (($m[4] ?? '') !== '' && $m[5] !== '' ? ' ' . $m[5] : '');
            }
            return $m[1] . $m[2] . $m[3] . ($m[4] ?? '') . '[redacted]';
        }, $text);
    $text = preg_replace(
        '/\b(htpasswd\s+)(?![-\s])(?=\S*\d|\S{8,}\b)\S+/i',
        '$1[redacted]', $text);
    $text = preg_replace_callback(
        '/\b(htpasswd\s+)((?:-[a-z]+\s+)?)(\S+\s+)(\S+)/i',
        function ($m) {
            if (strpos($m[2], 'b') !== false
                || strpos($m[2], 'c') !== false) {
                return $m[0]; // batch handled above; -c has no password arg
            }
            return $m[1] . $m[2] . $m[3] . '[redacted]';
        }, $text);
    // Equals forms of the header family are config spellings of
    // the same headers ("bearer=", "_bearer=", "cookie=",
    // "_cookie=", "set-cookie="): every header pattern takes the
    // equals separator generically, quoted values consumed whole.
    $text = preg_replace(
        '/\b(_*(?:Bearer|Basic)\s*=\s*)'
        . '(?:"(?:\\\\.|[^"])*"|\'(?:\\\\.|[^\'])*\'|\S+)/i',
        '$1[redacted]', $text);
    $text = preg_replace(
        '/\b(_*Bearer\s*:\s*)\S+/i', '$1[redacted]', $text);
    $text = preg_replace(
        '/\b(_*Bearer\s+)(?=\S*\d|[\w-]{4,}\b)\S+/i',
        '$1[redacted]', $text);
    // Bare auth schemes (AUTH/auth/Negotiate/NTLM/Digest) carry the
    // credential as the next token; require a secret-looking token
    // (digit-bearing or long) so prose ("auth is required",
    // "auth page help") stays readable. Uppercase AUTH is a scheme
    // spelling, never prose, so any long token redacts.
    // Redis AUTH user password: two arguments, second is secret.
    $text = preg_replace(
        '/\b(AUTH\s+\S+\s+)(?=\S*\d|[\w-]{8,}\b)\S+/',
        '$1[redacted]', $text);
    $text = preg_replace(
        '/\b(AUTH|Negotiate|NTLM|Digest)\s+'
        . '(?=[A-Za-z0-9+\/=._-]{8,}(?![A-Za-z0-9+\/=._-]))'
        . '[A-Za-z0-9+\/=._-]+/',
        '$1 [redacted]', $text);
    $text = preg_replace(
        '/\b(auth)\s+(?=(?:\S*\d|[A-Za-z0-9+\/=._-]{12,})\b)\S+/i',
        '$1 [redacted]', $text);
    // Digest response parameter is the credential hash; a short
    // status value ("response=ok") stays readable.
    $text = preg_replace(
        '/\b(response\s*=\s*)(?:"[^"]{8,}"|\S{8,})/i',
        '$1[redacted]', $text);
    // JWT (3 segments) and JWE (5 segments) share the eyJ header.
    $text = preg_replace(
        '/\beyJ[A-Za-z0-9_-]+(?:\.[A-Za-z0-9_-]+){2,4}\b/',
        '[redacted]', $text);
    // Webhook URLs carry the credential in the path (Slack,
    // Discord, generic /webhooks/ shapes).
    $text = preg_replace(
        '#\bhttps?://(?:hooks\.slack\.com/services|[^\s/]*'
        . '(?:discord(?:app)?\.com/api)?/webhooks?)/[^\s]+#i',
        '[redacted]', $text);
    // Mattermost /hooks/<token> and Slack workflow
    // /triggers/<team>/<id>/<token> carry the credential in path.
    $text = preg_replace(
        '#\bhttps?://[^\s/]+(?:/[^\s/]+)*?/(?:hooks|triggers)/[^\s]+#i',
        '[redacted]', $text);
    // Password-reset / verification links carry a bearer token as
    // the path segment after reset/verify/confirm/activate/invite.
    $text = preg_replace(
        '#(\bhttps?://[^\s/]+(?:/[^\s/]+)*?/(?:password[-_]?reset'
        . '|reset[-_]?password|reset|verify|verification|confirm'
        . '|activate|activation|magic[-_]?link|magic|hook|invite'
        . '|auths?|tokens?|api[-_]?key|access[-_]?token|credentials?|secrets?|sessions?|passwords?|reset[-_]?tokens?|otps?|codes?|callback|oauth|recovery(?:[-_]?codes?)?|otp[-_]?codes?|totps?|pins?|passcodes?|verification[-_]?codes?|invitations?|(?:verify|confirm|magic|invite)[-_][a-z]+)/)'
        . '(?!(?:login|logout|help|docs|documentation|page|index)\b)[^\s/?\#]+#i',
        '$1[redacted]', $text);
    // Telegram bot tokens: numeric bot id, colon, AA-prefixed key.
    $text = preg_replace(
        '/\b\d{6,}:AA[A-Za-z0-9_-]{20,}\b/', '[redacted]', $text);
    $text = preg_replace(
        '/\b(?:(?:AKIA|ASIA|ABIA|ACCA)[0-9A-Z]{16}|gh[opusr]_[A-Za-z0-9]{20,}'
        . '|github_pat_[A-Za-z0-9_]{20,}|sk-(?:proj-)?[A-Za-z0-9_-]{16,}'
        . '|xox[a-z][.-][A-Za-z0-9.-]{10,}|xapp-[A-Za-z0-9-]{10,}'
        . '|glpat-[A-Za-z0-9_-]{10,}|AIza[A-Za-z0-9_-]{10,}'
        . '|SG\.[A-Za-z0-9_-]{10,}(?:\.[A-Za-z0-9_-]+)?'
        . '|npm_[A-Za-z0-9]{10,}|pypi-[A-Za-z0-9_-]{10,}'
        . '|dapi[A-Za-z0-9]{10,}|hf_[A-Za-z0-9]{10,}'
        . '|r8_[A-Za-z0-9]{10,}|dop_v1_[A-Za-z0-9]{10,}'
        . '|xai-[A-Za-z0-9_-]{10,}|[a-z]+_(?:live|test)_[A-Za-z0-9]{10,}'
        . '|GOCSPX-[A-Za-z0-9_-]{10,}'
        . '|whsec_[A-Za-z0-9]{10,}|ya29\.[A-Za-z0-9_-]{10,}'
        . '|sh(?:pat|ppa|pss|pca)_[A-Za-z0-9]{10,}'
        . '|dckr_pat_[A-Za-z0-9_-]{10,}|gldt-[A-Za-z0-9_-]{10,}'
        . '|tskey-[A-Za-z0-9_-]{10,}|gsk_[A-Za-z0-9]{10,}'
        . '|lin_api_[A-Za-z0-9]{10,}|secret_[A-Za-z0-9]{10,}'
        . '|ntn_[A-Za-z0-9]{10,}|gl(?:rt|soat)-[A-Za-z0-9_-]{10,}'
        . '|AAAA[A-Za-z0-9_-]{6,}:[A-Za-z0-9_-]{20,}'
        . '|sq0[a-z]{3}-[A-Za-z0-9_-]{10,}'
        . '|(?:re|pcsk|sbp|nfp|sntrys|phx)_[A-Za-z0-9_-]{10,}'
        . '|AT[AC]TT[A-Za-z0-9_-]{10,}|CFPAT-[A-Za-z0-9_-]{10,}'
        . '|hv[bsr]\.[A-Za-z0-9_-]{10,}|pscale_tkn_[A-Za-z0-9_-]{10,}'
        . '|csk-[A-Za-z0-9_-]{10,}|fw_[A-Za-z0-9_-]{10,}|mfa\.[A-Za-z0-9_-]{10,}'
        . '|EAACEdEose0cBA[A-Za-z0-9_-]{8,}|pplx-[A-Za-z0-9_-]{10,}'
        . '|tvly-[A-Za-z0-9_-]{10,}|1//0[A-Za-z0-9_-]{10,})\b/',
        '[redacted]', $text);
    // Password-hash material redacts by shape, no label needed:
    // bcrypt, sha512crypt/sha256crypt/md5crypt, argon2 PHC strings.
    $text = preg_replace(
        '/(?:pbkdf2_(?:sha256|sha1|md5)\$\d+\$[^\s$]+\$[A-Za-z0-9+\/=]{10,}'
        . '|\$(?:2[aby]\$\d{2}\$[.\/A-Za-z0-9]{20,}'
        . '|(?:1|5|6|7|y)\$[^$\s]+\$[.\/A-Za-z0-9]{10,}'
        . '|argon2(?:id|i|d)\$[^\s]+))/',
        '[redacted]', $text);
    // PHP config canonical forms: define('DB_PASSWORD', 'x') and
    // $cfg['blowfish_secret'] = 'x' put a comma/bracket between the
    // quoted label and the quoted value, breaking label adjacency.
    $config_label = '(?:' . $label . '|' . $container . '|' . $config_only . ')';
    foreach (["'", '"'] as $lq) {
        foreach (["'", '"'] as $vq) {
            $text = preg_replace(
                '/(\bdefine\s*\(\s*' . $lq . '_*(?:' . $config_label . ')'
                . $lq . '\s*,\s*' . $vq . ')'
                . '(?:\\\\.|[^' . $vq . '])*(' . $vq . ')/i',
                '$1[redacted]$2', $text);
            $text = preg_replace(
                '/(\[\s*' . $lq . '_*(?:' . $config_label . ')'
                . $lq . '\s*\]\s*=\s*' . $vq . ')'
                . '(?:\\\\.|[^' . $vq . '])*(' . $vq . ')/i',
                '$1[redacted]$2', $text);
        }
    }
    // PHP variable assignment with a secret-bearing name
    // ($db_pass, $salt, $authKey): value quoted or bare.
    $text = preg_replace(
        '/(\$(?:salt|pass|password|secret|token|dsn|vault)\s*=\s*)'
        . '(?:"(?:\\\\.|[^"])*"|\'(?:\\\\.|[^\'])*\'|[^\s;]+)/i',
        '$1[redacted]', $text);
    $text = preg_replace(
        '/(\$[A-Za-z_][A-Za-z0-9_]*'
        . '(?:(?i:_(?:pass|password|passwd|secret|token|key|salt|auth|credential|dsn|vault)(?:_|$))'
        . '|(?-i:(?:Pass|Password|Secret|Token|Key|Salt|Auth)(?:[A-Z]|$))'
        . '|(?i:^(?:pass|password|salt|secret|token|dsn|vault)$))'
        . '[A-Za-z0-9_]*\s*=\s*)'
        . '(?:"(?:\\\\.|[^"])*"|\'(?:\\\\.|[^\'])*\'|[^\s;]+)/',
        '$1[redacted]', $text);
    // Credential-container labels, separator form only.
    $text = preg_replace(
        '/\b(_*' . $container . '\s*[:=]\s*)'
        . '(?:"(?:\\\\.|[^"])*"|\'(?:\\\\.|[^\'])*\'|[^\s,;}]+)/i',
        '$1[redacted]', $text);
    // chpasswd carries user:password on stdin: echo-pipe, inline
    // heredoc, and heredoc body line forms.
    $text = preg_replace(
        '/([A-Za-z0-9_.-]+:)[^\s\'"|]+(\s*[\'"]?\s*\|\s*chpasswd\b)/i',
        '$1[redacted]$2', $text);
    $text = preg_replace(
        '/(\bchpasswd\b[^\n]*?\b[A-Za-z0-9_.-]+:)[^\s\'"]+/i',
        '$1[redacted]', $text);
    $text = preg_replace(
        '/(\bchpasswd\s*<<-?\s*[\'"]?\w+[\'"]?\s*\n\s*[A-Za-z0-9_.-]+:)'
        . '[^\s]+/i',
        '$1[redacted]', $text);
    // netrc machine/login/password sequence.
    $text = preg_replace(
        '/(\bmachine\s+\S+\s+login\s+\S+\s+password\s+)\S+/i',
        '$1[redacted]', $text);
    // pgpass host:port:database:user:password line (wildcards too).
    $text = preg_replace(
        '/(?m)^([^\s:]+:(?:\d+|\*):[^\s:]+:[^\s:]+:)[^\s]+/',
        '$1[redacted]', $text);
    $text = preg_replace(
        '/(\bpgpass\b[^\n]*?[^\s:]+:(?:\d+|\*):[^\s:]+:[^\s:]+:)'
        . '[^\s]+/i',
        '$1[redacted]', $text);
    // curl config user = admin:password (quoted or bare).
    $text = preg_replace(
        '/(\buser\s*=\s*["\']?[^\s:\'"]+:)[^\s\'"]+/i',
        '$1[redacted]', $text);
    // htpasswd plain/-n forms carry the password as last argument;
    // a lone argument is help/prose and -c creates the file (the
    // last argument is then the user, not a password).
    $text = preg_replace_callback(
        '/\b(_*(?:Set-)?Cookie2?(?:\s*[:=]\s*|\s+))([^\n]*)/i',
        function ($m) {
            // Quoted cookie values consumed whole, spaces included.
            $out = preg_replace(
                '/([A-Za-z0-9_.\-]+\s*=\s*)(?:"(?:\\\\.|[^"])*"'
                . "|'(?:\\\\.|[^'])*'|[^;\s]+)/",
                '$1[redacted]', $m[2]);
            // Opaque value with no name=value pair: only in the
            // header-colon or equals config form, so bare prose
            // ("cookie recipe") stays readable.
            if (strpos($m[1], ':') !== false
                || strpos($m[1], '=') !== false) {
                $parts = explode(';', $out);
                if (preg_match('/^\s*(?:"[^"]*"|\'[^\']*\'|[^=\s]+)/', $parts[0], $fm)
                    && strpos($fm[0], '=') === false
                    && strpos($fm[0], '[redacted]') === false) {
                    $parts[0] = preg_replace(
                        '/^(\s*)(?:"[^"]*"|\'[^\']*\'|\S+)/',
                        '$1[redacted]', $parts[0], 1);
                }
                foreach ($parts as $i => $part) {
                    if (preg_match('/^\s*\S+\s*$/', $part)
                        && strpos($part, '[redacted]') === false) {
                        $parts[$i] = preg_replace('/\S+/', '[redacted]', $part);
                    }
                }
                $out = implode(';', $parts);
            }
            return $m[1] . $out;
        }, $text);
    // Session-id label family in all spellings/prefixes, bare or
    // with separator (session_id, sessionId, ASP.NET_SessionId).
    $text = preg_replace(
        '/\b((?:[A-Za-z0-9]+[._-])?session[-_.]?id)'
        . '(?:\s*[:=]\s*|\s+)(?:"[^"]*"|[^;\s&,}"\']+)/i',
        '$1 [redacted]', $text);
    $text = preg_replace(
        '/\b((?:PHPSESSID|JSESSIONID|connect\.sid|sid'
        . '|wordpress_(?:logged_in|sec)_[A-Za-z0-9]+'
        . '|session(?:id)?)\s*=\s*)'
        . '(?:"(?:\\\\.|[^"])*"|[^;\s&,}"\']+)/i',
        '$1[redacted]', $text);
    // XML config elements carry the value between tags, where
    // label/separator patterns miss it. Element names derive from
    // the same strong/weak label set as every other form (never a
    // second enumerated list that drifts), with an optional XML
    // namespace prefix ("<wsse:Password>", "<saml:Assertion>").
    $text = preg_replace(
        '/<((?:[A-Za-z][A-Za-z0-9_.-]*:)?_*(?:' . $label
        . '|authorization|signature|hmac|cookie|bearer|basic|session|auth|(?:[a-z0-9]+[-_.])*[a-z0-9]*[a-z]?srf|nonces?|' . $container . '|' . $config_only . '))'
        . '(?:\s[^>]*)?>.*?<\/\1\s*>/is',
        '<$1>[redacted]</$1>', $text);
    // Quoted config labels are the canonical pasted form
    // ("client_secret": "x", 'api_key': 'x'): the quote breaks
    // label/separator adjacency, so redact the quoted value in
    // place first, keeping the surrounding structure readable.
    // An escaped quote inside the quoted value ("abc\"def") is part
    // of the value, never its end, so the remainder cannot leak.
    $text = preg_replace(
        '/(["\'])(_*(?:(?:authorization|cookie|bearer|basic|signature|sig|hmac|sid|session|auth|(?:[a-z0-9]+[-_.])*[a-z0-9]*[a-z]?srf|nonces?|' . $container . '|' . $config_only . ')|' . $label . '))\1(\s*(?:=>|[:=])\s*)(["\'])'
        . '(?:\\\\.|(?!\4)[\s\S])*\4/i',
        '$1$2$1$3$4[redacted]$4', $text);
    // Bare session/auth/csrf/xsrf/nonce labels, and joined labels
    // ending in csrf/xsrf ("anti_csrf:", "anticsrf:"), redact only in config
    // form ("session: X", "auth=X", "csrf: X", "nonce: X"); prose
    // ("auth is required", "session expired", "csrf protection is
    // enabled", "nonce protection is enabled")
    // stays readable. Quoted forms above.
    $text = preg_replace(
        '/\b(_*(?:session|auth|(?:[a-z0-9]+[-_.])*[a-z0-9]*[a-z]?srf|nonces?))["\']?\s*[:=]\s*'
        . '(?![\s=>]*["\']?\[redacted\])' . $clause . '/i',
        '$1 [redacted]', $text);
    // Standalone config labels colon/equals form; short status
    // values ("response=ok") stay readable.
    $text = preg_replace(
        '/\b(_*(?:' . $config_only . '))["\']?\s*[:=]\s*'
        . '(?=\S{4,})(?![\s=>]*["\']?\[redacted\])' . $clause . '/i',
        '$1 [redacted]', $text);
    // Standalone config labels with is/dash/bare separators
    // ("salt is X", "hash - X", "digest X") redact only when the
    // value looks like a secret (digit-bearing, or a long token),
    // so prose ("the verifier is checking", "hash browns",
    // "the mac is broken") stays readable.
    $text = preg_replace(
        '/(_*(?:' . $config_only . '))["\']?\s+'
        . '(?:(?:is|are)\s+|-\s+)?'
        . '(?=(?:\S*\d\S{5,}|[\w+\/=.-]{10,}))'
        . '(?![\s=>]*["\']?\[redacted\])' . $clause . '/i',
        '$1 [redacted]', $text);
    // "are" is a separator for strong labels only ("recovery codes
    // are X", "seed words are X"); weak labels keep prose readable
    // ("tokens are expired").
    $text = preg_replace(
        '/\b(_*(?:' . $strong . '|' . $strong_sep . '))\b["\']?'
        . '(?:\s*["\']?\s*(?:are|is|=>|:|=|-)\s*["\']?\s*)+'
        . '(?![\s=>]*["\']?\[redacted\])' . $clause . '/i',
        '$1 [redacted]', $text);
    $text = preg_replace(
        '/\b(_*(?:' . $label . '))\b["\']?'
        . '(?:\s*["\']?\s*(?:is|=>|:|=|-)\s*["\']?\s*)+'
        . '(?![\s=>]*["\']?\[redacted\])' . $clause . '/i',
        '$1 [redacted]', $text);
    // Bare seed/pass adjacency is a volunteered value ("seed X",
    // "pass X"); common prose continuations stay readable
    // ("seed planting", "pass the salt", "pass this message").
    $text = preg_replace(
        '/\b(_*(?:seed|pass))\s+'
        . '(?!(?:planting|the|this|that|it|me|us|along|through|over'
        . '|phrase|phrases|words?|is|are|was|to|for|a|an|my|your'
        . '|help|please|message|salt|along)\b)'
        . '(?![\s=>]*["\']?\[redacted\])' . $clause . '/i',
        '$1 [redacted]', $text);
    // Bare joined anti-csrf labels ("anti_csrf X", "anticsrf X")
    // are volunteered values; prose continuations stay readable.
    $text = preg_replace(
        '/\b(_*(?:anti[-_.]?|[a-z0-9]+[-_.])[a-z]?srfs?)\s+'
        . '(?!(?:protection|is|are|was|enabled|disabled|missing|value'
        . '|token|check|validation|header|cookie|form|page|help)\b)'
        . '(?![\s=>]*["\']?\[redacted\])' . $clause . '/i',
        '$1 [redacted]', $text);
    // Bare strong label: adjacency is a volunteered secret whatever
    // it contains ("password correcthorse"), so consume the clause.
    $text = preg_replace(
        '/\b(_*(?:' . $strong . '))["\']?\s+(?![\s=>]*["\']?\[redacted\])'
        . $clause . '/i',
        '$1 [redacted]', $text);
    // Bare weak label only when the value looks like a secret
    // (contains a digit, or is a long token), so "token expired"
    // and "keys to the office" stay readable; then consume the
    // clause so a multi-word value cannot leak past its first token.
    $text = preg_replace(
        '/\b(_*(?:' . $weak . '))["\']?\s+'
        . '(?=\S*\d|[\w-]{8,}\b)(?![\s=>]*["\']?\[redacted\])'
        . $clause . '/i',
        '$1 [redacted]', $text);
    $text = preg_replace('/[\w.+-]+@[\w-]+\.[\w.]+/', '[email redacted]', $text);
    // Phone numbers and grouped long identifiers (card, ICCID) in
    // full, including the last group; then split one-time codes.
    $text = preg_replace('/\(?\b\d{3}\)?[ -]\d{3}[ -]\d{4}\b/',
        '[identifier redacted]', $text);
    $text = preg_replace('/(?<!\d)\+?(?:\d[ -]?){9,}\d(?!\d)/',
        '[identifier redacted]', $text);
    $text = preg_replace('/\b\d{4}(?:[ -]\d{4})+\b/', '[identifier redacted]', $text);
    $text = preg_replace('/\b\d{3}[ -]\d{3}\b/', '[code redacted]', $text);
    $text = preg_replace('/\b\d{13,}\b/', '[identifier redacted]', $text);
    $text = preg_replace('/\b\d{4,8}\b(?![-]\d)/', '[code redacted]', $text);
    return $text;
}

/**
 * Alert opt-out applies only when it was set by the eSIM owner
 * themselves; another account's opt-out never silences the owner.
 */
function csc_alert_optout_applies($optout_user_id, $owner_id) {
    return $optout_user_id && $owner_id
        && (int) $optout_user_id === (int) $owner_id;
}

/** One alert per threshold (80/95/100%), expiry 48h/24h, deduped. */
function csc_due_alerts($used_pct, $hours_to_expiry, $already_sent, $opted_out = false) {
    if ($opted_out) { return []; }
    $due = [];
    foreach ([80, 95, 100] as $threshold) {
        if ($used_pct !== null && $used_pct >= $threshold) {
            $due[] = 'usage_' . $threshold;
        }
    }
    if ($hours_to_expiry !== null && $hours_to_expiry <= 48) { $due[] = 'expiry_48h'; }
    if ($hours_to_expiry !== null && $hours_to_expiry <= 24) { $due[] = 'expiry_24h'; }
    return array_values(array_diff($due, (array) $already_sent));
}

/**
 * After a top-up the usage thresholds re-arm for the new allowance;
 * expiry alerts already sent stay sent for this validity period.
 */
function csc_alerts_rearm_after_topup($already_sent) {
    return array_values(array_filter((array) $already_sent, function ($a) {
        return strpos((string) $a, 'usage_') !== 0;
    }));
}

/**
 * Usage is stale when the last supplier reading is older than the
 * threshold (default 15 minutes, UTC epoch seconds) or missing.
 */
function csc_usage_is_stale($updated_at, $now, $threshold_seconds = 900) {
    if (!$updated_at || !$now) { return true; }
    $age = (int) $now - (int) $updated_at;
    // A future-dated reading is bogus, never fresh.
    return $age < 0 || $age > (int) $threshold_seconds;
}

/**
 * A top-up confirmation is valid only while its quote is unexpired
 * and its idempotency key is present and never used before, so a
 * retried confirmation cannot double-charge or double-provision.
 */
function csc_confirmation_valid($quote_expires_at, $now, $idempotency_key, $seen_keys) {
    if (!$quote_expires_at || !$now || (int) $now >= (int) $quote_expires_at) {
        return false;
    }
    if (!is_string($idempotency_key) || $idempotency_key === '') { return false; }
    return !in_array($idempotency_key, (array) $seen_keys, true);
}

/** Compatible top-up only for the same plan family (T-API-C09). */
function csc_topup_compatible($plan_family, $topup_family) {
    return $plan_family !== '' && $plan_family !== null
        && $plan_family === $topup_family;
}

/**
 * Supplier writes: read-only allowlist for chat, explicit confirmation
 * required, and never while provisioning dry-run is on.
 */
function csc_supplier_write_allowed($action, $dry_run, $confirmed) {
    $allowlist = ['topup']; // only write chat may ever request, via checkout
    if (!in_array($action, $allowlist, true)) { return false; }
    if ($dry_run) { return false; }
    return (bool) $confirmed;
}

function csc_needs_handoff($intent, $failed_attempts) {
    return $intent === 'handoff' || $intent === 'unknown'
        || (int) $failed_attempts >= 2;
}

/** Handoff ticket payload to the support@ role identity (no send here). */
function csc_handoff_ticket($user_id, $intent, $transcript) {
    return [
        'to' => apply_filters('csc_support_role_address', 'support@chilly.red'),
        'account' => 'account:***' . substr((string) $user_id, -1),
        'intent' => $intent,
        'summary' => csc_redact($transcript),
    ];
}

/**
 * Answer one intent. Account-specific intents (usage, topup, alerts
 * about a specific eSIM) require the logged-in owner; anyone else is
 * refused without confirming whether the eSIM/order exists.
 * $esim is caller-supplied dashboard-scope data; no product data is
 * hardcoded here and no supplier call is made.
 */
function csc_answer($intent, $user_id, $esim = []) {
    $account_intents = ['usage', 'topup'];
    if (in_array($intent, $account_intents, true)) {
        if (!$user_id || !isset($esim['owner_id'])
            || (int) $esim['owner_id'] !== (int) $user_id) {
            return ['ok' => false, 'handoff' => false, 'message' =>
                'I can only discuss an eSIM with the account that owns it. '
                . 'Please log in and open your dashboard, or ask for a human.'];
        }
    }
    $masked = isset($esim['iccid']) ? csc_mask_id($esim['iccid']) : '****';
    switch ($intent) {
        case 'install':
            return ['ok' => true, 'handoff' => false, 'message' =>
                'Install: Settings > add eSIM > scan the QR from your logged-in '
                . 'order page (manual activation details are on that page too; '
                . 'never paste them into chat). Enable data roaming for the eSIM '
                . 'line, select it for mobile data, then restart. Do not delete '
                . 'the eSIM profile to retry; deleting can require a paid reissue. '
                . 'If the profile already shows as installed, do not scan the QR '
                . 'again. A carrier-locked phone cannot use another eSIM until '
                . 'the carrier unlocks it. '
                . 'Still no service? Ask for a human with your device model, OS '
                . 'version and destination country.'];
        case 'usage':
            $stale = !empty($esim['stale'])
                || (isset($esim['updated_at'])
                    && csc_usage_is_stale($esim['updated_at'], $esim['now'] ?? time()));
            if (!isset($esim['used_pct']) || $esim['used_pct'] === null || $stale) {
                return ['ok' => true, 'handoff' => false, 'message' =>
                    "Usage for eSIM $masked is currently unknown or stale, so I "
                    . 'will not guess a balance. Please check your dashboard for '
                    . 'the last-updated figure.'];
            }
            $msg = "eSIM $masked has used {$esim['used_pct']}% of its high-speed allowance.";
            if (!empty($esim['throttle_kbps'])) {
                $msg .= " After the high-speed allowance the fair use throttle "
                    . "caps speed at {$esim['throttle_kbps']} Kbps.";
            }
            return ['ok' => true, 'handoff' => false, 'message' => $msg];
        case 'alerts':
            return ['ok' => true, 'handoff' => false, 'message' =>
                'Usage alerts fire once per threshold at 80%, 95% and 100% of '
                . 'the high-speed allowance, plus expiry alerts 48h and 24h '
                . 'before validity ends, from '
                . apply_filters('csc_orders_role_address', 'orders@chilly.red')
                . '. You can manage alert channels in your dashboard.'];
        case 'topup':
            $compatible = csc_topup_compatible(
                $esim['plan_family'] ?? '', $esim['topup_family'] ?? '');
            return ['ok' => $compatible, 'handoff' => false, 'message' =>
                $compatible
                ? "A compatible top-up is available for eSIM $masked. Price, "
                  . 'added data and validity are shown before confirmation, and '
                  . 'checkout happens in the store, not in chat. The top-up page '
                  . 'stays reachable with no data left.'
                : 'That top-up is not compatible with this plan family, so it '
                  . 'cannot be sold for this eSIM. A human can check alternatives.'];
        default: // handoff / unknown
            return ['ok' => true, 'handoff' => true, 'message' =>
                'I am an automated assistant and this needs a human. I can '
                . 'create a support ticket with a summary of this chat; a human '
                . 'will reply by email.'];
    }
}

/** REST surface: login required, handler still ownership-checks. */
function csc_register_routes() {
    if (!function_exists('register_rest_route')) { return; }
    register_rest_route('chilly/v1', '/support-chat', [
        'methods' => 'POST',
        'permission_callback' => function () { return is_user_logged_in(); },
        'callback' => function ($request) {
            $intent = csc_classify_intent($request->get_param('message') ?? '');
            // eSIM data comes from the caller's own dashboard scope only;
            // this slice wires no supplier lookup and no write path.
            return csc_answer($intent, get_current_user_id(), []);
        },
    ]);
}
add_action('rest_api_init', 'csc_register_routes');
