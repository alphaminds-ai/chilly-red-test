# Notion final export manifest — 2026-12-18

Sohail approved 2026-12-18 19:01 Asia/Dubai: final export, then disconnects.
This export was read-only (`notion-fetch` with discussions, `notion-get-comments`
with resolved discussions and cursor paging, via `/opt/hatch/bin/notion-cli`).
Nothing was written to or deleted in Notion, and no connector was disconnected
by this task. Live chilly.red remains parked and provisioning dry-run remains ON.
Gemini was not used.

This directory supplements, and does not overwrite, the original evidence in
`docs/migration/2026-12-18/notion/` (local source:
`~/workspace/chilly-factory/migration-2026-12-18/notion-export/`).

## Discussion comments: 55 total

| Page | Page ID | Discussions | Comments exported | Calls |
|---|---|---:|---:|---|
| 1. Chilly test.blackbyte.net — progress & pending | `439f20eb74b08101b6b3ee5941688fc3` | 1 unresolved (`discussion://439f20eb-74b0-8101-b6b3-ee5941688fc3/439f20eb-74b0-8101-b6b3-ee5941688fc3/439f20eb-74b0-81d5-9a40-001c3d5af103`) | 53 (40 + 13 via next-cursor) | 2 |
| 2. Chilly DevSecOps Handover — chilly-red-test | `439f20eb74b0816e850cd3ffef8f3706` | 0 | 0 | 1 |
| 3. Chilly Permanent Agent Registry — chilly-red-test | `439f20eb74b081a0949cf6e248c2aa4c` | 1 unresolved (`discussion://439f20eb-74b0-81a0-949c-f6e248c2aa4c/439f20eb-74b0-81a0-949c-f6e248c2aa4c/439f20eb-74b0-8166-996f-001c56bcde00`) | 2 | 1 |

- Total: **55 comments**, 55 unique comment IDs, 2 discussions, 1 distinct
  author user ID, 0 missing timestamps, 0 empty bodies.
- `comments.json` and `comments.md` carry, per comment: page, discussion ID,
  resolved/type/context, comment ID and URL, author user ID, by-you flag,
  timestamp, and verbatim body.
- The author email embedded in Notion's `user-url` was redacted (PII); the
  author user ID is preserved. No other content was edited.
- Suggested-edit discovery returned `upgrade_required` on all three pages, so
  pending suggested edits, if any, are not in this export (unknown, not zero).

## Page 1 re-export and delta

- Page 1 last edited (Notion): 2026-12-18T07:33:45.953Z (after the original
  export snapshot edit time 2026-12-18T06:29:43.997Z). Re-export retrieved
  2026-12-18T15:03:37.940Z UTC into `01-chilly-progress-and-pending-final.md`.
- Body delta versus the original 35,807-byte file
  (`01-chilly-progress-and-pending.md`, SHA-256
  `fed4ba74928724c6c575d302c0763bf7b591ee09c171adaf9a41c30ce0fc4824`):
  body 35,144 → 36,445 chars, body 35,232 → 36,533 bytes (**+1,301 bytes**),
  **+9 lines added, 0 lines removed**. The new file is 37,270 bytes
  (+1,463 bytes versus the original file; the difference beyond the body delta
  is the longer provenance header).

## Pages 2 and 3 unchanged check

- Page 2: last edited 2026-12-17T13:19:57.489Z, body 3,446 chars / 3,458 bytes,
  byte-identical to the original export body (delta 0, +0/−0 lines).
- Page 3: last edited 2026-12-17T13:41:08.596Z, body 6,783 chars / 6,819 bytes,
  byte-identical to the original export body (delta 0, +0/−0 lines).
- Neither page was re-exported into this directory; the original files in
  `docs/migration/2026-12-18/notion/` remain the copies of record.

## Attachments / inline databases

Verified on all three pages in this fetch: 0 `notion-file-block://`
references, 0 `collection://` inline-database references, 0 file/image/video/
pdf/audio/embed tags, 0 truncated markers, 0 unknown-block markers.
Nothing attachment-like exists to export.

## Secret / PII scan (counts only)

Scanned all files in this directory for email addresses, bearer tokens,
GitHub/OpenAI/Slack/AWS token patterns, private keys, JWTs,
password/secret/api-key/token assignments, URLs with embedded passwords,
phone-like numbers, and 15–20 digit ICCID/IMSI-like runs: **0 hits** for every
pattern. Long-hex (32+) hits are Notion page/comment/discussion IDs (32 chars)
and three 40-char git commit hashes quoted in comment bodies; no real secret
was found, so export proceeded. Author emails were redacted before writing
(see above), which is why the email count is zero.

## Files

| File | Bytes | SHA-256 |
|---|---:|---|
| `01-chilly-progress-and-pending-final.md` | 37,270 | `5ca958075c0e46125552e9286649a1c01d939e351190dda10a79c08eb284a883` |
| `comments.json` | 79,713 | `a1ba2d691e29b99322a8e141e75fb734600edf28e5445c07e17c43cd5fce7913` |
| `comments.md` | 61,868 | `f710cfdf404db67714ff3cc848d92def7c8847aea54f3a9b98ee34290b65881d` |
| `MANIFEST.md` | (this file; see checksums.sha256) | (see checksums.sha256) |
| `checksums.sha256` | — | covers the four files above |

## Limits

- Version history was not exported (bulk exportability unknown, as recorded in
  the retirement evidence). Reactions, if any beyond what `notion-get-comments`
  returns inline, were not separately captured; no reactions-truncated flag
  was returned.
- A fourth factory page with no Chilly wording cannot be disproven by search;
  this export covers the three known pages only.
