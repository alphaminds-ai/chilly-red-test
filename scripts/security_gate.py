#!/usr/bin/env python3
"""Chilly OWASP DevSecOps gate (stdlib only, free, offline).
Checks: SAST-lite dangerous patterns, secret patterns (never echo values),
workflow hardening, dependency pinning report, IaC/container guardrails,
CODEOWNERS/Dependabot presence. Also emits CycloneDX-style SBOM + provenance.
Exit 1 on blocking findings; warnings printed but non-blocking.
"""
import argparse, hashlib, json, pathlib, re, sys, datetime
ROOT = pathlib.Path(__file__).resolve().parent.parent
SKIP = {'.git', 'dist', 'node_modules', 'qa-screenshots'}
TEXT = {'.php','.js','.mjs','.py','.yml','.yaml','.md','.json','.html','.css','.txt','.toml'}
fails, warns = [], []
def files():
    for p in sorted(ROOT.rglob('*')):
        if p.is_file() and not (set(p.relative_to(ROOT).parts) & SKIP) and p.suffix in TEXT:
            yield p
def rel(p): return str(p.relative_to(ROOT))
# SEC-01 secret scan (values never printed)
SECRET = re.compile(r'''(api[_-]?key|secret|password|passwd|token|private[_-]?key)\s*[:=]\s*["'][A-Za-z0-9_\-/+]{16,}["']|-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----|ghp_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}|AKIA[0-9A-Z]{16}''', re.I)
# SEC-02 SAST-lite
SAST = [
 (r'\beval\s*\(', 'eval() forbidden'),
 (r'\bunserialize\s*\(', 'unserialize() forbidden (object injection)'),
 (r'\b(shell_exec|passthru|proc_open|popen)\s*\(', 'shell execution forbidden'),
 (r'\b(md5|sha1)\s*\(', 'weak hash md5/sha1 forbidden for security use'),
 (r'\.innerHTML\s*=', 'innerHTML assignment (XSS) - use textContent'),
 (r'\.outerHTML\s*=|insertAdjacentHTML\s*\(', 'outerHTML/insertAdjacentHTML (XSS) - use textContent/DOM APIs'),
 (r'document\.write\s*\(', 'document.write forbidden'),
 (r'curl[^\n]*\|\s*(sh|bash)', 'curl|shell forbidden'),
 (r'http://(?!www\.w3\.org|schemas\.)', 'plain http:// URL - use https'),
]
for p in files():
    if rel(p) in ('scripts/security_gate.py',): continue
    for i, line in enumerate(p.read_text(errors='ignore').splitlines(), 1):
        if SECRET.search(line) and 'secrets.' not in line and '${{' not in line:
            fails.append(f'SEC-01 possible secret {rel(p)}:{i} (value redacted - remove + rotate)')
        if p.suffix in ('.php', '.js', '.mjs') and 'wp-content' in rel(p):
            for pat, msg in SAST:
                if re.search(pat, line): fails.append(f'SEC-02 SAST {rel(p)}:{i} {msg}')
            # Compensating control for the Semgrep echoed-request exclusion
            # (docs/SEMGREP-TRIAGE-2026-12-17.md): that rule false-positives on
            # WP-escaped output, so it is excluded in security.yml; this check
            # still blocks any output statement carrying a superglobal unless
            # an escaping/sanitising helper is on the same line.
            if p.suffix == '.php' and re.search(
                    r'\b(echo|print|printf|_e|__)\b[^;]*\$_(GET|POST|REQUEST|COOKIE|FILES)', line) \
                    and not re.search(r'\b(esc_html|esc_attr|esc_url|esc_textarea|wp_kses|sanitize_\w+|absint|intval)\b', line):
                fails.append(f'SEC-02 SAST {rel(p)}:{i} unescaped superglobal output (XSS, echoed-request compensating control)')
# SEC-03 workflow hardening
wf = list((ROOT/'.github/workflows').glob('*.yml')) if (ROOT/'.github/workflows').exists() else []
if not wf: fails.append('SEC-03 no workflows found')
for p in wf:
    t = p.read_text(errors='ignore')
    if 'pull_request_target' in t: fails.append(f'SEC-03 {rel(p)} pull_request_target forbidden (PPE)')
    if 'permissions:' not in t: fails.append(f'SEC-03 {rel(p)} missing least-privilege permissions')
    if re.search(r'permissions:\s*write-all', t): fails.append(f'SEC-03 {rel(p)} write-all forbidden')
    if 'dangerous-clean-slate: true' in t: fails.append(f'SEC-03 {rel(p)} dangerous-clean-slate forbidden')
    if re.search(r'echo[^\n]*\$\{\{\s*secrets\.', t): fails.append(f'SEC-03 {rel(p)} echoing secret forbidden')
    if 'protocol: ftp' in t and 'ftps' not in t: fails.append(f'SEC-03 {rel(p)} plain FTP forbidden, FTPS only')
    for m in re.finditer(r'(?:pipx|pip3?)\s+install\s+([^\s#]+)', t):
        if '==' not in m.group(1):
            warns.append(f'SEC-04 {rel(p)} unpinned tool install {m.group(1)}; pin ==version (browser workflow sync)')
    for m in re.finditer(r'uses:\s*([^\s#]+)', t):
        ref = m.group(1)
        if '@' not in ref: fails.append(f'SEC-04 {rel(p)} unpinned action {ref}')
        elif not re.search(r'@[0-9a-f]{40}$', ref):
            warns.append(f'SEC-04 {rel(p)} action {ref} tag-pinned; SHA-pin when Dependabot SHA updates enabled')
# SEC-05 governance files
co = ROOT/'.github/CODEOWNERS'
if not co.exists() or '/.github/' not in co.read_text(): fails.append('SEC-05 CODEOWNERS must cover /.github/')
dep = ROOT/'.github/dependabot.yml'
if not dep.exists() or 'github-actions' not in dep.read_text(): fails.append('SEC-05 Dependabot github-actions missing')
# SEC-06 IaC/container guardrails (only if present; absence = N/A, Trivy config in CI covers future)
for p in ROOT.rglob('Dockerfile*'):
    if set(p.relative_to(ROOT).parts) & SKIP: continue
    t = p.read_text(errors='ignore')
    if re.search(r'FROM\s+\S+:latest', t): fails.append(f'SEC-06 {rel(p)} :latest base image forbidden, pin digest/version')
    if 'USER ' not in t: warns.append(f'SEC-06 {rel(p)} no non-root USER')
for name in ('composer.json','package.json'):
    for p in ROOT.rglob(name):
        if set(p.relative_to(ROOT).parts) & SKIP: continue
        lock = p.with_name('composer.lock' if name=='composer.json' else 'package-lock.json')
        if not lock.exists(): fails.append(f'SEC-04 {rel(p)} without lockfile - commit lockfile for SCA/pinning')
def sbom():
    comps=[]
    for p in files():
        comps.append({'type':'file','name':rel(p),'hashes':[{'alg':'SHA-256','content':hashlib.sha256(p.read_bytes()).hexdigest()}]})
    for p in wf:
        for m in re.finditer(r'uses:\s*([^\s#]+)', p.read_text(errors='ignore')):
            comps.append({'type':'library','name':m.group(1),'purl':f'pkg:githubactions/{m.group(1)}'})
    return {'bomFormat':'CycloneDX','specVersion':'1.5','version':1,
      'metadata':{'timestamp':datetime.datetime.now(datetime.timezone.utc).isoformat(),'component':{'type':'application','name':'chilly-red-test'}},
      'components':comps}
def provenance():
    arts={}
    dist=ROOT/'dist'
    if dist.exists():
        for p in sorted(dist.glob('*')):
            if p.is_file(): arts[p.name]=hashlib.sha256(p.read_bytes()).hexdigest()
    return {'_type':'https://in-toto.io/Statement/v1','subject':[{'name':k,'digest':{'sha256':v}} for k,v in arts.items()],
      'predicateType':'https://slsa.dev/provenance/v1',
      'predicate':{'buildDefinition':{'buildType':'github-actions/chilly-ci','externalParameters':{'repo':'sohail-adnan/chilly-red-test'}},
                   'runDetails':{'builder':{'id':'https://github.com/actions/runner'}}}}
if __name__ == '__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--sbom'); ap.add_argument('--provenance'); a=ap.parse_args()
    for w in warns: print('WARN', w)
    if fails:
        print('\n'.join('FAIL '+f for f in fails)); sys.exit(1)
    print(f'SEC gate pass: {len(wf)} workflows, 0 blocking, {len(warns)} warnings (SHA-pin backlog)')
    if a.sbom: pathlib.Path(a.sbom).write_text(json.dumps(sbom(),indent=2)); print('SBOM', a.sbom)
    if a.provenance: pathlib.Path(a.provenance).write_text(json.dumps(provenance(),indent=2)); print('provenance', a.provenance)
