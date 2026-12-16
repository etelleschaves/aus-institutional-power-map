# PostgreSQL application repository

**Status:** Implemented and verified for the Phase 1/2 local system  
**Application version:** `0.1.0`  
**Verification date:** 12 September 2026  
**Verified server:** PostgreSQL 18.6

## Decision

PostgreSQL is the canonical database runtime. SQLite remains a disposable execution mirror for fast tests and clean-build comparison; it is not an alternative authority.

Application persistence passes through `system/src/power_map/db.py`. The repository boundary provides:

- PostgreSQL and SQLite connection selection;
- parameter-style translation;
- native PostgreSQL JSONB adaptation and SQLite JSON serialization;
- normalized dates, timestamps, booleans and JSON for deterministic exports;
- migration discovery and application;
- one-operation commit-or-rollback transactions;
- vocabulary and source-catalog seeding.

The ingest, fixture, review and export modules use backend-neutral SQL. Conflicting inserts use explicit `ON CONFLICT` actions rather than SQLite-only replacement semantics. Migration `0002_product_ontology` adds the canonical `product` type and product-aware predicates; migrations `0003`–`0005` add policy evidence, claims and proposal supersession; migration `0006_claim_corrections` adds non-destructive verified-claim replacement and an explicit correction ledger.

## Configuration

Select PostgreSQL with either `--database-url` or the `POWER_MAP_DATABASE_URL` environment variable. Prefer the environment variable when a URL contains credentials so secrets do not appear in shell history or process listings. The local setup uses `maw_aus_power_map` for the canonical development dataset and keeps `maw_aus_phase1_verify` separate for tests. The canonical database now contains 37 reviewed APRA RSEs, 35 reviewed RSE licensees, 50 reviewed MySuper products, 37 verified licensee-to-RSE responsibility relationships and 50 verified RSE-to-product offer relationships; it is no longer an empty schema.

An optional PostgreSQL schema can be selected with `--schema` or `POWER_MAP_DATABASE_SCHEMA`. Schema names are validated before being used as identifiers. SQLite remains selectable with `--db PATH`.

The project does not read `.env` files automatically. `system/.env.example` documents variable names without containing credentials.

## Transaction boundaries

The following operations commit completely or roll back completely on error:

- source snapshot registration;
- one adapter ingest result;
- Phase 0 fixture loading;
- one human review decision;
- one approved batch of identity or relationship decisions;
- one approved canonical claim correction, including predecessor supersession, successor creation, evidence links and its correction ledger row;
- one deterministic export registration;
- vocabulary and source-catalog seeding.

Snapshot registration and parsing are separate transactions deliberately: an immutable acquisition may remain available for diagnosis even when its parser or candidate ingest fails.

## Verification

`system/tests/test_postgresql_workflow.py` creates a randomly named schema, applies migrations, loads the Phase 0 fixture, runs both source adapters, accepts the AustralianSuper review proposal, retains the HESTA unmatched item and produces canonical and audit exports. It then builds the same workflow in SQLite and requires both exported files to be byte-identical. A separate isolated-schema test applies a claim correction and verifies that PostgreSQL retains both predecessor and successor. The test removes only its own randomly named schema.

Run it with:

```bash
POWER_MAP_TEST_DATABASE_URL='postgresql:///maw_aus_phase1_verify' \
  power-map/system/.venv/bin/python -m unittest discover \
  -s power-map/system/tests -v
```

## Deployment boundary

Local Homebrew PostgreSQL currently uses its development-oriented local authentication defaults. Before multi-user or remote deployment, create least-privilege migration and application roles, use managed credentials, restrict network listeners and host-based authentication, require encrypted connections where appropriate, and add backup/restore testing.
