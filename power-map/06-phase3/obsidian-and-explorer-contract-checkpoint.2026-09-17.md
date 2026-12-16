# Obsidian Views and Explorer Contract Checkpoint

**Date:** 17 September 2026  
**Status:** Implemented locally; MCP and live-query deployment paused

## Stable-ID Obsidian export

The first complete generated vault projection is available at `power-map/07-obsidian/generated/`. It is derived from canonical snapshot SHA-256 `5ba0f0fa7385fdb7542735f94327fc13a74b0ee0344582c27ae1af9b613bfbdc` and contains 353 uniquely named Markdown notes:

- 139 entity notes;
- 105 typed-relationship notes;
- 23 event notes;
- four reform-component notes;
- 51 claim notes;
- 24 evidence-source notes; and
- one main index plus six record indexes.

Reform entity notes include their components, stance counts, linked events and reform-scoped relationships. Claim and relationship notes preserve evidence links, exact locators, canonical IDs, validity dates, assertion type, review status and confidence.

Every note carries a generated marker and the snapshot hash. The exporter safely removes only stale files named in its previous generated manifest. Hand-authored files are not deleted, and everything under `research-notes/` is outside the regeneration boundary.

## Explorer read-model contract

The application-facing `0.2.0` read model is composed by `system/src/power_map/read_models.py` from the same operations used by the CLI and MCP:

- `get_reform_components`;
- `get_actor_positions`;
- `get_entity_profile`; and
- `trace_claim_evidence`.

The JSON Schema is `06-phase3/contracts/reform-position-explorer.v0.2.0.schema.json`. The canonical preview at `06-phase3/contracts/examples/reform-position-explorer.2026-09-17.json` validates against the schema and contains 14 actors, 51 claims, four components and 57 evidence anchors. Its actor and claim ID sets match the existing published explorer snapshot.

The complete 66-test suite passes with PostgreSQL enabled, including deterministic regeneration, protected-commentary preservation, stale-generated-file safety, cross-backend query parity and MCP protocol checks.

## Deployment pause

No active Codex MCP configuration was changed. No MCP endpoint was hosted, registered or exposed. The existing Reform Position Explorer was not modified or redeployed.

The hosted explorer cannot connect directly to the local PostgreSQL socket. A live switch therefore requires an authenticated HTTP query service, least-privilege database access, TLS, rate limiting and audit logging. That deployment gate remains paused until the user explicitly approves it.
