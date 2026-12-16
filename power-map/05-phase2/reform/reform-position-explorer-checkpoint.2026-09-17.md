# Reform Position Explorer Implementation Checkpoint

**Date:** 17 September 2026  
**Application:** MAW-AUS 2026 Reform Position Explorer  
**Status:** Implemented, validated and privately published

## Outcome

The first canonical-data analytical application is complete. It replaces the earlier hand-authored five-source prototype with an application generated from the frozen 17 September canonical snapshot.

Private deployment:

<https://example.invalid>

Local application source:

`power-map/apps/reform-position-explorer/`

## Product surface

The explorer presents:

- a 14-actor by four-component position matrix;
- all 51 verified canonical claims;
- stance encoding for `supports`, `conditional` and `opposes`;
- filters for actor name, actor type, stance, claim kind and confidence;
- claim statements and declared reasons;
- all 57 claim-evidence links with page locators, paraphrases, extracted-text previews and direct source links;
- stable canonical claim IDs and the canonical snapshot SHA-256;
- explicit non-inference language for blank cells, counts and coordination.

## Data contract

The application does not maintain a parallel hand-authored policy dataset. The `scripts/build-explorer-data.mjs` read-model builder derives `app/explorer-data.json` from:

`power-map/05-phase2/reform/canonical-export.2026-09-17/canonical-snapshot.json`

The builder joins canonical claims to actors, reform components, submission events, claim-evidence links, evidence anchors and evidence sources. It runs automatically before local development and production builds.

The embedded source snapshot is content-addressed by:

`5ba0f0fa7385fdb7542735f94327fc13a74b0ee0344582c27ae1af9b613bfbdc`

## Validation

- Static read model regenerated successfully: 14 actors, 51 claims, four components and 57 evidence links.
- Development route returned HTTP 200.
- Production build completed successfully.
- Version 1 was privately deployed through Sites.
- The local Site source was committed in its own repository at commit `41966616c3e3027b820aa056dedc84324f48272d`.

## Boundary and next step

This release is a static, snapshot-backed analytical view. It proves the query shape and evidence drill-down, but it is not yet a live query service.

The recommended next milestone is to extract the explorer's read model into a tested, read-only query layer with stable operations for reform components, actor positions, position comparison and claim-evidence tracing. Those operations can then be exposed through both the web application and an MCP server without duplicating domain logic.
