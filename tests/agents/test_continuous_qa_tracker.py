#!/usr/bin/env python3
import pathlib,sys
r=pathlib.Path(__file__).resolve().parents[2]
need={'specs/014-continuous-qa-activity-tracker.md':['manual dark','ALL aspects','Linear','Notion','dashboard','30m','2h','QA-01','QA-04'],
'docs/CONTINUOUS-QA-ACTIVITY-TRACKER.md':['dark/light','Linear','Notion'],
'agents/qa-playwright.md':['SPEC-014','ALL aspects'],
'agents/notion-linear.md':['SPEC-014','30m'],
'docs/AGENTS-REGISTRY.md':['SPEC-014','All agents continuously']}
fails=[f"{k} missing {s}" for k,ss in need.items() for s in ss if s not in (r/k).read_text()]
print('FAIL',fails) if fails else print('continuous QA tracker pass')
sys.exit(1 if fails else 0)
