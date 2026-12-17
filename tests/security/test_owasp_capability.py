#!/usr/bin/env python3
import pathlib, unittest
ROOT = pathlib.Path(__file__).resolve().parents[2]
class OwaspCapability(unittest.TestCase):
    def test_spec023_and_plan_exist(self):  # OWASP-01
        for f in ('specs/023-owasp-security-engineer.md','docs/OWASP-CAPABILITY-PLAN.md'):
            self.assertTrue((ROOT/f).exists(), f)
    def test_coverage_matrix(self):  # OWASP-02 ASVS/WSTG/API/Top10/CICD
        t=(ROOT/'docs/OWASP-CAPABILITY-PLAN.md').read_text()
        for n in ('ASVS','WSTG','API Security Top 10','Top 10','CI/CD','PentAGI','Strix','100%'):
            self.assertIn(n,t)
    def test_production_authorization_gates(self):  # OWASP-03
        t=(ROOT/'docs/OWASP-CAPABILITY-PLAN.md').read_text()
        for n in ('Sohail written authorization','scope','window','rules of engagement','non-destructive','stop condition','rollback','live parked'):
            self.assertIn(n.lower(),t.lower())
    def test_charter_registry(self):  # OWASP-04
        for f in ('agents/pentest-security.md','docs/AGENTS-REGISTRY.md'):
            self.assertIn('SPEC-023',(ROOT/f).read_text(),f)
if __name__=='__main__': unittest.main(verbosity=2)
