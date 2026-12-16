# Phase 0 — charter and ontology

**Status:** Ontology `0.3.0` frozen as the implementation baseline; independent-coding evidence exception recorded  
**Current ontology version:** `0.3.0`  
**Decision date:** 10 September 2026  
**Parent plan:** [[Australian_institutional_power_map_implementation_plan]]  
**Source register:** [[Australian_institutional_power_map to provide]]

## Decisions made

- The first deployment is local and private.
- PostgreSQL will become the canonical store; Obsidian remains the research and editorial workspace.
- Source evidence, canonical facts and analytical hypotheses are separate record classes.
- The model is bitemporal: it records when something was true and when the system recorded it.
- The MVP begins read-only at the MCP boundary.
- Person nodes are permitted only when required by a pilot; bulk ingestion of the 283-person register is deferred.
- The pilot domain is the annual superannuation performance test.
- Historical pilot: the 2021 *Your Future, Your Super* performance-test implementation.
- Current pilot: the 2026 process to strengthen the annual performance test.
- Commonwealth procurement and consulting is the second domain, used to test structured contract ingestion.

## Phase 0 artifacts

### Governance

- [[Project_charter]]
- [[Assertion_and_evidence_policy]]

### Ontology

- [[Canonical_glossary]]
- `01-ontology/controlled-vocabulary.v0.1.0.json`
- `01-ontology/controlled-vocabulary.v0.2.0.json` — adds canonical products and `OFFERS`
- `01-ontology/schemas/entity.schema.v0.1.0.json`
- `01-ontology/schemas/entity.schema.v0.2.0.json`
- `01-ontology/schemas/event.schema.v0.1.0.json`
- `01-ontology/schemas/relationship.schema.v0.1.0.json`
- `01-ontology/schemas/relationship.schema.v0.2.0.json`
- `01-ontology/schemas/evidence.schema.v0.1.0.json`
- `01-ontology/schemas/reform_component.schema.v0.1.0.json`
- `01-ontology/schemas/claim.schema.v0.1.0.json`
- `01-ontology/releases/ontology-release.v0.3.0.json` — hash-pinned frozen release manifest

### Sources and pilots

- [[Source_inventory]]
- `02-sources/source-inventory.v0.1.0.json`
- [[Pilot_reforms]]
- `03-pilots/fixtures/phase0-sample-records.v0.1.0.json`

### Validation

- [[Independent_encoding_test]]
- `04-validation/double-coding-2026/` — blind four-document, 16-cell component-position exercise
- `04-validation/corpus-qa-2026/` — automated structural and provenance audit of the canonical position corpus
- `04-validation/human-review-and-ontology-freeze.2026-09-17.md` — owner-attested coworker approval, ontology freeze and explicit validation exception
- `04-validation/validate_phase0.py` — validates the core fixture plus four canonical components, 51 canonical claims and the correction-manifest fixture

## Exit status

The machine-readable schemas and sample records pass the local validator, and the 51-claim operational corpus passes all 15 automated structural, provenance and correction-lineage checks. On 17 September 2026 the project owner reported that the coworker approved the reviewed work without requesting corrections and authorized ontology `0.3.0` as the frozen implementation baseline.

This is a governance freeze with a recorded validation exception, not a claim that the formal independent-encoding exit criterion was empirically satisfied. The blind 16-cell response remains blank, so no inter-coder agreement statistic or cell-level adjudication result exists. Any later independent coding can trigger a governed `0.3.x` correction without rewriting the frozen record. Version `0.3.0` retains the `0.2.0` product boundary and adds reform components and evidence-backed actor claims required by the 2026 submission pilot.
