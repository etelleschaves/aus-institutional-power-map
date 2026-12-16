# Local projection and read-model refresh

Date: 1 October 2026  
Status: Refreshed and verified locally; no canonical writes or deployment.

The confirmed appointments are now available in the [Obsidian navigation](../../07-obsidian/README.md). One repeatable-read, read-only PostgreSQL snapshot supplies all refreshed files. Earlier frozen snapshots and contract examples were retained.

Snapshot SHA-256: `764d22214b8070590e8d63b99f307c1385a3979433afc6885b0b2d385e273483`.

## Current artifacts

- [Canonical snapshot](canonical-snapshot.json)
- [Ingest audit and unresolved queue](ingest-audit.json)
- [Reform-position read model, contract 0.2.0](reform-position-explorer.json)
- [Historical-product-outcome read model, contract 0.1.0](historical-product-outcomes.json)
- [Procurement-landscape read model, contract 0.1.0](procurement-landscape.json)
- [Initial content/coverage verification](refresh-verification.json)
- [Final verification after evidence-link correction](refresh-verification.final.json)
- [189-test regression result](test-verification.json)
- [Refresh artifact lock](local-refresh-lock.json)

All three existing read models validate against their JSON Schemas. Their domain content is unchanged apart from refreshed snapshot/generation metadata: reform positions remain 14 actors, 51 claims, four components and 57 evidence anchors; historical outcomes remain 80 products with 67 passes and 13 failures; procurement remains 1,023 contract notices and 1,019 relationships. The institutional domain registry and hosted applications were not changed.

Appointments are represented in the canonical snapshot and stable-ID Obsidian notes. This refresh does not introduce a dedicated appointments application contract, route or inference engine.

## Obsidian result

| Note type | Count |
| --- | ---: |
| Entities | 535 |
| Events | 1,162 |
| Relationships | 1,160 |
| Reform components | 4 |
| Claims | 51 |
| Evidence sources | 271 |
| Indexes and existing application views | 10 |
| Total generated Markdown notes | 3,193 |

The refresh added 134 notes: 110 canonical appointment-related record notes and 24 evidence-source notes. No generated files were removed. Existing generated files matched their prior snapshot before refresh; protected researcher notes remained byte-identical.

All 110 new canonical target notes and their 298 evidence links were checked. The appointment event attributes and membership qualifiers preserve roles, source cells, original intervals, reviewed intervals and `reviewed_register_declaration_not_guaranteed_tenure`. The Fry-McKibbin event displays the reviewed 2030 end alongside the original 2028 end in its provenance. No held-only person, held appointment or held membership is presented as canonical. All 18 held review items remain in the ingest audit; source notes may still contain evidence about held rows.

Generation is deterministic. All internal canonical-note links resolve; intentionally uncreated researcher companion-note links are excluded from that check. Both vacancies remain in the immutable application/review ledger, not as fabricated canonical entities.

## Presentation defect found and corrected

The initial spot check found that PDF deep links used the first page number in a locator, confusing printed page numbers with PDF viewer pages. The shared presentation helper now prefers explicit PDF pagination: the ACCC `printed p.158 / PDF p.165` locator opens PDF page 165. Printed-only locators keep the original document URL and visible locator instead of guessing an offset.

The fix affects local note rendering and the shared query link formatter. It changes no canonical source locator, appointment decision or application-receipt payload. Five focused regression tests cover explicit pagination, printed-only locators, ordinary page links, HTML/unlocated links and invalid page zero. All **189 tests pass**, including isolated PostgreSQL tests; 12 focused rendering/read-model/link tests also pass.

The initial verification record is retained. The final verification and final generated-file hashes supersede its pre-fix rendering hashes. All three saved read models were revalidated after the link fix and remain byte-equivalent in parsed content to the generated models.

## Integrity and operational boundary

All 21 tracked canonical/ingestion table fingerprints, the receipt table, migration history and export-run registry are unchanged. The applied manifest's receipt verifies before and after. This refresh did not register an export run in the database because the connection was explicitly read-only; the local snapshot hash and artifact lock provide its provenance instead.

The refresh does not authenticate, register, launch or deploy an MCP or HTTP service. The hosted site remains on its prior frozen release. Existing framework tests may exercise isolated MCP protocol handling; that is not deployment.

Regenerate the notes using the command in the [Obsidian README](../../07-obsidian/README.md). To repeat the bounded same-snapshot verification, run `power-map/system/.venv/bin/python power-map/06-phase3/local-refresh.2026-10-01/refresh_local.py --verify-current` from the vault root. It fails on unexpected canonical or generated-file drift rather than silently updating this frozen snapshot.

Recommended next task: a dedicated local appointments browsing view with explicit role/time filters and separate hold visibility, if desired. Such a view should not infer influence from co-membership and requires its own application contract; it was not added by this refresh.
