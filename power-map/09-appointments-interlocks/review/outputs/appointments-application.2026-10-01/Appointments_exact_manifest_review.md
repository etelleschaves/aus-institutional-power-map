# Appointments application — exact manifest review

Date: 1 October 2026

Designated reviewer: P. Prepared by the assistant as implementation/review material; no completed review or independent human signoff is asserted.

Status: `review_ready`. The endpoint exception is approved; this successor manifest is not approved or applied.

Manifest ID: `man-7ce393b064855ad498c2c8eee619bbf7`.  
Manifest SHA-256: `86679ac59179f0b71b7716e90114b250be4dad9071412785be332ce19cc7527e`.

## What approval would cover

33 people, five distinct bodies, 36 appointment events and 36 MEMBER_OF relationships. Resolve 113 source/review items, including three matches to people created in this same transaction. Preserve all 18 held source/review items and both vacancies.

Canonical rows, exact source/evidence links, 41 identity decisions, queue resolutions and a durable database receipt would commit together. The currently missing receipt table would be installed by the locked 0007 migration inside that transaction. This packet applies neither migration nor data.

Database creation/update timestamps would use the actual application time. Appointment dates, original source payloads, confidence and evidence-source review status remain as specified. No identifiers or broader influence assertions are invented.

## Planned insert counts

| Table | New rows |
| --- | ---: |
| entities | 38 |
| entity_aliases | 0 |
| events | 36 |
| event_participants | 72 |
| relationships | 36 |
| relationship_events | 36 |
| record_evidence | 298 |
| identity_resolutions | 41 |

Plus one database receipt, and the receipt-schema migration if absent. Exactly 113 source rows and 113 review items are updated; original ingest-run machine counts remain unchanged.

## Exact identity mappings

| Name | Type | Target ID | Source proposals |
| --- | --- | --- | ---: |
| ACCC Commission (decision-making body) | arrangement | `ent-a18cc45239c55f06863bd18f441af86c` | 1 |
| APRA Executive Board | arrangement | `ent-c8c185f2313b5cc5b6af6c3d5c7d3be1` | 1 |
| Board of Taxation | arrangement | `ent-bbde1b0f027859059ccfb0067ad89da0` | 1 |
| RBA Monetary Policy Board | arrangement | `ent-632ecda81da25a949c1833ef0722497f` | 1 |
| RBA Payments System Board | arrangement | `ent-59bcf1f3a5ff59d3a3bcfa514f95907d` | 1 |
| Adam Suckling | person | `ent-19035efaabf652ac8a6cd61bdfa2eaee` | 1 |
| Andrea Laing | person | `ent-f29f9f2e88aa5cb7bf9f338034ade201` | 2 |
| Andrew Mills | person | `ent-c97d11a6c9215d92a472dba4df2e4ff6` | 1 |
| Anna Brakey | person | `ent-b8345badd23256fd92424a907563ed7f` | 1 |
| Bruce Preston | person | `ent-29808de3ba285989be3534d1ee441583` | 1 |
| Carolyn Hewson | person | `ent-0a57a87cc5f65caba0e78e7fcb2f56aa` | 1 |
| Catriona Lowe | person | `ent-249fc2cba0455d30835985b50fdeefa2` | 1 |
| Clare Savage | person | `ent-b42588c51bc45f80913ac35d5ad2e3aa` | 1 |
| David Bradbury | person | `ent-453b98a3a20a5673acb9a4e7a0c8fec1` | 1 |
| Deborah Ralston | person | `ent-942d44f1f0ae5549aebe4a695964e61d` | 1 |
| Gina Cass-Gottlieb | person | `ent-55fd6440755459e3b9eaf68165680ff8` | 2 |
| Iain Ross | person | `ent-3352dfee3a595b1f84a5e8d75a36207e` | 1 |
| Ian Kellock | person | `ent-904d949c82c5528d9dc0c922e5da6436` | 1 |
| Ian Oppermann | person | `ent-7b163b4177e25b30af6ce4a26fcfbe62` | 1 |
| Jarrod Ball | person | `ent-357933b5f8975fcc869f21b803dd0941` | 1 |
| John Lonsdale | person | `ent-46605cb82ee25bb986b0e0ca1ab8eb41` | 2 |
| Judy O'Connell | person | `ent-f2af6d226e6c54ca81eae954b6915edd` | 1 |
| Justin Oliver | person | `ent-253a7bc9a8225455b5f559a313fd9fa6` | 1 |
| Luke Woodward | person | `ent-4096a42d69dd52e0adcb34be4667b943` | 1 |
| Marnie Baker | person | `ent-83666a327a6d539f9a88297bd16bb7b0` | 1 |
| Melinda Cilento | person | `ent-3b01ef57748f53baa062ed4d7a60c105` | 1 |
| Michele Bullock | person | `ent-5742877b45a35b4b92f21a952c9f3374` | 1 |
| Michelle Deaker | person | `ent-733c2d43942451e8963b45b83547ab13` | 1 |
| Mick Keogh | person | `ent-5d972958beed531f94ce9272c3e4d8ea` | 1 |
| Nerida O'Loughlin | person | `ent-b2c0dbb996f854faace458bc5c36a5d6` | 1 |
| Philip Williams | person | `ent-93f9bb7a7a2259e3acddf680e2ae701e` | 1 |
| Renée Fry-McKibbin | person | `ent-f3f4fd77eaec5bcaac4e0260ab4d2f16` | 1 |
| Rob Heferen | person | `ent-f1b703773ca85656b285ca0c81476669` | 1 |
| Ross Buckley | person | `ent-436a59759d555612a5e4dc756df28965` | 1 |
| Scott Farrell | person | `ent-f8acf4bb963d537b8c0211afebf21430` | 1 |
| Stephen Ridgeway | person | `ent-f011257457905414a9e82a0711b352f5` | 1 |
| Suzanne Smith | person | `ent-3b7543741efc5318a63a9b0e7b0e3bb6` | 1 |
| Therese McCarthy Hockey | person | `ent-85c8bff4b12e57b0904cfcefcdedbd3f` | 1 |

## Exact appointment and membership mappings

| Person | Body | Role | Start | End | Event ID | Membership ID | Source row ID |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Adam Suckling | ACCC Commission (decision-making body) | Associate member | 2024-06-04 | 2028-07-24 | evt-d93dbb4b74de57f6944ee938b03ae761 | rel-65ba39f4d6075c0893cea0ac1d289b1d | arow-a6a7bd90543253bc88f55a80fda4cf8f |
| Andrea Laing | Board of Taxation | Acting Chair | 2026-09-01 | 2026-11-30 | evt-e839ca63fdc15bcba042295d0bf478f8 | rel-b11046f6e55c569da7bff9b6a90df704 | arow-06228f79b3535f9f864007e0a5daf5a3 |
| Andrea Laing | Board of Taxation | Member | 2025-01-21 | 2027-10-20 | evt-b2c9d1514f8a50d896a51baa7e967f7a | rel-0733495cd55657be8d7dc30c17a95760 | arow-b48dee6953815f68800c717aa1d086a4 |
| Andrew Mills | Board of Taxation | Member | 2023-12-08 | 2026-12-07 | evt-a3127804020054dc92ee172adbcb5208 | rel-0982bcbd21115fb1aca04718a325d1ad | arow-a4310378bc785b7e88bc77532f3308be |
| Anna Brakey | ACCC Commission (decision-making body) | Commissioner | 2025-12-10 | 2030-12-09 | evt-f08154f674b457cb9e577f4b87092504 | rel-592305696dfd52e79f8dc723a12c605a | arow-45bd4e5ad77e583bb7bbdc754c188303 |
| Bruce Preston | RBA Monetary Policy Board | Non-executive member | 2026-03-01 | 2031-02-28 | evt-ce7f410107c95e8eb2610c0869824b09 | rel-b757cb58cfbe5ae6a1e954bc8b9e4ff2 | arow-911e28d4a6055abbadec1fc456d11dd0 |
| Carolyn Hewson | RBA Monetary Policy Board | Non-executive member | 2025-03-01 | 2027-02-28 | evt-39470a2fcc5851e8b2a6584876ad737c | rel-711f904a5ca159c6b22ff0ff84ca60fe | arow-f3303b5910625ab8bb78f42e4eb12041 |
| Catriona Lowe | ACCC Commission (decision-making body) | Deputy Chair | 2023-01-27 | 2028-01-26 | evt-011228cecc6b5dc19907754ff760dcc7 | rel-7e367d11628b5d34920934c742ab9a15 | arow-94b96102932d5e77bf133ffb0c2c39f8 |
| Clare Savage | ACCC Commission (decision-making body) | Associate member | 2024-10-14 | 2027-10-13 | evt-ec38f50ab8455143ac9695b135c54222 | rel-16ff8214bfb15e62b5c01c53caddf608 | arow-aed14dadbfff57ff9b169821139bf7a6 |
| David Bradbury | APRA Executive Board | Deputy Chair | 2026-09-01 | 2031-08-31 | evt-be3d91bddbd953eca83d340fa89c75b4 | rel-c88b3b34b7f35039b754d90c74822c50 | arow-9b4f75d5dede549da9b81fe9526f79b4 |
| Deborah Ralston | RBA Payments System Board | Non-executive member | 2021-12-15 | 2026-12-14 | evt-3d5966b2426958559fa4c4c1860baf93 | rel-5eebe179c3105f3b830a8583750cac1f | arow-c81b01e8a52b5dc789160a151185ed09 |
| Gina Cass-Gottlieb | ACCC Commission (decision-making body) | Chair | 2022-03-21 | 2027-03-20 | evt-a7f697f914545aa08e9f526f6d8293cd | rel-2f45485d6a925aba91b506eaf18f8048 | arow-3b4217ab8e495d4baf7897d7337ade2a |
| Gina Cass-Gottlieb | RBA Payments System Board | Non-executive member | 2023-08-01 | 2028-07-31 | evt-b88a1c97cd7b5fcd8d9f9c72f3df5ad7 | rel-16aa693736075135a74a6b7351c5f60b | arow-6e2215893f6750edb4d47f16daff5187 |
| Iain Ross | RBA Monetary Policy Board | Non-executive member | 2025-03-01 | 2028-08-31 | evt-aabd12b872d753f7bdd69ac11e1e6bd8 | rel-641e3d6d2afa5b0190774e008be9cd02 | arow-247ea42fe1275cc4878643047d7aa019 |
| Ian Kellock | Board of Taxation | Member | 2024-08-12 | 2027-08-11 | evt-099be1cf35245b73983654cbb3e354fe | rel-2dc427041e815209bb176efcda8c02d7 | arow-ec14ea48be3853c2bdf7dd47a1b93778 |
| Ian Oppermann | ACCC Commission (decision-making body) | Commissioner | 2025-12-10 | 2030-12-09 | evt-32f479ebd8595b548fee241e1993fd21 | rel-a5d4a2c93f385f1aa22cfc779cbc8830 | arow-f8db2561003450a68f3307adf5822330 |
| Jarrod Ball | ACCC Commission (decision-making body) | Associate member | 2023-05-22 | 2028-05-21 | evt-f850a3879f6953d5bbd1286da253685f | rel-fb94128565565ababbb1082bb80b616b | arow-5a9641d6b1995b21a707f9de8f57ab47 |
| John Lonsdale | RBA Payments System Board | APRA representative / non-executive member | 2022-11-01 | 2027-10-30 | evt-d4410cbbe48a50dbb251ab6ee584b9d3 | rel-7c96c86596ea570ba0c3143f90f5778d | arow-3214b627cfb75a7fa5d0a7dba3ece132 |
| John Lonsdale | APRA Executive Board | Chair | 2022-10-31 | 2027-10-30 | evt-5abf969a887a5461b0a5b61ee25bf796 | rel-3fd7bba09c055b9b8ed17a16241ff838 | arow-a51bb646d2e851d7b472abf087108a1e |
| Judy O'Connell | Board of Taxation | Member | 2023-12-08 | 2026-12-07 | evt-85bee4cfe0b954b1a3eaa451a7a3cca6 | rel-cd83cebde53c572ca73f8a38e1e89f06 | arow-855de930f1d45a7db1a9998c315d7593 |
| Justin Oliver | ACCC Commission (decision-making body) | Associate member | 2025-02-03 | 2030-02-02 | evt-069c7f2b4dbb52b19e91b96c1bfbb542 | rel-0c4c3828224d56498cee1c9b239bf42c | arow-f558617384595406a8c9f76c3ffcada4 |
| Luke Woodward | ACCC Commission (decision-making body) | Commissioner | 2025-10-10 | 2030-10-09 | evt-a855193f000a5633b299c5ab965c1ebb | rel-ee42bba2f39a59979791c4349eff43fd | arow-7f6efe1970c652259d101c1ae76db688 |
| Marnie Baker | RBA Monetary Policy Board | Non-executive member | 2025-03-01 | 2030-02-28 | evt-09382bebfd75575388c04e00001e8dda | rel-ffe4a54b82e457cfbb2e70e4256ff7cf | arow-ff780ea2845857d7bcf8654dd3b9be0a |
| Melinda Cilento | RBA Monetary Policy Board | Non-executive member | 2026-09-01 | 2031-08-31 | evt-43772546aa9054679df0404e7b188ede | rel-b74a9d9143ad5a4999ce18fff4320751 | arow-c31560d2e0435740a4878b3b1b5e2cc2 |
| Michele Bullock | RBA Payments System Board | Chair | 2023-09-18 | 2030-09-17 | evt-5db61ad1b07d5632ba869e9bc34e12fc | rel-79ca2166b7635e10a3f8ceeab26992cb | arow-4474a8ae49b75528ac4e6dce16fb54cc |
| Michelle Deaker | RBA Payments System Board | Non-executive member | 2023-08-01 | 2028-07-31 | evt-e78ab91e54b852fa866b46cc98d766ee | rel-e99827847fd15c94b80c5b5b9abbe91a | arow-117dfd96a18d5cc29d1d44bea90e6648 |
| Mick Keogh | ACCC Commission (decision-making body) | Deputy Chair | 2023-05-30 | 2028-05-29 | evt-4112e325e9ec503e880131253f39a8d7 | rel-a52990a5b59e5399a643067721db013d | arow-983d8b3e59785ef39541297eff613157 |
| Nerida O'Loughlin | ACCC Commission (decision-making body) | Associate member | 2024-10-24 | 2027-10-13 | evt-b34f141908be54718ebd37316b734bd0 | rel-d3d5d00c9b575f1f8786a2969a5aa8b4 | arow-aa2eda507e955ca9adabf12c1f6c2db3 |
| Philip Williams | ACCC Commission (decision-making body) | Commissioner | 2024-06-27 | 2029-06-26 | evt-5d68ceeff9ae54438fff4a864d42bda2 | rel-80aacea421f45b6b81e7521ed349bb44 | arow-a99ef4bdad4a57b4bd57adfabd88c83f |
| Renée Fry-McKibbin | RBA Monetary Policy Board | Non-executive member | 2025-03-01 | 2030-02-28 | evt-a92ff3b6a250595887eab1b044db7ec8 | rel-6fef15d236d3586e849904ec42a5d05b | arow-ea3721e506935b2a9ef1ee6f742bffba |
| Rob Heferen | Board of Taxation | Ex officio member — Commissioner of Taxation | 2024-03-01 | 2031-02-28 | evt-7d8ffc2118445d71bff1a0b4fcad660c | rel-81c217843bf05a4e8fc822ca4e73e725 | arow-2df766e989025145960e7126f57f0cca |
| Ross Buckley | RBA Payments System Board | Non-executive member | 2023-08-01 | 2028-07-31 | evt-5f30274ced9a51faa2d6295fbd1c806a | rel-1b532d600e21512e8679078ba1847c06 | arow-c5d96ff4c46e57a3a8a66400b66f0b7a |
| Scott Farrell | RBA Payments System Board | Non-executive member | 2022-03-23 | 2027-03-22 | evt-c242dd916d1256ae8000200bd528ea90 | rel-5a86d494b6105ed6ac1ae0be728b2a25 | arow-7a4b982d9ab057c6ba61a9d4d8534df1 |
| Stephen Ridgeway | ACCC Commission (decision-making body) | Associate member | 2024-06-27 | 2027-06-26 | evt-63fecf6e14bb54ffa6de5727e4cc8b59 | rel-f33c4c81aafc58e8b6d110970be28b81 | arow-cfcaf8b789e056dd9b2c145069e938ec |
| Suzanne Smith | APRA Executive Board | Member | 2022-10-31 | 2027-10-30 | evt-1af93c37c31852b898e2f1af77c783b6 | rel-7bf1c6f626405631a6608259c28996db | arow-a10b9e90e177507dac63d7e3b0953633 |
| Therese McCarthy Hockey | APRA Executive Board | Deputy Chair | 2026-07-09 | 2031-07-08 | evt-78368de6c64b5e209df553245626cd41 | rel-e0e67e5bc1ea5fd087c9d4d28d43e2ab | arow-bbdd1bf040735352a63c54e05ea9ad11 |

## Held rows — no canonical writes

| Person | Source row | Release condition |
| --- | --- | --- |
| Kate Symons | arow-30d0e2337d2d5c15b7ab49e85289a9b8 | Obtain the ACCC associate-member appointment instrument or official correction establishing the exact last day. |
| Lynne Gallagher | arow-5d3f0663467a5c57a0c04e0536e932ca | Obtain the ACCC associate-member appointment instrument or authoritative correction reconciling both expiry dates. |
| Jenny Wilkinson | arow-4f4cc98414175b869a289d90925fd7c7 | Keep the interval on hold until an authoritative record establishes the term, or a separately approved unknown-end representation is implemented. Do not interpret 2099 as lifetime tenure or silently replace it with an open-ended claim. |
| Meredith Leigh | arow-1d70c86a25bd5415be2557fe239a2cb1 | Keep the interval on hold until an authoritative record establishes the term, or a separately approved unknown-end representation is implemented. Do not interpret 2099 as lifetime tenure or silently replace it with an open-ended claim. |
| Jenny Wilkinson | arow-7b1c08cf3fff51eb9ffc2ad4a478d427 | Keep the interval on hold until an authoritative record establishes the term, or a separately approved unknown-end representation is implemented. Do not interpret 2099 as lifetime tenure or silently replace it with an open-ended claim. |
| Brad Jones | arow-c982da423c175c9fb4adf5a0d1cf3e99 | Keep the interval on hold until an authoritative record establishes the term, or a separately approved unknown-end representation is implemented. Do not interpret 2099 as lifetime tenure or silently replace it with an open-ended claim. |

## Evidence and approval boundary

The [row-by-row research report](../appointments-research.2026-10-01/Appointments_researched_decisions.md) explains the evidence and date decisions. The [machine-readable successor](appointments-application-manifest.review-ready.json) binds every original row, ingest/source/queue ID, candidate hash, exact anchor and rationale through its frozen draft.

P is a codename, not permission to manufacture a human signature. If the user delegates P's review to the assistant, record it as agent-assisted review for P. Actual user authorization must be recorded separately.

Next: explicit named approval of this exact review-ready manifest. Then generate the immutable approved successor and request its separate exact-hash APPLY confirmation. Any drift requires fresh preparation and approval. MCP, HTTP and site deployment remain paused.
