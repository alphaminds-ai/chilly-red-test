# Analytics config runbook (ALP-10, SPEC-011)
Status: DISABLED - awaiting Sohail IDs. Live parked, dry-run ON, staging only.
Config template: tests/analytics/fixtures/analytics-config-template.json
(all IDs blank, enabled=false, consent required). Sohail enters real IDs in
WP plugin settings (super-admin) - never Git/chat. Enable order: consent
banner live -> staging IDs + DebugView verify zero pre-consent calls ->
Sohail approval -> production IDs. Kill-switch: enabled=false.
Blockers/dashboard values: GA4 G-ID (+staging stream), GTM ID or GA4-direct,
Meta Pixel ID or none, Search Console property+DNS verification, consent copy.
Agent: analytics
