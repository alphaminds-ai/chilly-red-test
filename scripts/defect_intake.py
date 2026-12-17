#!/usr/bin/env python3
"""Fingerprint/dedupe helper: python3 scripts/defect_intake.py area page symptom"""
import hashlib,sys,json
area,page,symptom=(sys.argv[1:4]+["","",""])[:3]
fp=hashlib.sha256(f"{area}|{page}|{symptom}".lower().encode()).hexdigest()[:12]
print(json.dumps({"fingerprint":fp,"linear_search":f"defect:{fp}","labels":["agent:defect-hunter",f"area:{area}"],"branch":f"agent/defect-hunter/{fp}"}))
