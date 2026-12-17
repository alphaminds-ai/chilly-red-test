#!/usr/bin/env python3
# T-ANA-1..5 ALP-10: disabled/blank IDs, consent denied, ID format, no PII, purchase gate.
import json,pathlib,re,sys
R=pathlib.Path(__file__).resolve().parents[2]
c=json.loads((R/'tests/analytics/fixtures/analytics-config-template.json').read_text())
spec=(R/'specs/011-analytics-config-consent-events.md').read_text()
fails=[]
if c['enabled']: fails.append('analytics must stay disabled until Sohail IDs')
for k in ('ga4_measurement_id','gtm_container_id','meta_pixel_id','search_console_verification'):
    if c[k]: fails.append(f'{k} must be blank in Git template')
if any(v!='denied' for v in c['consent_defaults'].values()): fails.append('consent defaults must be denied')
def valid(k,v):
    return bool(re.fullmatch({'ga4_measurement_id':r'G-[A-Z0-9]+','gtm_container_id':r'GTM-[A-Z0-9]+','meta_pixel_id':r'[0-9]+'}[k],v or ''))
if valid('ga4_measurement_id','UA-123') or valid('gtm_container_id','GTM') or valid('meta_pixel_id','abc'): fails.append('malformed ID accepted')
if not valid('ga4_measurement_id','G-'+'MOCK123'): fails.append('mock GA4 format rejected')
if c['purchase_requires']!='confirmed_paid_not_dry_run': fails.append('purchase gate missing')
for f in ('email','iccid','imsi','txid','wholesale_price'):
    if f not in c['forbidden_payload_fields']: fails.append(f'forbidden field {f} missing')
for k in ('ALP-10','zero','Consent Mode','honest zeros'):
    if k not in spec: fails.append(f'spec missing {k}')
print('FAIL',fails) if fails else print('analytics config checks pass (T-ANA-1..5, disabled awaiting IDs)')
sys.exit(1 if fails else 0)
