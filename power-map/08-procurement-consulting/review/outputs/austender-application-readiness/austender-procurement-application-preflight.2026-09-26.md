# AusTender canonical application preflight

**Manifest:** `man-5f8dbf3a69ca5efea31c2eb90d54879f`  
**Manifest SHA-256:** `3e3aff7f1933353c6e7cb4bca543986256daa2641286c7a39adf0d720abf7f3f`  
**Status:** `pass`  
**Canonical write performed:** `no`

## Exact write plan

| Table | Before | Add | Expected after |
|---|---:|---:|---:|
| `evidence_sources` | 27 | 220 | 247 |
| `evidence_anchors` | 437 | 1345 | 1782 |
| `entities` | 178 | 319 | 497 |
| `entity_aliases` | 15 | 819 | 834 |
| `external_identifiers` | 251 | 319 | 570 |
| `events` | 103 | 1023 | 1126 |
| `event_participants` | 107 | 2046 | 2153 |
| `event_reforms` | 103 | 0 | 103 |
| `relationships` | 105 | 1019 | 1124 |
| `relationship_events` | 17 | 1023 | 1040 |
| `record_evidence` | 447 | 4414 | 4861 |
| `ingest_runs` | 29 | 1 | 30 |
| `source_records` | 505 | 2377 | 2882 |
| `identity_resolutions` | 229 | 320 | 549 |
| `review_queue` | 451 | 11 | 462 |

## Separate confirmation required

Application is blocked until the project owner explicitly supplies this exact token:

`APPLY man-5f8dbf3a69ca5efea31c2eb90d54879f 3e3aff7f1933353c6e7cb4bca543986256daa2641286c7a39adf0d720abf7f3f`

The application command revalidates every drift lock inside the write transaction. Any failure rolls back the entire transaction. MCP deployment is outside this authorization.
