# Historical outcomes application checkpoint

**Date:** 21 September 2026  
**Status:** Implemented and verified; MCP activation and deployment remain paused

## Application contract

The `historical-product-outcomes.v0.1.0` contract is a complete, snapshot-labelled projection of the verified APRA 2021 product-result events. It is built through the same canonical repository used by the CLI and dormant local MCP. There is no application-owned copy of the identities or evidence.

The checked canonical example contains:

- 80 product outcomes;
- 67 passes and 13 failures;
- four original `Pass*` indicators represented as normalized pass plus `passDueToShortHistory=true`;
- 41 products present in the current canonical snapshot and 39 not present;
- 74 exact-name mappings and six reviewed label variants; and
- 207 linked evidence anchors across exact result rows and product identity sources.

## Interfaces

- `historical-product-outcomes` lists bounded results with result, product-type, presence and confidence filters.
- `historical-product-profile` retrieves one result by product ID, PUI or event ID.
- `historical-outcomes-read-model` writes the versioned application payload.
- `list_historical_product_outcomes` and `get_historical_product_outcome` extend the read-only MCP definition without registering or starting it.
- Obsidian generates `applications/apra-2021-product-outcomes.md` and `applications/apra-2021-product-continuity.md` from the frozen canonical snapshot.

## Interpretation boundary

`not_present_in_current_snapshot` is not a lifecycle event. A separate 39-item research register keeps every case pending until official dated evidence supports a closure, merger, transfer, rename, cancellation or successor. Similarity of names, trustee or RSE is insufficient.

## Verification

The full suite passes 89 tests on SQLite and PostgreSQL. The read-model example and lineage register validate against their JSON Schemas. The regenerated Obsidian projection contains 475 Markdown files and remains deterministic.
