#!/usr/bin/env python3
"""ALP-67: deploy must purge staging LiteSpeed cache (stale max-age=604800)."""
import pathlib, sys
root = pathlib.Path(__file__).resolve().parents[2]
mu = (root / 'wp-content/mu-plugins/chilly-deploy-cache-purge.php').read_text()
wf = (root / '.github/workflows/deploy.yml').read_text()
checks = {
    'mu staging host guard': "test.blackbyte.net" in mu,
    'mu purge_all': 'litespeed_purge_all' in mu,
    'mu marker compare': 'chilly_last_purged_deploy_marker' in mu,
    'wf writes marker': '.chilly-deploy-marker' in wf and 'GITHUB_SHA' in wf,
    'wf cache-busted trigger': 'deploycb=' in wf,
    'wf staging only': 'chilly.red' not in wf,
}
fails = [k for k, v in checks.items() if not v]
print('FAIL', fails) if fails else print('ALP-67 deploy cache purge checks pass')
sys.exit(1 if fails else 0)
