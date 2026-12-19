# Secret rotation schedule (names only, never values)
| Secret | Where | Rotate | Owner |
|---|---|---|---|
| FTP_PASSWORD (ghdeploy staging) | DirectAdmin + GitHub Secrets chilly-red-test | 90 days, immediately on exposure/personnel change | Sohail/Muse |
| FTP_PASSWORD (live ghdeploy) | DirectAdmin + GitHub Secrets chilly-red | 90 days; live parked, rotate before any un-park | Sohail |
| ESIMACCESS_API_KEY / ESIMACCESS_API_SECRET | GitHub staging environment secret -> private config outside public_html (SPEC-061), entered by Sohail | 90 days / supplier advice / exposure | Sohail |
| MULTIBYTE_API_TOKEN | GitHub staging environment secret -> private config outside public_html (SPEC-061), entered by Sohail | Rotate before first use (plaintext email), then 90 days / exposure | Sohail |
| QUADCELL_API_KEY | GitHub staging environment secret -> private config outside public_html (SPEC-061), entered by Sohail | 90 days / supplier advice / exposure | Sohail |
| NOWPAYMENTS_API_KEY / NOWPAYMENTS_IPN_SECRET | GitHub staging environment secret -> private config outside public_html (SPEC-061), entered by Sohail | 90 days / exposure, rotate as a pair | Sohail |
| WP MCP token | WP admin | 90 days, split read/write when possible | Sohail/Muse |
| Mailbox passwords (role accounts) | DirectAdmin | 180 days / exposure | Sohail |
Procedure: generate in provider UI -> update GitHub/WP secret same session -> run staging deploy/QA smoke -> revoke old -> log date+name only in Linear/Notion. Never paste values in chat/Git/logs. Exposed = compromised: rotate first, investigate after.
Next due: staging FTP + supplier keys within 90 days of 2026-12-17 (by 2027-03-17); earlier if exposure.
