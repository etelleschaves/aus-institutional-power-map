# Australian institutional power map — project checkpoint

**Checkpoint date:** 20 September 2026  
**Overall status:** Phase 1 complete; Phase 2 vertical slice includes canonical product-level 2021 outcomes; MCP activation and deployment paused  
**Canonical database:** `postgresql:///maw_aus_power_map`  
**Canonical schema:** migrations `0001`–`0006`

## Outcome

The workspace owner's approval of all 80 APRA 2021 result-to-PUI mappings has been recorded and applied. Forty-one mappings reuse products already identified in the current APRA register. Thirty-nine PUI-identified products absent from the current register were added with `historical` status. Eighty row-level performance-test results are now verified canonical `test_result` events.

The application does not infer why 39 PUIs are absent from the current register. It creates no closure, merger, transfer, successor or historical `OFFERS` assertion.

## Canonical state

| Record class | Count |
| --- | ---: |
| Entities | 178 |
| Product entities | 89 |
| Current products | 50 |
| Historical products | 39 |
| Events | 103 |
| Product-level 2021 result events | 80 |
| Relationships | 105 |
| Verified claims | 51 |
| Open reviews | 0 |

The 80 product-level events contain 67 passes, 13 failures and four short-history passes. They resolve to 80 unique PUIs. Every event has one `tested_product` participant, one link to the 2021 reform and one exact workbook-row evidence link. Seventy-four exact-name mappings carry high confidence; the six approved label variants carry medium confidence.

## Verification

- All 83 tests pass with PostgreSQL enabled.
- Phase 0 fixture validation passes.
- The 2026 claim corpus remains 51 verified claims across 14 actors and four components.
- PUI uniqueness check returns zero identifiers assigned to multiple entities.
- Product-result controls return 80 events, 80 distinct PUIs, 67 passes, 13 failures and four `Pass*` outcomes.
- The canonical review queue is empty.
- The dated canonical export has SHA-256 `9ca2a6fb3fd73001a86d68efc7e1b6f1214e51a4254e2325071d4bbd8dc6bf3c`.
- The stable-ID Obsidian projection was regenerated from that snapshot and now contains 473 Markdown files.

## Completed artifacts

- `05-phase2/reform/apra-2021-result-product-identity-decisions.2026-09-20.json`
- `05-phase2/reform/apra-2021-historical-product-entity-decisions.2026-09-20.json`
- `05-phase2/reform/apra-2021-historical-product-entity-receipt.2026-09-20.json`
- `05-phase2/reform/apra-2021-product-result-event-decisions.2026-09-20.json`
- `05-phase2/reform/apra-2021-product-result-event-receipt.2026-09-20.json`
- `05-phase2/reform/apra-2021-product-results-report.2026-09-20.md`
- `05-phase2/reform/canonical-export.2026-09-20/`
- `07-obsidian/generated/`

## Next implementation step

Build a historical outcome/continuity read model over the canonical events, exposing result, PUI, historical label, current-presence status, confidence and exact evidence. Add CLI and stable-ID Obsidian outputs first. The explorer can consume the same contract later, while MCP activation and deployment remain paused.
