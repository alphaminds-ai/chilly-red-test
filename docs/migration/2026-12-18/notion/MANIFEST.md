# Notion export manifest — Chilly Software Factory migration, 2026-12-18

Migration Priority 1 slice C. Read-only inventory and export preparation.
Notion was not changed and nothing was published.

## Method

- Read `~/workspace/custom-skills/chilly-cicd/SKILL.md` first (CLI > MCP > browser; Git `specs/`+`docs/` source of truth, Notion is the readable mirror; never secrets/PII in Notion/Linear/Git).
- Notion connector found via `muse.connector_search`; doc at `/opt/hatch/connectors/notion/CONNECTOR.md`.
- CLI first: `/opt/hatch/bin/notion-cli status` reported `connected`; used `notion-search` and `notion-fetch` through the CLI. No browser used.
- Searches run (page_size 20–25): `Chilly Software Factory`, `Chilly`, `chilly-red-test`, `Software Factory`, `DevSecOps`, `Chilly Permanent Agent Registry`, `test.blackbyte.net`, `ALP-`, `agent registry`, `progress pending`, `handover chilly`, `AlphaMinds`.
- Every Chilly/factory search returned the same three pages. Unrelated hits (for example a 2025 portfolio page matching "software") were excluded and not exported.
- Each page was fetched in full. No `truncated` or `unknown_block` markers were present, no child-page links, no database/`collection://` references, and no file blocks were found in any of the three pages, so there are no sub-pages or attachments to export separately.
- Export format: page body as returned by `notion-fetch` (Notion-flavoured Markdown) with the fetch wrapper removed and a provenance header added (source ID, URL, last-edited, retrieval time). No other editing of page content.

## Pages exported

| # | File | Notion title | Page ID | Page last edited (Notion) | Export retrieved (UTC) | Body chars | File bytes | SHA-256 |
|---|---|---|---|---|---|---:|---:|---|
| 1 | `01-chilly-progress-and-pending.md` | Chilly test.blackbyte.net — progress & pending | `439f20eb74b08101b6b3ee5941688fc3` | 2026-12-18T06:29:43.997Z | 2026-12-18T07:32:54.051Z | 35,144 | 35,807 | `fed4ba74928724c6c575d302c0763bf7b591ee09c171adaf9a41c30ce0fc4824` |
| 2 | `02-chilly-devsecops-handover.md` | Chilly DevSecOps Handover — chilly-red-test | `439f20eb74b0816e850cd3ffef8f3706` | 2026-12-17T13:19:57.489Z | 2026-12-18T07:32:55.707Z | 3,446 | 4,030 | `eafb02b949fab23da17a70b2e21483fc7c387c18b721065f18211d2dee2e7053` |
| 3 | `03-chilly-permanent-agent-registry.md` | Chilly Permanent Agent Registry — chilly-red-test | `439f20eb74b081a0949cf6e248c2aa4c` | 2026-12-17T13:41:08.596Z | 2026-12-18T07:32:57.450Z | 6,783 | 7,397 | `fbe79dbf2d1c098c3980817d24555d597dcf00d98f752e314671d2564cf0d4b2` |

Source URLs: `https://app.notion.com/p/<page-id>` for each ID above.

Content outline:

1. Progress & pending — the live tracker page: repeated tracker-enforcement and assembly-line sections through 2026-12-18 morning (Asia/Dubai), on top of the original "Chilly Software Factory — progress & pending" body. This is the only page still being updated.
2. DevSecOps Handover — purpose, specs summary, stories/acceptance themes, runbook summary, evidence, sync-status checklist. Static since 2026-12-17.
3. Permanent Agent Registry — binding rules, registry table, handoff protocol, and dated agent-count/access updates from 2026-12-17. Static since 2026-12-17; note it predates later registry changes recorded in Git (SPEC-022 reconsolidation onwards), so Git remains the newer source for agent counts.

## Secret / PII scan

Each exported body was scanned before writing for: email addresses, bearer/GitHub/OpenAI/Slack/AWS token patterns, `password|secret|api_key|token` assignments, long hex strings (32+), phone-number patterns, and 15–20 digit ICCID/IMSI-like numbers. Zero hits in all three pages; nothing was redacted because nothing matched. The owner's first name appears in the page text as written in Notion; no email address, credential, or customer data is present.

## Gaps and limits

- Only three Chilly Software Factory pages exist in Notion per the searches above. There is no separate specs, decisions, runbooks, or digest page in Notion, despite the skill describing Notion as a mirror for specs/stories/decisions/runbooks — those mirrors were apparently never created as separate pages, or live only inside the progress page. Migration should treat Git `specs/`+`docs/` as the complete record and these three pages as the full Notion footprint.
- Search is relevance-based through the Notion MCP search tool; a page with no Chilly/factory/DevSecOps/registry wording in title or body would not surface. The twelve varied queries make a missed factory page unlikely but not impossible. A full workspace page listing was not attempted because the task scope is the factory pages.
- Comments/discussions were not exported (`include_discussions` was not set; the task asked for pages). If discussion history matters for migration, fetch again with discussions and `notion-get-comments`.
- Page properties beyond title: none were returned (plain pages, no database properties, no icon/cover). Ancestor path was empty for all three (top-level pages).
- The progress page is actively rewritten by the tracker cycle, so this export is a snapshot as of 2026-12-18T06:29:43.997Z page edit time; re-export at cutover if a final copy is needed.
- Notion-flavoured Markdown artefacts (escaped characters, auto-linked bare domains) were preserved as returned rather than cleaned, to keep the export faithful for diffing against Git.
