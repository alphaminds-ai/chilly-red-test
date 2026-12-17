#!/usr/bin/env python3
# T-API-S05..S07 ALP-9: blank/blocked intake, fail-closed validation, no invented prices.
import json,pathlib,sys
R=pathlib.Path(__file__).resolve().parents[2]
t=json.loads((R/'tests/api/rate-mapping-template.json').read_text())
spec=(R/'specs/010-supplier-rate-mapping.md').read_text()
fails=[]
if t['multibyte']['rate_sheet_received'] or t['multibyte']['rows']: fails.append('multibyte rows invented before sheet')
if t['quadcell']['rows']: fails.append('quadcell rows invented before export')
row=t['example_blank_row']
if row['wholesale_price'] is not None or row['public_price'] is not None or row['public_visibility']!='hidden': fails.append('blank row must be hidden, price blank')
def validate(r):
    if not r.get('supplier_package_code') or r.get('wholesale_price') is None or not r.get('wholesale_currency') or not r.get('source'): return 'draft-hidden'
    if r['wholesale_price']<=0: return 'rejected'
    if 'unlimited' in str(r.get('data_gb_or_unlimited_fup','')).lower() and not r.get('fup_speed_kbps'): return 'rejected'
    return 'priced-draft'
if validate(row)!='draft-hidden': fails.append('incomplete row not fail-closed')
mock=dict(row,supplier_package_code='MOCK-ONLY',wholesale_price=0,wholesale_currency='USD',source='mock')
if validate(mock)!='rejected': fails.append('zero wholesale not rejected')
mock.update(wholesale_price=1,data_gb_or_unlimited_fup='unlimited')
if validate(mock)!='rejected': fails.append('unlimited without FUP speed not rejected')
for k in ('ALP-9','dry-run ON','zero invented rates','Sohail approves publish'):
    if k not in spec: fails.append(f'spec missing {k}')
print('FAIL',fails) if fails else print('supplier rate-mapping checks pass (T-API-S05..S07, blocked-pending-supplier)')
sys.exit(1 if fails else 0)
