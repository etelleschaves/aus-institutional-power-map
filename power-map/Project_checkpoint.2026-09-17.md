# Australian institutional power map — project checkpoint

**Checkpoint date:** 17 September 2026  
**Overall status:** Ontology `0.3.0` frozen as the implementation baseline; Phase 1 complete; Phase 2 historical product-identity review prepared; MCP activation and deployment paused  
**Canonical database:** `postgresql:///maw_aus_power_map`  
**Canonical schema:** migrations `0001`–`0006`

## Outcome

The coworker approval reported by the project owner is now recorded as the governance basis for freezing ontology `0.3.0`. The release is hash-pinned and preserves an explicit exception: the independent 16-cell coding response was not filed, so the project makes no inter-coder-agreement claim.

The main new implementation result is a defensible route from APRA's 2021 performance-test results to contemporaneous Product Unique Identifier candidates. APRA's official 30 August 2021 MySuper register was captured as immutable evidence immediately preceding the 31 August results workbook. It produces 80 non-canonical mapping candidates—74 exact fund-and-product-name candidates and six same-fund, same-product-type candidates whose labels differ. All remain subject to human review because names are not identifiers.

## Phase status

| Phase | Status | Current boundary |
| --- | --- | --- |
| Phase 0 — charter and ontology | Frozen baseline, validation exception recorded | Automated validation is complete; the blank independent-coding response is retained as an explicit limitation. |
| Phase 1 — canonical store and pipeline | Complete | PostgreSQL and SQLite remain semantically aligned and fully tested. |
| Phase 2 — pilot subgraph | In progress | The current institutional and 2026 position corpus is canonical; 2021 result-to-PUI mappings are review candidates only. |
| Phase 3 — query service and MCP | Implemented locally, activation paused | Domain-neutral query service, local read-only MCP and Obsidian export exist; no MCP was registered, started or deployed in this checkpoint. |
| Phase 4 — reform workbench | First application/read model complete | Live authenticated connection remains behind the paused deployment gate. |
| Phases 5–6 | Future work | Second-domain validation and monitoring have not begun. |

## Canonical state

PostgreSQL readback after this checkpoint reports:

| Record class | Count |
| --- | ---: |
| Entities | 139 |
| Events | 23 |
| Relationships | 105 |
| Verified claims | 51 |
| Open canonical review items | 0 |

The historical APRA register is present as proposed evidence source `src-snapshot-ddc017281d1785fd2ff3dded6383aae6` and snapshot `snap-ddc017281d1785fd2ff3dded6383aae6`, with SHA-256 `ddc017281d1785fd2ff3dded6383aae621db1bab83afa03f90c94ba1b619de48`. Capturing the source did not add or change any canonical entity, event, relationship or claim.

## Verification

- 81 tests passed with PostgreSQL enabled; no test was skipped.
- Phase 0 validation passed for 5 entity, 4 event, 4 evidence, 4 relationship, 4 reform-component, 51 claim and 1 correction-manifest fixtures.
- The canonical position corpus passed all 15 automated checks: 51 claims, 14 actors, 4 components and 57 evidence links, with 5 explicit missing actor/component cells.
- The continuity report validates 80 historical outcomes: 67 passes and 13 failures.
- The historical register validates 93 source rows, 87 unique PUIs and 71 RSE registrations.
- Duplicate PUI rows are collapsed only when their identity fields agree; conflicts fail closed.
- The candidate report creates zero canonical links.

## Next controlled action

The next implementation gate is a bounded review of the 80 result-to-PUI candidates, with focused adjudication of the six differing product labels. After approval, implement the historical `test_result` event package and link each accepted event to the reviewed product PUI. Current-register absence must remain uninterpreted until separate closure, transfer, merger or succession evidence is available.

MCP activation and deployment remain paused until separately authorized.

## Checkpoint artifacts

- `01-ontology/releases/ontology-release.v0.3.0.json`
- `04-validation/human-review-and-ontology-freeze.2026-09-17.md`
- `04-validation/corpus-qa-and-double-coding-checkpoint.2026-09-17.md`
- `05-phase2/reform/apra-2021-identifier-continuity.json`
- `05-phase2/reform/apra-2021-identifier-continuity.md`
- `05-phase2/reform/apra-2021-product-continuity-checkpoint.2026-09-17.md`
