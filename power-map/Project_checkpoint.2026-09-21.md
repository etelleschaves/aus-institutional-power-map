# Australian institutional power map — project checkpoint

**Checkpoint date:** 21 September 2026  
**Overall status:** Phase 2 implementation exit passed with a documented validation exception; Phase 3 local contracts expanded; procurement/consulting source captured and adapter verified; procurement identity adjudication package ready for human approval; MCP activation and deployment paused  
**Canonical database:** `postgresql:///maw_aus_power_map`  
**Canonical snapshot:** `9ca2a6fb3fd73001a86d68efc7e1b6f1214e51a4254e2325071d4bbd8dc6bf3c`

## Outcome

The APRA 2021 product-level results are now usable as an evidence-backed application rather than only as raw canonical records. A versioned read model exposes the result, original `Pass*` semantics, PUI, historical and canonical names, product type, snapshot-presence classification, identity method, confidence and exact outcome and identity evidence for all 80 products.

The read model reports 67 passes, 13 failures, four short-history passes, 41 products present in the current snapshot, 39 not present, 74 exact-name mappings and six reviewed label variants. “Not present” remains only a snapshot comparison.

## Delivered

- Bounded CLI list and profile queries for the historical outcomes.
- Historical-outcomes application contract `0.1.0` and checked canonical example.
- Two new read-only MCP tool definitions, bringing the dormant local contract to 10 tools.
- Two generated Obsidian application views: the 80-outcome table and the 41/39 continuity comparison.
- A 39-item lineage research register with no inferred lifecycle events and explicit official-evidence requirements.
- A repeatable Phase 2 exit audit; all 10 checks pass.
- A bounded Commonwealth procurement/consulting pilot scope covering FY2025–26 AusTender notices linked to MAS Panel `SON3751667`.
- A hash-locked official AusTender workbook with 1,028 unique contract notices, 104 agency labels and 217 supplier ABNs.
- A strict source adapter, 321 draft identity decisions, 1,028 held contract-event proposals and 1,028 held `PROCURES_FROM` proposals.
- A hash-locked 30 June 2026 AGOR workbook and deterministic agency crosswalk: 94 exact normalised-name candidates, seven explicit aliases and three unresolved role/date-scope cases.
- A five-sheet adjudication workbook covering all 321 identities, with required reviewer fields, dropdown controls, completion formulas and a 121-row exception register.
- A six-page black-and-white coworker brief explaining the recommended decision pattern, evidence chain, exceptions and post-approval sequence.

## Verification

- 95 automated tests pass with PostgreSQL enabled; none are skipped.
- Phase 0 validation passes.
- Three new schema-bound artifacts validate: the historical-outcomes payload, lineage register and procurement scope.
- The Phase 2 audit status is `pass_with_documented_validation_exception` with 10 passed and zero failed checks.
- The canonical database remains 178 entities, 103 events, 105 relationships and 51 verified claims with zero open reviews. One AusTender evidence snapshot is registered, with zero AusTender source records or canonical procurement records.
- AGOR snapshot `snap-5f26acd7d287def1a0e7c118a27d0611` is registered as proposed evidence with SHA-256 `5f26acd7d287def1a0e7c118a27d06119e9f610138da40c08c3bc05fa7160b45`; its registration changed no entity, event or relationship count.
- Workbook structure, formulas, tables and decision validations were inspected programmatically; all five sheets were rendered and visually reviewed. The six-page PDF was rendered to page images and visually reviewed.
- The regenerated Obsidian projection contains 475 Markdown files and preserves researcher-owned notes.

## Retained boundaries

- The blind independent-coding response remains blank; no inter-coder agreement is claimed.
- Current-register absence does not establish closure, merger, transfer, renaming or a successor.
- `PROCURES_FROM` will record an official contract notice, not lobbying, policy influence, endorsement, value for money or institutional capture.
- Reported AusTender value will not be relabelled as actual expenditure.
- No MCP configuration was registered, no MCP process was started and no application or service was deployed.

## Next implementation step

Complete and approve the 321-row adjudication workbook. The recommended pattern is one match to the existing APRA entity, 93 new agency identities supported by exact AGOR names, seven alias confirmations before creation, three agency holds, and 217 ABN-backed supplier creations after row-level review. Contract events and relationships remain blocked until a validated, hash-locked identity manifest is produced and applied transactionally.
