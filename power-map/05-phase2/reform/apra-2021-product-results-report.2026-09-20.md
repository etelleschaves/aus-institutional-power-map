# APRA 2021 product-level performance results

**Applied:** 20 September 2026  
**Status:** Complete and verified  
**Approval basis:** Workspace-owner approval of all 80 result-to-PUI mappings  
**MCP activation and deployment:** Paused

## Outcome

The approved 2021 identity mappings have been applied to the canonical PostgreSQL store. The implementation reuses 41 existing PUI-identified products, creates 39 historical product entities for PUIs absent from the current register, and creates 80 evidence-backed `test_result` events.

| Control | Result |
| --- | ---: |
| Approved result-to-PUI mappings | 80 |
| Existing canonical products reused | 41 |
| Historical products created | 39 |
| Product-level test-result events created | 80 |
| Pass events | 67 |
| Fail events | 13 |
| Short-history `Pass*` events | 4 |
| High-confidence exact-name mappings | 74 |
| Medium-confidence reviewed label variants | 6 |
| Product participant links | 80 |
| 2021 reform links | 80 |
| Row-level evidence links | 80 |
| Duplicate PUI assignments | 0 |
| Open review items | 0 |

Each result event has one `tested_product` participant resolved through `apra_product_unique_identifier`, one link to the 2021 reform, and one exact workbook-row evidence anchor. The source's original `Pass`, `Pass*` or `Fail` indicator is retained alongside a normalized `pass` or `fail` value.

## Identity treatment

The 74 exact-name mappings were approved at high confidence. The six same-fund, same-product-type mappings with differing labels were explicitly approved and retained at medium confidence:

| Result-workbook label | Register label | PUI |
| --- | --- | --- |
| ANZ Smart Choice Super | ANZ Smart Choice Super for employers and their employees | `61808189263840` |
| Essential Super | Commonwealth Essential Super | `56601925435909` |
| GoalTracker | General Division | `89384753567742` |
| smartMonday Aon MySuper | Aon MySuper | `68964712340051` |
| VicSuper Growth (MySuper) | Growth (MySuper) | `53226460365954` |
| FirstChoice Employer Super | Colonial First State FirstChoice Superannuation Trust | `26458298557923` |

The 39 newly created product entities have status `historical`. This means they are represented from a historical official register; it does not mean the system has established when or why they ceased to appear. No closure, merger, transfer, successor or historical `OFFERS` relationship was inferred.

## Canonical state after application

| Record class | Count |
| --- | ---: |
| Entities | 178 |
| Product entities | 89: 50 current and 39 historical |
| Events | 103 |
| Relationships | 105 |
| Verified claims | 51 |
| Open reviews | 0 |

## Audit artifacts

- Approved identity manifest: `apra-2021-result-product-identity-decisions.2026-09-20.json` — SHA-256 `7edfa04277587d1f0077bad53a874b2222f4a95b8aef42bacdd218b72997bf08`
- Historical-product decisions: `apra-2021-historical-product-entity-decisions.2026-09-20.json` — SHA-256 `1d521df3d508ed8ca45300f8d771c5aea0c2f639ce7377bd49914070f2d43dca`
- Historical-product receipt: `apra-2021-historical-product-entity-receipt.2026-09-20.json` — SHA-256 `9918a5b72fbb682be7a10697b8775caedf0391f0ac9f912ce952dd208ec88fde`
- Product-result decisions: `apra-2021-product-result-event-decisions.2026-09-20.json` — SHA-256 `565e2152a2b598ee80d13b722818e6941e31bbaac4f89b3d3d0891a740d8139f`
- Product-result receipt: `apra-2021-product-result-event-receipt.2026-09-20.json` — SHA-256 `eb802b8ec09f5ee564b7905a5ae6d8cc27d5ab8cd868b397ee8902a65be142bd`

## Verification

- All 83 tests pass with PostgreSQL enabled.
- Phase 0 fixture validation passes.
- The product-result controls return 80 unique events and PUIs, 67 passes, 13 failures and four short-history passes.
- All 80 events have exactly one tested-product link, one reform link and one row-level evidence link.
- The database contains no PUI assigned to more than one entity.
- Canonical snapshot SHA-256: `9ca2a6fb3fd73001a86d68efc7e1b6f1214e51a4254e2325071d4bbd8dc6bf3c`.
- The stable-ID Obsidian projection was regenerated with 473 Markdown files.

## Next implementation step

Build a historical outcome and continuity read model over these events. It should expose result, PUI, historical label, current-presence status, mapping confidence and source row while preserving the rule that current-register absence has no inferred cause. This can be delivered through CLI, Obsidian and the existing explorer contract without activating the MCP.
