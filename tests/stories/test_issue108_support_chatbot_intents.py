#!/usr/bin/env python3
"""Issue #108: support/chatbot help-intents spec completeness checker.

Spec/intents only. Fails until docs/support-chatbot-intents-108.md covers
every acceptance item from issue #108 / SPEC-008 alerts row.
"""
import pathlib, sys
root = pathlib.Path(__file__).resolve().parents[2]
doc = root / 'docs' / 'support-chatbot-intents-108.md'
assert doc.exists(), 'missing docs/support-chatbot-intents-108.md'
t = doc.read_text().lower()
required = {
 'install intent': ['install', 'qr', 'manual activation'],
 'usage/FUP intent': ['usage', 'fair use', 'throttle', 'speed cap'],
 'alert thresholds': ['80%', '95%', '100%', 'one alert per threshold'],
 'expiry alerts': ['48h', '24h', 'expiry'],
 'compatible top-up': ['compatible top-up', 'no data left', 'same plan family'],
 'ownership check': ['ownership', 'logged-in', 'another customer', 'masked'],
 'human handoff': ['human handoff', 'support@', 'ticket'],
 'no supplier writes': ['no supplier write', 'explicit confirmation', 'dry-run'],
 'honest unknown': ['unknown', 'stale', 'never invent'],
 'no secrets': ['never ask', 'password', 'one-time code'],
 'test ids': ['t-int-c09', 't-api-c09'],
 'staging only': ['staging', 'live parked'],
}
missing = [k for k, words in required.items() if not all(w in t for w in words)]
assert not missing, f'spec missing acceptance coverage: {missing}'
print('issue108 support-chatbot intents spec ok')
