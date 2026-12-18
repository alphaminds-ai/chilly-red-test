# Linear comments final export — 2026-12-18

Approved by Sohail 2026-12-18 19:01 Asia/Dubai (final export, then disconnects).
Exported read-only via `/opt/hatch/bin/linear call-tool list_comments`
(`orderBy: createdAt`, `limit: 50`, cursor pagination followed while `hasNextPage`),
one call per issue ALP-1..ALP-106, 2026-12-18T15:02:45Z–15:06Z approx. No Linear writes.
Comments are stored in the order returned by Linear (newest first).

## Reconciliation

- Issues exported: 106 (ALP-1..ALP-106), one JSON file per issue.
- Comments exported: **472**.
- Morning export (`linear-export-2026-12-18.json`, exported 2026-12-18T07:33:56Z) total: **412**.
- Delta: **+60**, fully explained by comments created after the morning snapshot:
  59 created after 2026-12-18T07:33:56Z, plus 1 on ALP-92 created 2026-12-18T07:33:27Z
  (during the morning export window, after that issue's snapshot). Every issue's
  pre-snapshot count matches its morning `comments_count` except ALP-92 (+1, above).
- Latest comment created: 2026-12-18T12:49:09Z. Earliest: 2026-12-17T14:05:03Z.
- 30 issues have 0 comments (re-verified live), 76 have at least 1.
- All 472 comment IDs unique. Author on all 472: the workspace owner account.
- Attachments: 0 across all 472 comments (nothing to download).
- Threaded replies (`parentId` non-null): 0. Inline comments (`quotedText` non-null): 0.
  Resolved (`resolvedAt` non-null): 0. `onBehalfOf` non-null: 0.
  Fields preserved per comment: id, body, attachments, createdAt, updatedAt,
  parentId, resolvedAt, quotedText, author, onBehalfOf.

## Secret / PII scan (before commit, counts only)

- GitHub tokens/PATs, AWS keys, private-key blocks, bearer tokens, API-key/password
  assignments, JWTs, Slack tokens, sk- keys, Linear API keys, signed-URL parameters: **0 hits**.
- Email-shaped strings: 4 in 2 files — role addresses on chilly.red (support, privacy)
  plus one URL fragment; no personal email addresses.
- Card-like digit strings: 17 in 9 files, none pass Luhn (not payment cards).
- Phone numbers (international format): 0. ICCID/IMSI-length digit strings: 0.
- Conclusion: no real secret found; safe to commit to the private org repo.

## Files

Total issue-JSON bytes: 662500. SHA-256 per file in `checksums.sha256`.

| Issue | GitHub | Morning count | Exported count | Bytes | SHA-256 |
|---|---:|---:|---:|---:|---|
| ALP-1 | #84 | 0 | 0 | 529 | `8c9a58b4579a5c9f299abf2fa7876fb5dc85263dd6a2e8371f2e1617ddb6f047` |
| ALP-2 | #85 | 0 | 0 | 515 | `69a33cf54d68d0bd54190fa2d930ab49320b01541d80bb78277b63d03338c2f3` |
| ALP-3 | #86 | 0 | 0 | 517 | `41c7fc2d97819a77b7c63653b686c7f4a6c7ba966d93c866fad66f04739ee2a8` |
| ALP-4 | #87 | 0 | 0 | 513 | `7e0bfd6333fd3298b5afe66ca62112beb990f382c6c90d9aedc588525e446078` |
| ALP-5 | #88 | 4 | 4 | 4295 | `fc092612633c3a9426f6bc9d50b885a5f178927a96f98f14b1b337ada18d18e9` |
| ALP-6 | #89 | 4 | 4 | 4180 | `ec0b5e9653f144e028b998d4aeb851eb9e98e3d47446ea3249a89636bb508c77` |
| ALP-7 | #90 | 4 | 4 | 4502 | `d30b7affff6499dfa10d7233f9922b96d088375af0cda194c9fd3ca02d07c7c0` |
| ALP-8 | #91 | 7 | 13 | 17997 | `7495816819e013c1ede6152b8ab59564acd8f360a217d2b540432b5afd238b91` |
| ALP-9 | #92 | 3 | 3 | 3298 | `d7db9f9d706b5cde0e2c76786aab677d9ce7b977736e0b7d92af4908dbf728f5` |
| ALP-10 | #93 | 3 | 3 | 3181 | `6f387d0ea836106c1ab14799c6af33e66ea9c4e320dcb6abb5e30226ee6eeefe` |
| ALP-11 | #94 | 3 | 3 | 3046 | `7d5773439ea00c277522643e159919a7398bc9c58ba9a7d5e86f82cddac9ec42` |
| ALP-12 | #95 | 3 | 3 | 3122 | `8f39526f984d28918b20f329e7e789d722a9191844b8efae7228fcae4ce37140` |
| ALP-13 | #96 | 1 | 1 | 1111 | `1e11e7330b6bc0518e5e53679f549ebbc07a12c7659c001def3239132d8f95c3` |
| ALP-14 | #97 | 2 | 2 | 1964 | `5f50a8656022a4d984f6d37a6dc7cb683da03f25ba09475c95252f9031052603` |
| ALP-15 | #98 | 2 | 2 | 2070 | `4eeeaefd18e61d1e6a3b7480b996dd66a0bdbb941c915f28bcdab1ff6ca2628c` |
| ALP-16 | #99 | 0 | 0 | 630 | `1ba601be057b369e27cb5e5f9ef03f5d24ce23ea8444d1bc227ab64968ceae1d` |
| ALP-17 | #100 | 0 | 0 | 643 | `2863efd86cc44bd071a996aa2393d33911cf0f62b8c2eb7e90d4c101d5995a02` |
| ALP-18 | #101 | 0 | 0 | 603 | `41740bbc3589d06d50b0dc754a53e089b2cb0bfbe6362d424c0d4e4125066800` |
| ALP-19 | #102 | 1 | 2 | 3264 | `4649013dcb08cae862c1050bbafbab12669bc9b079c4fe6469738361422054ba` |
| ALP-20 | #103 | 0 | 0 | 601 | `bbbb99472e4dc7fcd32e0e4cb546ccdf0e705f934fa4cc80cdeefa916642016f` |
| ALP-21 | #104 | 1 | 1 | 1260 | `70209f0cdb9fc5be06170fa5e9e838e06c068abb8c49f796b1b46b7d12c8318d` |
| ALP-22 | #105 | 1 | 1 | 1312 | `ea89b5bb0b03197ec5ad3f53e988b74e9018182f7509d393a7d67ed5a46bd808` |
| ALP-23 | #106 | 0 | 0 | 616 | `befac553b263ae30477f54b3679db3440e6450d85c4bbf75d43d8b85a87b2c63` |
| ALP-24 | #107 | 0 | 0 | 627 | `ec1cd0775dc39935483dc4762cb7364468044a04e02c896b6aba4be9e0467174` |
| ALP-25 | #108 | 0 | 0 | 621 | `fd0ba9dd0c86ee9257c20a4da594ae2fd50407156b6d8bbbaca475c3fbf44187` |
| ALP-26 | #109 | 0 | 0 | 623 | `29a685c4c490e82592175250006bf6394fec1883846d5b2621155f01fe346b2b` |
| ALP-27 | #110 | 2 | 3 | 4429 | `59f1a92332fab2635bcd77fabeb40a753de1f892c79302484327747bdca52e58` |
| ALP-28 | #111 | 7 | 7 | 8129 | `619db41b60eff1408e5ac8eda5032e33b9f1d2c97a97824622ad168bc8d5d1ee` |
| ALP-29 | #112 | 3 | 4 | 6053 | `515815ec5ce4788aecec5137a801964c76d815f04c41c5d558a1fa3a213e64b9` |
| ALP-30 | #113 | 6 | 6 | 13040 | `ea18baecd07d5850b122b4d519b41ffb3f9996d5139eac30c198bd5d4c626c83` |
| ALP-31 | #114 | 2 | 2 | 2140 | `46da1a315212b0107aaaeadd322358397afd799a5b1bd36ddad9cf52cd66e9bc` |
| ALP-32 | #115 | 3 | 3 | 3617 | `00226d01cab097cf6f8d1fba5b77d33c1826d340f4f0df46d539b467e8d0f6be` |
| ALP-33 | #116 | 2 | 2 | 1924 | `bd2b0ddb61baaa5456f903fe1dfde34b676231bd32315d90215ff7838b4d02e0` |
| ALP-34 | #117 | 2 | 2 | 1926 | `c1eea4d5e8bb65e2f78b186f40b855188e682ba3b413ce30396a33fcb7d7a069` |
| ALP-35 | #118 | 1 | 1 | 1245 | `4e0986a4f5a9a4eb9189efa69db2acaee1f7070099dd001c1b837803a2ac153e` |
| ALP-36 | #119 | 1 | 1 | 1206 | `85593bbd445fce3f43831d00aba0cd0377f89478afca27a496f59d1d066abe4b` |
| ALP-37 | #120 | 1 | 1 | 1150 | `9a88d246035321136096d6e2b0b894796c15a775b5514fd91c6ba348c7be0c49` |
| ALP-38 | #121 | 1 | 1 | 1175 | `54e77c11115cf7df4641a0e6d8753c28c1c02f85392c0c3638f22575cf1b9588` |
| ALP-39 | #122 | 1 | 1 | 1122 | `2185c74928c18bdc903ad41a06140e87b42f036edefd62e255089eadb8ae4331` |
| ALP-40 | #123 | 1 | 1 | 1188 | `1e6cc9489fe4f2bc006a055120617db1e17b75755a1ee65f489f1e4e90ef264b` |
| ALP-41 | #124 | 9 | 12 | 14795 | `f9965e87edb2d25c7f4d40fda51993c6b32ab9797a97bf80af65f86b8a2427fb` |
| ALP-42 | #125 | 2 | 3 | 8044 | `07b43e509b2c38212cc82f015035856e70a9e7c7a7a835feee0a4b9a7718e0f1` |
| ALP-43 | #126 | 2 | 2 | 3245 | `8dc6110df9b83f9eac8c99234e0a699cf253704b8fde6b062aec8e98524b8122` |
| ALP-44 | #127 | 1 | 1 | 1448 | `a0212edd96b5e99c1beb6724396054389b95ece4deb3e4c0283c0dc16a240c94` |
| ALP-45 | #128 | 1 | 1 | 2269 | `9f027ed201eb64ff726a49b80a49a7cb6fee78ba57e2d1fb2ae28ba42e8d8682` |
| ALP-46 | #129 | 1 | 1 | 1424 | `f0ecbcf7b0368a027e55623e8d74a031c0f4fd7b338247a4c0aa7491aff3c87e` |
| ALP-47 | #130 | 0 | 0 | 669 | `9c7e5355394fb9f80cbe696609ea6f734a93f0c4cbf943dc1a65ba571fbf2f00` |
| ALP-48 | #131 | 0 | 0 | 660 | `2e339e4b584f00f6d504aed2f66e407bce344b4c995d60576e16bae1baf9308f` |
| ALP-49 | #132 | 0 | 0 | 659 | `84a10fae3920bdf18cca6621ad8c658e28ee3296b51a1b04425ac61e60199d88` |
| ALP-50 | #133 | 8 | 8 | 11068 | `34f04ea7d7617da402d47780671885210ff1bf614af70a84f6a3537c7ea8fe4d` |
| ALP-51 | #134 | 1 | 3 | 5613 | `3c3070c2f1ae85ea0ea50c379d34d6ac847769ea03078bcd636f27761c9fec40` |
| ALP-52 | #135 | 0 | 0 | 645 | `6bd5f8f1867d5f5d31e0150c8d402a8e8aa24afda4e257e34e975f7b17161a3e` |
| ALP-53 | #136 | 5 | 7 | 10011 | `a2e5451afc33a321114d8322ec0274aa41ab23bcb0c8c77217c58f36b48df843` |
| ALP-54 | #137 | 2 | 2 | 2767 | `877a0d68853cd58ec4e99547f463a2964a5c638160a7376012d68a6fda4cccef` |
| ALP-55 | #138 | 0 | 0 | 596 | `aeeadf94c5b37b67f8b8a61d18ebf4eb43a09cb7d78198bcfb82c8c352ec255d` |
| ALP-56 | #139 | 28 | 31 | 51310 | `a7921d2b369d4245e104972b5308571673caa23981dd00536a9706be2855ac08` |
| ALP-57 | #140 | 7 | 7 | 8412 | `9db693187d8ac720a15f94b80eca32d9282cf529cfd8af325f7d9c39e7c3ccb8` |
| ALP-58 | #141 | 15 | 18 | 31160 | `d7433c5f6fb023cb2865d1750bc76cfb7c88f012802e104e256747babf92d012` |
| ALP-59 | #142 | 16 | 16 | 22129 | `1c264e5af5db349f8991807c95ed3695016197e62bade1eeaac7922c4500a537` |
| ALP-60 | #143 | 3 | 4 | 5997 | `d28e47051b4e78eeffa96869a6cb586d276c978cb5be1967d5cae9dd02567ca9` |
| ALP-61 | #144 | 1 | 1 | 1826 | `67f493ffdb5f9fb90fcb7b1db7df3f1b1923714ce89963ce57c2a2fb13ed124b` |
| ALP-62 | #145 | 1 | 2 | 3218 | `b4ff6fb6c7656664ce2862172c346859543b1d897a8be7510a1c6716d9d58cc1` |
| ALP-63 | #146 | 4 | 7 | 11999 | `5f1cdb3fbc01dc2548833378317a1c456f5f6be4929a1d69b03cb6792b838738` |
| ALP-64 | #147 | 0 | 0 | 643 | `3c277a024895e56a7fc6dd2786de4436c0b391d36e9628d491539bf1eb85a649` |
| ALP-65 | #148 | 0 | 0 | 609 | `7ac7de60b5af840ef41e1272d01fd12df5cf6f370f1e7e70c4cfc03abeb548e4` |
| ALP-66 | #149 | 0 | 0 | 634 | `8b82282b448a1ea140105192c397575a57aadb0787e4c1285f6932db7fbff6a6` |
| ALP-67 | #150 | 29 | 29 | 37785 | `a7c1b560bce58121c965c8a2deae1353637db8f11057f27f81cb162036610c85` |
| ALP-68 | #151 | 8 | 8 | 8675 | `309105c1ea7fedbabf769939945eba2446c0c03bfa7034903659a11d7836d1ab` |
| ALP-69 | #152 | 10 | 10 | 11460 | `258912984d5f436610d5c401f262a2b677035f82aa6769b0dc6e76abb10e7a9d` |
| ALP-70 | #153 | 3 | 4 | 5550 | `923d47bd463cdc98647cc308de1281d3c9287da601caffd9a520a9a506a49375` |
| ALP-71 | #154 | 4 | 4 | 4849 | `eba5d99928616058fe05ce7f1402b29921cb669296d2d637aad668b0fb9a0801` |
| ALP-72 | #155 | 5 | 5 | 5084 | `3391e6e3879e2bf00459bdcfc1346c31b8999764934e74c1039583d06b9c1382` |
| ALP-73 | #156 | 3 | 3 | 3570 | `be9f00e181923c7233469e2ea57ef4d3a6066c73dba1107b675e9991bc361280` |
| ALP-74 | #157 | 5 | 5 | 5378 | `d72d5cd05b0dfc251e36cc92138b4aff9358af9f822945c809f678e54faf4c7d` |
| ALP-75 | #158 | 3 | 7 | 9143 | `a7c748f04b358136c27b3f19bfc35f218f2ac5b78bd0006b62e8f6c84e063e30` |
| ALP-76 | #159 | 1 | 1 | 1254 | `45ca8c7eed8bbe6546ae2e43eca671bcc87d58c124ce41636fd7643cd7ef0551` |
| ALP-77 | #160 | 3 | 3 | 4407 | `d26ba45d797849044d77087a5f35de46799fd5678ecb04223ac7a0da8b3ad672` |
| ALP-78 | #161 | 0 | 0 | 552 | `df15a238ae686810f6cae4bcb64b1160a5ee295a3b42097ff39d9b4fcea5fe23` |
| ALP-79 | #162 | 0 | 0 | 569 | `c41bb5f6c446a479d73db8662a86f8090ae75f4d72a3a2d94d1eb60327ffd83a` |
| ALP-80 | #163 | 0 | 0 | 587 | `34d08291dd008d2fc8aefe6899b876fa81581bec20ffa89fc7154a8823fa4040` |
| ALP-81 | #164 | 0 | 0 | 554 | `43f4501953b3fff0341aa413256e7d4fb3490cf3faff454030785c139fd7ce2f` |
| ALP-82 | #165 | 0 | 0 | 550 | `06523332820de9e1898a372934951005f9ee21d59780c0cde41ebfba74f937a7` |
| ALP-83 | #166 | 16 | 16 | 20175 | `702589db6b8724ee13459159309ea295e0e42a6b30a9ba60002397836c9fd524` |
| ALP-84 | #167 | 12 | 12 | 13761 | `c47d607b25aa293f73343d1f8eb54e1e3ee2c00d9574573f7b429582d3a2bab3` |
| ALP-85 | #168 | 23 | 39 | 48237 | `9f14b5b6166f5aad9e1d1756e4179a8d7b096ab9837199eb5ff6312000c25e27` |
| ALP-86 | #169 | 16 | 16 | 25874 | `a9c1015134ab8e013194ece0259cab1519891efcc7624956e4d7d16ed93d4c4d` |
| ALP-87 | #170 | 12 | 12 | 16203 | `d9e0d16697c2702681d09258f80cd16da00c4bc68ce88df089d3133af0878c04` |
| ALP-88 | #171 | 13 | 13 | 17342 | `a6ed574348d14c8839f94b5e74f8e01ef04cc2a46bc56748e7f3e3420143a3b9` |
| ALP-89 | #172 | 2 | 2 | 4658 | `8b753d121b4bb1c34f95c339ee8acd1e123901a57c70566ff06dad825c6e379a` |
| ALP-90 | #173 | 2 | 5 | 7509 | `b6cac0a4f96a8b9da4939c7fbfc8d688776ff2cfef566cc5daf326d84f38bb0e` |
| ALP-91 | #174 | 0 | 0 | 662 | `ddeea39cb4b77891c656a349e0a0ae2aee40c3b6dd714ffd67e27d4a104dacb3` |
| ALP-92 | #175 | 23 | 25 | 29007 | `8454c49645c3b3a3aff07c43b75158fc47e7ac841bd48e3af97cb5dab89cf72e` |
| ALP-93 | #176 | 0 | 0 | 618 | `81e850f6d9761f3a22afe82d16d0b73e97c1504837532dd83f06b461d4c36ac4` |
| ALP-94 | #177 | 0 | 0 | 641 | `907d79200e5f13e89206a95e90e468716c7b171d4708397c10ab455af82f4399` |
| ALP-95 | #178 | 5 | 5 | 5901 | `c296d781144c8972beab19464145e43495144b4abadcdeac24f3dbfbea39eb1f` |
| ALP-96 | #179 | 0 | 0 | 603 | `8b92eae7fa00d932ea6d55d023dc6613875e84447464c763ef59a7e7310f7c3a` |
| ALP-97 | #180 | 5 | 5 | 6615 | `d56507a13f61dd3545d4142ff3b06c3b9dc3c123efaa433d6630975011e755d1` |
| ALP-98 | #181 | 8 | 10 | 14775 | `bc8fe766dbf6ea4633d1c9624f1acded21a8443a15d34dcb30828ee75af07481` |
| ALP-99 | #182 | 3 | 3 | 3734 | `bc67153b8993419c1f81108039fd7a19dd9d86b991f280d6063117c7cf486355` |
| ALP-100 | #183 | 7 | 7 | 9700 | `a7224c25984110f86f2484c90c5e12b0ee17918e1a305f3ac36c23a1745cca7a` |
| ALP-101 | #184 | 1 | 1 | 1649 | `7212e1ad48875bcceab9952dfb8416bbd3b89f26331b252ddddb0b6f86e06680` |
| ALP-102 | #185 | 5 | 5 | 7430 | `130a234a128f645247362071f886aad72ed8c3655d6ac1b2df095346bae2de05` |
| ALP-103 | #186 | 3 | 3 | 4265 | `fdd02d14f7cc09da091a8e210b73f3290c370a4c34d665d407a74e6c6afff272` |
| ALP-104 | #187 | 1 | 1 | 1836 | `4c8dd394c24daee936803cef68aa686f13ce68d790cbad3c169c71f8e25d0d64` |
| ALP-105 | #188 | 2 | 6 | 8947 | `ffa77a38601594e7eeef2a399bc218584d277211bc19d5cbd510bd8e3b059394` |
| ALP-106 | #189 | 0 | 0 | 557 | `4d94d3edf85a0cf7e12b8f36e15d89eeb49eae70c5e7627206949d126e55f9e6` |

| **Total** | | **412** | **472** | **662500** | |
