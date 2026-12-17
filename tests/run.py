#!/usr/bin/env python3
import json, pathlib, sys
root=pathlib.Path(__file__).parent
fails=[]
for p in sorted((root/'api/fixtures').glob('*.json')):
    d=json.loads(p.read_text())
    for k in ('supplier','method','path','mock_response'):
        if k not in d: fails.append(f"{p.name} missing {k}")
    if any(s in p.read_text().lower() for s in ('api_key','secret','password')): fails.append(f"{p.name} possible secret")
specs=list((root.parent/'specs').glob('*.md'))
if len(specs)<3: fails.append('specs missing')
import subprocess
r=subprocess.run([sys.executable,'tests/stories/test_user_stories.py'],capture_output=True,text=True)
if r.returncode: fails.append('user_stories: '+r.stdout[-500:])
r=subprocess.run([sys.executable,'tests/stories/test_product_story_loop.py'],capture_output=True,text=True)
if r.returncode: fails.append('product_story_loop: '+r.stdout[-500:])
r=subprocess.run([sys.executable,'tests/agents/test_agent_registry.py'],capture_output=True,text=True)
if r.returncode: fails.append('agent_registry: '+r.stdout[-500:])
r=subprocess.run([sys.executable,'tests/guards/test_checkout_routing_guards.py'],capture_output=True,text=True)
if r.returncode: fails.append('guards: '+r.stdout[-500:])
r=subprocess.run([sys.executable,'tests/theme/test_dark_light.py'],capture_output=True,text=True)
if r.returncode: fails.append('dark_light: '+r.stdout[-500:])
r=subprocess.run([sys.executable,'tests/agents/test_continuous_qa_tracker.py'],capture_output=True,text=True)
if r.returncode: fails.append('continuous_qa: '+r.stdout[-500:])
r=subprocess.run([sys.executable,'tests/security/test_owasp_capability.py'],capture_output=True,text=True)
if r.returncode: fails.append('owasp_capability: '+r.stdout[-500:])
r=subprocess.run([sys.executable,'tests/agents/test_loop_closure.py'],capture_output=True,text=True)
if r.returncode: fails.append('loop_closure: '+r.stdout[-500:])
r=subprocess.run([sys.executable,'tests/stories/test_us002_honest_unlimited.py'],capture_output=True,text=True)
if r.returncode: fails.append('us002_honest_unlimited: '+r.stdout[-500:])
r=subprocess.run([sys.executable,'tests/agents/test_quality_security_gate.py'],capture_output=True,text=True)
if r.returncode: fails.append('quality_security_gate: '+r.stdout[-500:])
r=subprocess.run([sys.executable,'scripts/security_gate.py'],capture_output=True,text=True)
if r.returncode: fails.append('security_gate: '+r.stdout[-500:])
print('FAIL',fails) if fails else print(f'TDD checks pass: {len(specs)} specs, fixtures ok')
sys.exit(1 if fails else 0)
