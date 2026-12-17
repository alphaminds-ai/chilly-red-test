#!/usr/bin/env python3
import json, pathlib, subprocess, sys, tempfile, unittest
ROOT = pathlib.Path(__file__).resolve().parents[2]
class Gate(unittest.TestCase):
    def run_gate(self, *args):
        return subprocess.run([sys.executable, str(ROOT/'scripts/security_gate.py'), *args],
                              capture_output=True, text=True, cwd=ROOT)
    def test_clean_repo_passes(self):  # SEC-01..06 clean
        r = self.run_gate(); self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn('SEC gate pass', r.stdout)
    def test_sbom_provenance(self):  # SEC-07
        with tempfile.TemporaryDirectory() as d:
            s, p = f'{d}/sbom.json', f'{d}/prov.json'
            r = self.run_gate('--sbom', s, '--provenance', p); self.assertEqual(r.returncode, 0, r.stdout)
            self.assertEqual(json.loads(pathlib.Path(s).read_text())['bomFormat'], 'CycloneDX')
            self.assertIn('slsa.dev/provenance', json.loads(pathlib.Path(p).read_text())['predicateType'])
    def test_checklist_and_spec_exist(self):  # SEC-08 docs
        for f in ('docs/OWASP-DEVSECOPS-CHECKLIST.md', 'specs/003-owasp-devsecops-pipeline.md',
                  '.github/workflows/security.yml'):
            self.assertTrue((ROOT/f).exists(), f)
        wf = (ROOT/'.github/workflows/security.yml').read_text()
        for needle in ('gitleaks', 'semgrep', 'trivy', 'sbom', 'zap', 'test.blackbyte.net'):
            self.assertIn(needle, wf.lower())
        self.assertNotIn('chilly.red', wf.replace('chilly-red-test', ''))  # DAST never live
    def test_semgrep_exclusion_compensated_and_documented(self):  # SEC-09
        wf = (ROOT/'.github/workflows/security.yml').read_text()
        if 'echoed-request' in wf:  # excluded rule must stay compensated + documented
            gate = (ROOT/'scripts/security_gate.py').read_text()
            self.assertIn('echoed-request compensating control', gate)
            self.assertTrue((ROOT/'docs/SEMGREP-TRIAGE-2026-12-17.md').exists())
        self.assertIn('--severity ERROR', wf)  # ERROR rules still block
        self.assertIn('--error', wf)
if __name__ == '__main__': unittest.main(verbosity=2)
