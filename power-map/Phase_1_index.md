# Phase 1 — canonical store and source pipeline

**Status:** Complete; application and migrations verified on PostgreSQL 18.6 and SQLite  
**Base schema version:** `0.1.0`; product ontology extension `0.2.0`  
**Decision date:** 10 September 2026  
**Parent plan:** [[Australian_institutional_power_map_implementation_plan]]

## Outcome

Phase 1 turns the Phase 0 ontology into an executable, evidence-preserving ingestion path. A clean build now produces a deterministic canonical snapshot and a complete disposition report covering matches, creations, unresolved records and review items.

## Deliverables

### Canonical store

- `system/migrations/postgresql/0001_initial.sql` — production schema contract.
- `system/migrations/postgresql/0002_product_ontology.sql` — product type, `OFFERS` and product-aware predicate constraints.
- `system/migrations/postgresql/0003_policy_evidence.sql` through `0006_claim_corrections.sql` — searchable evidence, claim positions, proposal supersession and non-destructive canonical claim correction.
- `system/migrations/sqlite/0001_initial.sql` — local execution mirror.
- `system/migrations/sqlite/0002_product_ontology.sql` — matching local ontology migration.
- `system/migrations/sqlite/0003_policy_evidence.sql` through `0006_claim_corrections.sql` — matching execution-mirror extensions.
- `system/src/power_map/db.py` — migrations and vocabulary/source-catalog loading.
- [[PostgreSQL_application_repository]] — backend, configuration, transaction and deployment rules.
- `system/src/power_map/fixture_loader.py` — idempotent Phase 0 fixture load.

### Provenance and identity

- [[Source_snapshot_convention]]
- [[Identity_and_review_workflow]]
- `system/src/power_map/ids.py`
- `system/src/power_map/snapshot.py`
- `system/src/power_map/review.py`

### Adapters and pipeline

- `system/src/power_map/adapters/apra_rse.py` — APRA RSE XML and ZIP extracts.
- `system/src/power_map/adapters/treasury_consultation.py` — rendered Treasury consultation pages.
- `system/src/power_map/pipeline.py` — snapshot registration, exact-ID resolution and review proposals.

### Export and verification

- `system/src/power_map/export.py` — deterministic canonical and ingest-audit exports.
- `system/src/power_map/cli.py` — database, ingest, review, export and demonstrator commands.
- `system/tests/` — parser, ID, snapshot, migration and cross-backend end-to-end tests.
- `system/README.md` — local operating instructions.

## Exit evidence

The automated workflow builds twice in separate temporary directories and asserts byte-identical canonical and audit exports. It also verifies:

- migration table parity between PostgreSQL and SQLite;
- successful PostgreSQL 18.6 migration execution, migration-version recording and constraint smoke test;
- a full PostgreSQL ingest, review and export run that is byte-identical to the SQLite clean build;
- idempotent database and Phase 0 fixture initialization;
- valid SQLite foreign keys;
- APRA XML and ZIP parsing plus source-declared record counts;
- Treasury opening/closing dates, option extraction and explicit rejection of an unrendered JavaScript shell;
- exactly one current disposition for every parsed source record;
- an intentionally unmatched APRA record appears in both the unresolved report and open review queue.

The checked-in demonstrator export has canonical SHA-256 `80fb9a664169e0584558a706b1fa155c0471a72d8e16d8bfe8e780e0c3e823ef`. Its APRA fixture contains two records: one was accepted as a reviewed entity creation and one remains visibly unmatched. All three Treasury candidates matched the Phase 0 reform and event records. See `system/data/exports/canonical-snapshot.json` and `system/data/exports/ingest-audit.json`.

## Remaining gates

1. Ontology `0.3.0` is frozen as the implementation baseline under the 17 September 2026 owner-attested coworker approval. The independent-coding response was not filed, so the freeze retains an explicit validation exception and makes no inter-coder-agreement claim.
2. The Phase 2 institutional boundary, reform evidence set, automated corpus QA and all 80 approved 2021 product-level test results are canonical. The explicitly bounded submission-universe caveat remains.
3. Before multi-user deployment, replace local development authentication with least-privilege roles and production credential, network, encryption and backup controls.

These are explicit validation and deployment gates. They do not block beginning the Phase 2 pilot subgraph on the locally verified schema.
